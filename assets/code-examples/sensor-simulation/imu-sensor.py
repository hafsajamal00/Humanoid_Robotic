#!/usr/bin/env python3

"""
IMU Sensor Simulation Example

This example demonstrates how to simulate an IMU sensor that publishes data following ROS 2 standards.
"""

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Imu
from geometry_msgs.msg import Vector3
import math
import numpy as np


class ImuSimulator(Node):
    def __init__(self):
        super().__init__('imu_simulator')

        # Publisher for IMU data
        self.imu_publisher = self.create_publisher(
            Imu,
            '/imu/data',
            10
        )

        # IMU parameters
        self.roll = 0.0
        self.pitch = 0.0
        self.yaw = 0.0

        # Simulate motion
        self.time_offset = 0.0

        # Noise parameters
        self.orientation_noise_std = 0.001
        self.angular_velocity_noise_std = 0.001
        self.linear_acceleration_noise_std = 0.01

        # Timer for IMU publishing
        self.imu_timer = self.create_timer(0.01, self.publish_imu_data)  # 100 Hz

        self.get_logger().info('IMU simulator initialized')

    def quaternion_from_euler(self, roll, pitch, yaw):
        """
        Convert Euler angles to quaternion
        """
        cy = math.cos(yaw * 0.5)
        sy = math.sin(yaw * 0.5)
        cp = math.cos(pitch * 0.5)
        sp = math.sin(pitch * 0.5)
        cr = math.cos(roll * 0.5)
        sr = math.sin(roll * 0.5)

        w = cr * cp * cy + sr * sp * sy
        x = sr * cp * cy - cr * sp * sy
        y = cr * sp * cy + sr * cp * sy
        z = cr * cp * sy - sr * sp * cy

        return w, x, y, z

    def publish_imu_data(self):
        """
        Publish simulated IMU data
        """
        imu_msg = Imu()

        # Set header
        imu_msg.header.stamp = self.get_clock().now().to_msg()
        imu_msg.header.frame_id = 'imu_link'

        # Simulate changing orientation (oscillating motion)
        self.time_offset += 0.01  # Increment based on timer rate

        # Create oscillating motion
        self.roll = 0.1 * math.sin(self.time_offset * 2)  # Small roll oscillation
        self.pitch = 0.05 * math.cos(self.time_offset * 1.5)  # Small pitch oscillation
        self.yaw += 0.01  # Slow yaw rotation

        # Add noise to measurements
        roll_noise = np.random.normal(0, self.orientation_noise_std)
        pitch_noise = np.random.normal(0, self.orientation_noise_std)
        yaw_noise = np.random.normal(0, self.orientation_noise_std)

        noisy_roll = self.roll + roll_noise
        noisy_pitch = self.pitch + pitch_noise
        noisy_yaw = self.yaw + yaw_noise

        # Convert to quaternion
        w, x, y, z = self.quaternion_from_euler(noisy_roll, noisy_pitch, noisy_yaw)
        imu_msg.orientation.w = w
        imu_msg.orientation.x = x
        imu_msg.orientation.y = y
        imu_msg.orientation.z = z

        # Simulate angular velocity (derivative of orientation)
        imu_msg.angular_velocity.x = 0.2 * math.cos(self.time_offset * 2)  # Derivative of roll
        imu_msg.angular_velocity.y = -0.075 * math.sin(self.time_offset * 1.5)  # Derivative of pitch
        imu_msg.angular_velocity.z = 0.01  # Constant yaw rate

        # Add noise to angular velocity
        imu_msg.angular_velocity.x += np.random.normal(0, self.angular_velocity_noise_std)
        imu_msg.angular_velocity.y += np.random.normal(0, self.angular_velocity_noise_std)
        imu_msg.angular_velocity.z += np.random.normal(0, self.angular_velocity_noise_std)

        # Simulate linear acceleration (due to gravity and motion)
        imu_msg.linear_acceleration.x = 9.81 * math.sin(self.pitch)  # Gravity effect
        imu_msg.linear_acceleration.y = -9.81 * math.sin(self.roll)  # Gravity effect
        imu_msg.linear_acceleration.z = 9.81 * math.cos(self.roll) * math.cos(self.pitch)  # Gravity effect

        # Add some motion acceleration
        imu_msg.linear_acceleration.x += 0.1 * math.cos(self.time_offset * 3)
        imu_msg.linear_acceleration.y += 0.1 * math.sin(self.time_offset * 3)
        imu_msg.linear_acceleration.z += 0.05 * math.sin(self.time_offset * 2)

        # Add noise to linear acceleration
        imu_msg.linear_acceleration.x += np.random.normal(0, self.linear_acceleration_noise_std)
        imu_msg.linear_acceleration.y += np.random.normal(0, self.linear_acceleration_noise_std)
        imu_msg.linear_acceleration.z += np.random.normal(0, self.linear_acceleration_noise_std)

        # Set covariance matrices (information about measurement uncertainty)
        # Orientation covariance (high uncertainty assumed for orientation)
        imu_msg.orientation_covariance = [0.01, 0.0, 0.0,
                                         0.0, 0.01, 0.0,
                                         0.0, 0.0, 0.01]

        # Angular velocity covariance
        imu_msg.angular_velocity_covariance = [0.001, 0.0, 0.0,
                                              0.0, 0.001, 0.0,
                                              0.0, 0.0, 0.001]

        # Linear acceleration covariance
        imu_msg.linear_acceleration_covariance = [0.01, 0.0, 0.0,
                                                0.0, 0.01, 0.0,
                                                0.0, 0.0, 0.01]

        # Publish the IMU data
        self.imu_publisher.publish(imu_msg)

        self.get_logger().info(f'Published IMU data: RPY=({self.roll:.3f}, {self.pitch:.3f}, {self.yaw:.3f})')


def main(args=None):
    rclpy.init(args=args)
    imu_sim = ImuSimulator()

    try:
        rclpy.spin(imu_sim)
    except KeyboardInterrupt:
        pass
    finally:
        imu_sim.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()