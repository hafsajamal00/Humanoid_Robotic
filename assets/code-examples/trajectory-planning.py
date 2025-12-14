#!/usr/bin/env python3

"""
Trajectory Planning Example

This example demonstrates how to create and execute joint trajectories for humanoid robots.
It includes various trajectory generation methods and safety considerations.
"""

import rclpy
from rclpy.node import Node
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint
from builtin_interfaces.msg import Duration
import numpy as np


class TrajectoryPlanner(Node):
    def __init__(self):
        super().__init__('trajectory_planner')

        # Publisher for joint trajectories
        self.trajectory_publisher = self.create_publisher(
            JointTrajectory,
            '/joint_trajectory_controller/joint_trajectory',
            10
        )

        # Joint limits for safety
        self.joint_limits = {
            'hip_joint': {'min': -1.57, 'max': 1.57},  # -90° to 90°
            'knee_joint': {'min': -2.36, 'max': 0.0},  # -135° to 0°
            'ankle_joint': {'min': -0.52, 'max': 0.52},  # -30° to 30°
        }

        # Control parameters
        self.max_velocity = 0.5  # rad/s
        self.max_acceleration = 1.0  # rad/s^2

        self.get_logger().info('Trajectory Planner initialized')

    def create_linear_trajectory(self, joint_names, start_positions, end_positions, duration):
        """
        Create a linear trajectory between start and end positions
        """
        trajectory_msg = JointTrajectory()
        trajectory_msg.joint_names = joint_names

        # Calculate number of points based on desired update rate
        num_points = max(10, int(duration * 20))  # 20 Hz minimum
        times = np.linspace(0, duration, num_points)

        points = []
        for t in times:
            # Calculate progress (0 to 1)
            progress = t / duration if duration > 0 else 1.0

            # Interpolate positions
            positions = []
            for start_pos, end_pos in zip(start_positions, end_positions):
                pos = start_pos + progress * (end_pos - start_pos)
                positions.append(pos)

            # Calculate velocities (simple approach - zero at start/end, max in middle)
            velocities = []
            for _ in positions:
                vel = self.max_velocity * np.sin(np.pi * progress)  # Sinusoidal velocity profile
                velocities.append(vel)

            point = JointTrajectoryPoint()
            point.positions = positions
            point.velocities = velocities
            point.time_from_start = Duration(
                sec=int(t),
                nanosec=int((t % 1) * 1e9)
            )

            points.append(point)

        trajectory_msg.points = points
        return trajectory_msg

    def create_cubic_trajectory(self, joint_names, start_pos, end_pos, start_vel, end_vel, duration):
        """
        Create a cubic polynomial trajectory with smooth velocity/acceleration
        """
        trajectory_msg = JointTrajectory()
        trajectory_msg.joint_names = joint_names

        # Calculate number of points
        num_points = max(10, int(duration * 20))
        times = np.linspace(0, duration, num_points)

        points = []
        for t in times:
            # Cubic polynomial: q(t) = a0 + a1*t + a2*t^2 + a3*t^3
            # Given boundary conditions: q(0), q(T), q'(0), q'(T)
            t_norm = t / duration if duration > 0 else 0

            # Calculate coefficients for each joint
            positions = []
            velocities = []
            accelerations = []

            for i in range(len(start_pos)):
                # Position coefficients
                a0 = start_pos[i]
                a1 = start_vel[i] * duration
                a2 = 3*(end_pos[i] - start_pos[i]) - 2*start_vel[i]*duration - end_vel[i]*duration
                a3 = -2*(end_pos[i] - start_pos[i]) + start_vel[i]*duration + end_vel[i]*duration

                # Calculate position, velocity, acceleration
                pos = a0 + a1*t_norm + a2*t_norm**2 + a3*t_norm**3
                vel = (a1 + 2*a2*t_norm + 3*a3*t_norm**2) / duration
                acc = (2*a2 + 6*a3*t_norm) / (duration**2)

                positions.append(pos)
                velocities.append(vel)
                accelerations.append(acc)

            point = JointTrajectoryPoint()
            point.positions = positions
            point.velocities = velocities
            point.accelerations = accelerations
            point.time_from_start = Duration(
                sec=int(t),
                nanosec=int((t % 1) * 1e9)
            )

            points.append(point)

        trajectory_msg.points = points
        return trajectory_msg

    def create_trapezoidal_trajectory(self, joint_names, start_pos, end_pos, max_vel, duration):
        """
        Create a trapezoidal velocity profile trajectory
        """
        trajectory_msg = JointTrajectory()
        trajectory_msg.joint_names = joint_names

        # Calculate number of points
        num_points = max(10, int(duration * 20))
        times = np.linspace(0, duration, num_points)

        points = []
        for t in times:
            positions = []
            velocities = []

            for i in range(len(start_pos)):
                # Calculate distance to travel for this joint
                total_distance = end_pos[i] - start_pos[i]

                # For simplicity, assume symmetric acceleration/deceleration
                # In a real implementation, you'd calculate proper acceleration time
                accel_time = duration / 4  # Simplified: 1/4 of total time for accel/decel
                const_time = duration - 2 * accel_time

                if t <= accel_time:
                    # Acceleration phase
                    vel = (max_vel / accel_time) * t
                    pos = start_pos[i] + 0.5 * (max_vel / accel_time) * t**2
                elif t <= accel_time + const_time:
                    # Constant velocity phase
                    pos = start_pos[i] + 0.5 * max_vel * accel_time + max_vel * (t - accel_time)
                    vel = max_vel
                else:
                    # Deceleration phase
                    time_in_decel = t - (accel_time + const_time)
                    vel = max_vel - (max_vel / accel_time) * time_in_decel
                    pos = start_pos[i] + 0.5 * max_vel * accel_time + max_vel * const_time + \
                          max_vel * time_in_decel - 0.5 * (max_vel / accel_time) * time_in_decel**2

                positions.append(pos)
                velocities.append(vel)

            point = JointTrajectoryPoint()
            point.positions = positions
            point.velocities = velocities
            point.time_from_start = Duration(
                sec=int(t),
                nanosec=int((t % 1) * 1e9)
            )

            points.append(point)

        trajectory_msg.points = points
        return trajectory_msg

    def plan_and_execute_trajectory(self, start_pos, end_pos, duration=3.0, trajectory_type='cubic'):
        """
        Plan and execute a trajectory between start and end positions
        """
        joint_names = ['hip_joint', 'knee_joint', 'ankle_joint']
        start_vel = [0.0, 0.0, 0.0]  # Start with zero velocity
        end_vel = [0.0, 0.0, 0.0]    # End with zero velocity

        if trajectory_type == 'linear':
            trajectory = self.create_linear_trajectory(
                joint_names, start_pos, end_pos, duration
            )
        elif trajectory_type == 'cubic':
            trajectory = self.create_cubic_trajectory(
                joint_names, start_pos, end_pos, start_vel, end_vel, duration
            )
        elif trajectory_type == 'trapezoidal':
            trajectory = self.create_trapezoidal_trajectory(
                joint_names, start_pos, end_pos, self.max_velocity, duration
            )
        else:
            self.get_logger().error(f'Unknown trajectory type: {trajectory_type}')
            return

        # Apply joint limits
        self.apply_joint_limits_to_trajectory(trajectory)

        # Publish the trajectory
        self.trajectory_publisher.publish(trajectory)
        self.get_logger().info(f'Published {trajectory_type} trajectory with {len(trajectory.points)} points')

    def apply_joint_limits_to_trajectory(self, trajectory):
        """
        Apply joint limits to all points in a trajectory
        """
        for point in trajectory.points:
            for i, joint_name in enumerate(trajectory.joint_names):
                if joint_name in self.joint_limits:
                    limits = self.joint_limits[joint_name]
                    # Apply position limits
                    point.positions[i] = max(limits['min'], min(limits['max'], point.positions[i]))

    def execute_simple_trajectory(self):
        """
        Execute a simple trajectory for demonstration
        """
        start_pos = [0.0, 0.0, 0.0]
        end_pos = [0.2, -0.8, 0.3]

        self.plan_and_execute_trajectory(
            start_pos, end_pos, duration=4.0, trajectory_type='cubic'
        )


def main(args=None):
    rclpy.init(args=args)
    traj_planner = TrajectoryPlanner()

    # Execute a simple trajectory after 1 second
    def execute_trajectory():
        traj_planner.execute_simple_trajectory()

    timer = traj_planner.create_timer(1.0, execute_trajectory)

    try:
        rclpy.spin(traj_planner)
    except KeyboardInterrupt:
        pass
    finally:
        traj_planner.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()