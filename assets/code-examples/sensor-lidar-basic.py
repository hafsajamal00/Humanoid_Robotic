#!/usr/bin/env python3

"""
Basic LIDAR Sensor Example

This example demonstrates how to create a ROS 2 node that subscribes to LIDAR data.
It processes the sensor data to detect obstacles and logs relevant information.
"""

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan


class LidarSubscriber(Node):
    def __init__(self):
        super().__init__('lidar_subscriber')

        # Create subscription to LIDAR data
        self.subscription = self.create_subscription(
            LaserScan,
            'scan',  # Standard LIDAR topic name
            self.lidar_callback,
            10  # QoS depth
        )

        self.get_logger().info('LIDAR Subscriber node initialized')

    def lidar_callback(self, msg):
        """
        Process incoming LIDAR data
        """
        # Get basic information about the scan
        num_readings = len(msg.ranges)
        angle_min = msg.angle_min
        angle_max = msg.angle_max

        self.get_logger().info(f'LIDAR Scan: {num_readings} readings')
        self.get_logger().info(f'Angle range: {angle_min:.2f} to {angle_max:.2f} radians')

        # Find the closest obstacle in the front 90-degree sector
        # Calculate indices for front sector (assuming 180-degree LIDAR)
        total_angles = len(msg.ranges)
        front_start = total_angles // 4  # 45 degrees from left
        front_end = 3 * total_angles // 4  # 45 degrees from right

        front_ranges = msg.ranges[front_start:front_end]

        # Filter out invalid readings (inf, NaN) and find minimum
        valid_ranges = [r for r in front_ranges if r > 0 and r < float('inf')]

        if valid_ranges:
            min_distance = min(valid_ranges)
            self.get_logger().info(f'Closest obstacle in front: {min_distance:.2f}m')

            # Alert if obstacle is too close
            if min_distance < 1.0:
                self.get_logger().warn(f'OBSTACLE TOO CLOSE: {min_distance:.2f}m')
        else:
            self.get_logger().info('No valid range readings in front sector')


def main(args=None):
    rclpy.init(args=args)

    lidar_subscriber = LidarSubscriber()

    try:
        rclpy.spin(lidar_subscriber)
    except KeyboardInterrupt:
        pass
    finally:
        lidar_subscriber.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()