#!/usr/bin/env python3

"""
Safety Limits Implementation Example

This example demonstrates how to implement comprehensive safety limits for humanoid robot control.
It includes joint limits, velocity limits, force limits, and emergency stop functionality.
"""

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState, Imu
from geometry_msgs.msg import Vector3
from std_msgs.msg import Bool
from trajectory_msgs.msg import JointTrajectory
import numpy as np


class SafetyLimits(Node):
    def __init__(self):
        super().__init__('safety_limits')

        # Subscriber for joint states
        self.joint_state_subscriber = self.create_subscription(
            JointState,
            '/joint_states',
            self.joint_state_callback,
            10
        )

        # Subscriber for IMU data (for balance monitoring)
        self.imu_subscriber = self.create_subscription(
            Imu,
            '/imu/data',
            self.imu_callback,
            10
        )

        # Publisher for emergency stop
        self.emergency_stop_publisher = self.create_publisher(
            Bool,
            '/emergency_stop',
            10
        )

        # Publisher for safe joint commands
        self.safe_command_publisher = self.create_publisher(
            JointTrajectory,
            '/safe_joint_trajectory',
            10
        )

        # Define safety limits
        self.joint_limits = {
            'hip_joint': {
                'position': {'min': -1.57, 'max': 1.57},      # -90° to 90°
                'velocity': {'max': 2.0},                      # rad/s
                'effort': {'max': 50.0}                       # Nm
            },
            'knee_joint': {
                'position': {'min': -2.36, 'max': 0.0},       # -135° to 0°
                'velocity': {'max': 2.0},                      # rad/s
                'effort': {'max': 60.0}                       # Nm
            },
            'ankle_joint': {
                'position': {'min': -0.52, 'max': 0.52},      # -30° to 30°
                'velocity': {'max': 3.0},                      # rad/s
                'effort': {'max': 30.0}                       # Nm
            }
        }

        # Balance safety parameters
        self.tilt_threshold = 0.4  # Radians (~23 degrees)
        self.angular_velocity_threshold = 1.5  # Rad/s
        self.safety_timeout = 1.0  # Seconds without valid data

        # State variables
        self.current_positions = {}
        self.current_velocities = {}
        self.current_efforts = {}
        self.current_orientation = Vector3(x=0.0, y=0.0, z=0.0)
        self.current_angular_velocity = Vector3(x=0.0, y=0.0, z=0.0)

        # Safety state
        self.emergency_stop_active = False
        self.last_joint_update = self.get_clock().now()
        self.last_imu_update = self.get_clock().now()

        # Timer for safety monitoring
        self.safety_timer = self.create_timer(0.02, self.safety_check)  # 50 Hz

        self.get_logger().info('Safety Limits System initialized')

    def joint_state_callback(self, msg):
        """
        Update current joint states
        """
        self.last_joint_update = self.get_clock().now()

        for i, name in enumerate(msg.name):
            if i < len(msg.position):
                self.current_positions[name] = msg.position[i]
            if i < len(msg.velocity):
                self.current_velocities[name] = msg.velocity[i]
            if i < len(msg.effort):
                self.current_efforts[name] = msg.effort[i]

    def imu_callback(self, msg):
        """
        Update IMU data for balance monitoring
        """
        self.last_imu_update = self.get_clock().now()

        # Store orientation (simplified - in reality, convert quaternion to euler properly)
        self.current_orientation = msg.orientation
        self.current_angular_velocity = msg.angular_velocity

    def safety_check(self):
        """
        Perform comprehensive safety checks
        """
        if self.emergency_stop_active:
            return

        current_time = self.get_clock().now()

        # Check for sensor timeouts
        if (current_time - self.last_joint_update).nanoseconds / 1e9 > self.safety_timeout:
            self.get_logger().error('Joint state timeout - triggering emergency stop')
            self.trigger_emergency_stop()
            return

        if (current_time - self.last_imu_update).nanoseconds / 1e9 > self.safety_timeout:
            self.get_logger().error('IMU timeout - triggering emergency stop')
            self.trigger_emergency_stop()
            return

        # Check joint limits
        for joint_name in self.current_positions.keys():
            if joint_name in self.joint_limits:
                limits = self.joint_limits[joint_name]

                # Check position limits
                pos = self.current_positions.get(joint_name, 0.0)
                pos_limits = limits.get('position')
                if pos_limits and (pos < pos_limits['min'] or pos > pos_limits['max']):
                    self.get_logger().error(f'Joint {joint_name} position limit exceeded: {pos:.3f}')
                    self.trigger_emergency_stop()
                    return

                # Check velocity limits
                vel = self.current_velocities.get(joint_name, 0.0)
                vel_limit = limits.get('velocity', {}).get('max', float('inf'))
                if abs(vel) > vel_limit:
                    self.get_logger().error(f'Joint {joint_name} velocity limit exceeded: {vel:.3f}')
                    self.trigger_emergency_stop()
                    return

                # Check effort limits
                effort = self.current_efforts.get(joint_name, 0.0)
                effort_limit = limits.get('effort', {}).get('max', float('inf'))
                if abs(effort) > effort_limit:
                    self.get_logger().error(f'Joint {joint_name} effort limit exceeded: {effort:.3f}')
                    self.trigger_emergency_stop()
                    return

        # Check balance based on IMU data
        tilt_magnitude = np.sqrt(
            self.current_orientation.x**2 +
            self.current_orientation.y**2
        )

        if tilt_magnitude > self.tilt_threshold:
            self.get_logger().error(f'Excessive tilt angle: {tilt_magnitude:.3f} rad')
            self.trigger_emergency_stop()
            return

        # Check angular velocity limits
        ang_vel_magnitude = np.sqrt(
            self.current_angular_velocity.x**2 +
            self.current_angular_velocity.y**2 +
            self.current_angular_velocity.z**2
        )

        if ang_vel_magnitude > self.angular_velocity_threshold:
            self.get_logger().error(f'Excessive angular velocity: {ang_vel_magnitude:.3f} rad/s')
            self.trigger_emergency_stop()
            return

        # If all checks pass and we were in emergency state, clear it
        if self.emergency_stop_active:
            self.get_logger().info('Safety conditions restored')
            self.emergency_stop_active = False

    def trigger_emergency_stop(self):
        """
        Trigger emergency stop and halt all motion
        """
        if not self.emergency_stop_active:
            self.emergency_stop_active = True
            self.get_logger().fatal('EMERGENCY STOP TRIGGERED - Halting all motion')

            # Publish emergency stop message
            stop_msg = Bool()
            stop_msg.data = True
            self.emergency_stop_publisher.publish(stop_msg)

            # Send zero commands to stop all joints
            self.send_zero_commands()

    def send_zero_commands(self):
        """
        Send zero commands to stop all joints immediately
        """
        # Create a trajectory with zero velocity to stop all joints
        trajectory_msg = JointTrajectory()
        trajectory_msg.joint_names = list(self.joint_limits.keys())

        point = JointTrajectoryPoint()
        point.positions = [0.0] * len(trajectory_msg.joint_names)  # Hold current position
        point.velocities = [0.0] * len(trajectory_msg.joint_names)  # Zero velocity
        point.accelerations = [0.0] * len(trajectory_msg.joint_names)  # Zero acceleration
        # Set time to a very small value to execute immediately

        trajectory_msg.points = [point]
        self.safe_command_publisher.publish(trajectory_msg)

    def is_command_safe(self, joint_names, positions, velocities=None, efforts=None):
        """
        Check if a command is safe to execute
        """
        if self.emergency_stop_active:
            return False

        for i, joint_name in enumerate(joint_names):
            if joint_name in self.joint_limits:
                limits = self.joint_limits[joint_name]

                # Check position
                if i < len(positions):
                    pos = positions[i]
                    pos_limits = limits.get('position')
                    if pos_limits and (pos < pos_limits['min'] or pos > pos_limits['max']):
                        return False

                # Check velocity
                if velocities and i < len(velocities):
                    vel = velocities[i]
                    vel_limit = limits.get('velocity', {}).get('max', float('inf'))
                    if abs(vel) > vel_limit:
                        return False

                # Check effort
                if efforts and i < len(efforts):
                    effort = efforts[i]
                    effort_limit = limits.get('effort', {}).get('max', float('inf'))
                    if abs(effort) > effort_limit:
                        return False

        return True

    def apply_safety_filters(self, trajectory_msg):
        """
        Apply safety filters to a trajectory message
        """
        if self.emergency_stop_active:
            # Return a zero trajectory if emergency stop is active
            for point in trajectory_msg.points:
                point.velocities = [0.0] * len(point.velocities)
            return trajectory_msg

        # Apply limits to each point in the trajectory
        for point in trajectory_msg.points:
            for i, joint_name in enumerate(trajectory_msg.joint_names):
                if joint_name in self.joint_limits:
                    limits = self.joint_limits[joint_name]

                    # Apply position limits
                    pos_limits = limits.get('position')
                    if pos_limits and i < len(point.positions):
                        point.positions[i] = max(
                            pos_limits['min'],
                            min(pos_limits['max'], point.positions[i])
                        )

                    # Apply velocity limits
                    vel_limit = limits.get('velocity', {}).get('max', float('inf'))
                    if i < len(point.velocities):
                        point.velocities[i] = max(
                            -vel_limit,
                            min(vel_limit, point.velocities[i])
                        )

        return trajectory_msg

    def check_balance_safety(self, com_position, support_polygon):
        """
        Check if Center of Mass is within support polygon
        """
        if self.emergency_stop_active:
            return False

        # Simple check: CoM x,y projection should be within support polygon
        com_x, com_y = com_position[0], com_position[1]

        # For this example, assume a rectangular support polygon
        # In reality, you'd use a point-in-polygon algorithm
        min_x, max_x = support_polygon['x_min'], support_polygon['x_max']
        min_y, max_y = support_polygon['y_min'], support_polygon['y_max']

        return (min_x <= com_x <= max_x) and (min_y <= com_y <= max_y)


def main(args=None):
    rclpy.init(args=args)
    safety_system = SafetyLimits()

    try:
        rclpy.spin(safety_system)
    except KeyboardInterrupt:
        pass
    finally:
        safety_system.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()