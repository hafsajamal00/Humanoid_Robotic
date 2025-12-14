#!/usr/bin/env python3

"""
Basic Joint Control Example

This example demonstrates how to create a ROS 2 node that sends commands to robot joints.
It implements position control for a humanoid robot's joints with safety limits.
"""

import rclpy
from rclpy.node import Node
from std_msgs.msg import Float64MultiArray
from sensor_msgs.msg import JointState
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint
from builtin_interfaces.msg import Duration
import numpy as np


class BasicJointController(Node):
    def __init__(self):
        super().__init__('basic_joint_controller')

        # Publisher for joint commands
        self.joint_command_publisher = self.create_publisher(
            Float64MultiArray,
            '/position_commands',
            10
        )

        # Alternative publisher for trajectory commands
        self.trajectory_publisher = self.create_publisher(
            JointTrajectory,
            '/joint_trajectory_controller/joint_trajectory',
            10
        )

        # Subscriber for current joint states
        self.joint_state_subscriber = self.create_subscription(
            JointState,
            '/joint_states',
            self.joint_state_callback,
            10
        )

        # Joint limits for safety
        self.joint_limits = {
            'hip_joint': {'min': -1.57, 'max': 1.57},  # -90° to 90°
            'knee_joint': {'min': -2.36, 'max': 0.0},  # -135° to 0°
            'ankle_joint': {'min': -0.52, 'max': 0.52},  # -30° to 30°
        }

        # Current joint positions
        self.current_positions = {}

        # Control parameters
        self.control_frequency = 50  # Hz
        self.max_joint_velocity = 1.0  # rad/s

        # Timer for control loop
        self.control_timer = self.create_timer(1.0/self.control_frequency, self.control_loop)

        self.get_logger().info('Basic Joint Controller initialized')

    def joint_state_callback(self, msg):
        """
        Update current joint positions from joint states
        """
        for i, name in enumerate(msg.name):
            if i < len(msg.position):
                self.current_positions[name] = msg.position[i]

    def control_loop(self):
        """
        Main control loop - sends joint commands
        """
        # Example: Move joints to a target configuration
        target_positions = {
            'hip_joint': 0.1,
            'knee_joint': -0.5,
            'ankle_joint': 0.2
        }

        # Apply safety limits
        safe_positions = self.apply_joint_limits(target_positions)

        # Create and publish command
        command_msg = Float64MultiArray()
        command_msg.data = list(safe_positions.values())

        self.joint_command_publisher.publish(command_msg)

        self.get_logger().info(f'Published joint command: {list(safe_positions.values())}')

    def apply_joint_limits(self, target_positions):
        """
        Apply joint limits to target positions
        """
        limited_positions = {}
        for joint_name, target_pos in target_positions.items():
            limits = self.joint_limits.get(joint_name)
            if limits:
                limited_pos = max(limits['min'], min(limits['max'], target_pos))
                limited_positions[joint_name] = limited_pos
            else:
                # No limits defined, use target position
                limited_positions[joint_name] = target_pos

        return limited_positions

    def send_trajectory_command(self, joint_names, positions, duration=2.0):
        """
        Send a trajectory command to move joints to specified positions
        """
        trajectory_msg = JointTrajectory()
        trajectory_msg.joint_names = joint_names

        point = JointTrajectoryPoint()
        point.positions = positions
        point.velocities = [0.0] * len(positions)  # Zero velocity at end
        point.time_from_start = Duration(sec=int(duration), nanosec=int((duration % 1) * 1e9))

        trajectory_msg.points = [point]

        self.trajectory_publisher.publish(trajectory_msg)
        self.get_logger().info(f'Sent trajectory command for joints: {joint_names}')

    def move_to_pose(self, pose_name):
        """
        Move to predefined poses for demonstration
        """
        poses = {
            'home': [0.0, 0.0, 0.0],
            'ready': [0.1, -0.5, 0.2],
            'lifted': [0.2, -1.0, 0.3]
        }

        if pose_name in poses:
            joint_names = ['hip_joint', 'knee_joint', 'ankle_joint']
            self.send_trajectory_command(joint_names, poses[pose_name])
        else:
            self.get_logger().warn(f'Unknown pose: {pose_name}')


def main(args=None):
    rclpy.init(args=args)
    joint_controller = BasicJointController()

    # Example: Move to a predefined pose after 2 seconds
    def move_to_ready_pose():
        joint_controller.move_to_pose('ready')

    # Timer to send a movement command
    timer = joint_controller.create_timer(2.0, move_to_ready_pose)

    try:
        rclpy.spin(joint_controller)
    except KeyboardInterrupt:
        pass
    finally:
        joint_controller.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()