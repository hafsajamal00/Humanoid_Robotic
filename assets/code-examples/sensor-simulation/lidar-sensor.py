#!/usr/bin/env python3

"""
LiDAR Sensor Simulation Example

This example demonstrates how to simulate a LiDAR sensor that publishes data following ROS 2 standards.
"""

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Point
import math
import numpy as np


class LidarSimulator(Node):
    def __init__(self):
        super().__init__('lidar_simulator')

        # Publisher for LiDAR data
        self.lidar_publisher = self.create_publisher(
            LaserScan,
            '/scan',
            10
        )

        # Parameters for LiDAR simulation
        self.angle_min = -math.pi  # -180 degrees
        self.angle_max = math.pi   # 180 degrees
        self.angle_increment = math.pi / 180  # 1 degree increments
        self.scan_time = 0.1  # 10 Hz
        self.range_min = 0.1
        self.range_max = 30.0

        # Simulated environment parameters
        self.obstacles = [
            {'position': (5.0, 0.0), 'radius': 1.0},  # Circular obstacle at (5, 0)
            {'position': (0.0, 3.0), 'radius': 0.8},  # Circular obstacle at (0, 3)
            {'position': (-2.0, -2.0), 'radius': 1.2},  # Circular obstacle at (-2, -2)
        ]

        # Timer for LiDAR publishing
        self.lidar_timer = self.create_timer(0.1, self.publish_lidar_scan)

        self.get_logger().info('LiDAR simulator initialized')

    def simulate_environment(self, angle):
        """
        Simulate the environment to determine LiDAR range at given angle
        """
        # Calculate the ray from the LiDAR at the given angle
        ray_end_x = self.range_max * math.cos(angle)
        ray_end_y = self.range_max * math.sin(angle)

        # Find the minimum distance to any obstacle
        min_distance = self.range_max

        for obstacle in self.obstacles:
            obs_x, obs_y = obstacle['position']
            obs_radius = obstacle['radius']

            # Calculate distance from LiDAR (at origin) to obstacle center
            dist_to_center = math.sqrt(obs_x**2 + obs_y**2)

            # Calculate angle from LiDAR to obstacle center
            angle_to_center = math.atan2(obs_y, obs_x)

            # Check if the ray intersects with the obstacle
            # This is a simplified approach - in a real implementation, you'd calculate
            # the intersection of the ray with the circle
            angle_diff = abs(angle - angle_to_center)
            if angle_diff > math.pi:
                angle_diff = 2 * math.pi - angle_diff

            # If the angle difference is small enough, there might be an intersection
            if angle_diff < math.pi / 4:  # Within 45 degrees
                # Calculate the distance to the obstacle at this angle
                # This is a simplified approximation
                closest_approach = abs(dist_to_center * math.sin(angle_to_center - angle)) - obs_radius

                if closest_approach <= 0:  # Ray intersects obstacle
                    # Calculate approximate intersection distance
                    distance_to_obstacle = abs(dist_to_center * math.cos(angle_to_center - angle)) - \
                                           math.sqrt(obs_radius**2 - (dist_to_center * math.sin(angle_to_center - angle))**2)

                    if distance_to_obstacle > 0 and distance_to_obstacle < min_distance:
                        min_distance = distance_to_obstacle

        # Add some noise to make it more realistic
        noise = np.random.normal(0, 0.02)  # 2cm standard deviation
        range_value = min_distance + noise

        # Ensure range is within valid bounds
        if range_value < self.range_min:
            range_value = self.range_min
        elif range_value > self.range_max:
            range_value = self.range_max

        return range_value

    def create_lidar_scan(self):
        """
        Create a simulated LiDAR scan based on environment
        """
        num_beams = int((self.angle_max - self.angle_min) / self.angle_increment)

        # Create ranges array
        ranges = []

        for i in range(num_beams):
            angle = self.angle_min + i * self.angle_increment
            range_value = self.simulate_environment(angle)
            ranges.append(range_value)

        return ranges

    def publish_lidar_scan(self):
        """
        Publish simulated LiDAR scan
        """
        scan_msg = LaserScan()

        # Set header
        scan_msg.header.stamp = self.get_clock().now().to_msg()
        scan_msg.header.frame_id = 'lidar_link'

        # Set scan parameters
        scan_msg.angle_min = self.angle_min
        scan_msg.angle_max = self.angle_max
        scan_msg.angle_increment = self.angle_increment
        scan_msg.time_increment = 0.0
        scan_msg.scan_time = self.scan_time
        scan_msg.range_min = self.range_min
        scan_msg.range_max = self.range_max

        # Create and set ranges
        scan_msg.ranges = self.create_lidar_scan()

        # Publish the scan
        self.lidar_publisher.publish(scan_msg)

        self.get_logger().info(f'Published LiDAR scan with {len(scan_msg.ranges)} beams')


def main(args=None):
    rclpy.init(args=args)
    lidar_sim = LidarSimulator()

    try:
        rclpy.spin(lidar_sim)
    except KeyboardInterrupt:
        lidar_sim.get_logger().info('Shutting down LiDAR simulator...')
    finally:
        lidar_sim.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()