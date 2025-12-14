#!/usr/bin/env python3

"""
Basic IMU Sensor Example

This example demonstrates how to create a ROS 2 node that subscribes to IMU data.
It processes the sensor data to extract orientation and angular velocity information.
"""

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Imu
from geometry_msgs.msg import Vector3
import math


class ImuSubscriber(Node):
    def __init__(self):
        super().__init__('imu_subscriber')

        # Create subscription to IMU data
        self.subscription = self.create_subscription(
            Imu,
            'imu/data',  # Standard IMU topic name
            self.imu_callback,
            10  # QoS depth
        )

        self.get_logger().info('IMU Subscriber node initialized')

    def imu_callback(self, msg):
        """
        Process incoming IMU data
        """
        # Extract orientation (quaternion)
        orientation = msg.orientation
        self.get_logger().info(
            f'Orientation: x={orientation.x:.3f}, y={orientation.y:.3f}, '
            f'z={orientation.z:.3f}, w={orientation.w:.3f}'
        )

        # Convert quaternion to Euler angles for easier interpretation
        roll, pitch, yaw = self.quaternion_to_euler(orientation.x, orientation.y,
                                                    orientation.z, orientation.w)
        self.get_logger().info(
            f'Euler angles: Roll={math.degrees(roll):.2f}°, '
            f'Pitch={math.degrees(pitch):.2f}°, Yaw={math.degrees(yaw):.2f}°'
        )

        # Extract angular velocity
        angular_velocity = msg.angular_velocity
        self.get_logger().info(
            f'Angular Velocity: x={angular_velocity.x:.3f}, '
            f'y={angular_velocity.y:.3f}, z={angular_velocity.z:.3f}'
        )

        # Extract linear acceleration
        linear_accel = msg.linear_acceleration
        self.get_logger().info(
            f'Linear Acceleration: x={linear_accel.x:.3f}, '
            f'y={linear_accel.y:.3f}, z={linear_accel.z:.3f}'
        )

    def quaternion_to_euler(self, x, y, z, w):
        """
        Convert quaternion to Euler angles (roll, pitch, yaw)
        """
        # Roll (x-axis rotation)
        sinr_cosp = 2 * (w * x + y * z)
        cosr_cosp = 1 - 2 * (x * x + y * y)
        roll = math.atan2(sinr_cosp, cosr_cosp)

        # Pitch (y-axis rotation)
        sinp = 2 * (w * y - z * x)
        if abs(sinp) >= 1:
            pitch = math.copysign(math.pi / 2, sinp)  # Use 90 degrees if out of range
        else:
            pitch = math.asin(sinp)

        # Yaw (z-axis rotation)
        siny_cosp = 2 * (w * z + x * y)
        cosy_cosp = 1 - 2 * (y * y + z * z)
        yaw = math.atan2(siny_cosp, cosy_cosp)

        return roll, pitch, yaw


def main(args=None):
    rclpy.init(args=args)

    imu_subscriber = ImuSubscriber()

    try:
        rclpy.spin(imu_subscriber)
    except KeyboardInterrupt:
        pass
    finally:
        imu_subscriber.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()