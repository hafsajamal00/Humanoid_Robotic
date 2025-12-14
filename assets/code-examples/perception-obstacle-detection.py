#!/usr/bin/env python3

"""
Perception: Obstacle Detection Example

This example demonstrates how to create a perception pipeline that detects obstacles
from LIDAR sensor data in ROS 2.
"""

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from std_msgs.msg import Float32MultiArray
import numpy as np


class ObstacleDetectionNode(Node):
    def __init__(self):
        super().__init__('obstacle_detection_node')

        # Subscribe to LIDAR data
        self.subscription = self.create_subscription(
            LaserScan,
            'scan',
            self.lidar_callback,
            10
        )

        # Publish obstacle information
        self.obstacle_publisher = self.create_publisher(
            Float32MultiArray,
            'obstacles',
            10
        )

        # Parameters for obstacle detection
        self.min_distance = 1.5  # Minimum distance to consider obstacle (meters)
        self.min_points = 3      # Minimum number of consecutive points to consider obstacle
        self.max_gap = 0.5       # Maximum gap between points in an obstacle (meters)

        self.get_logger().info('Obstacle Detection Node initialized')

    def lidar_callback(self, msg):
        """
        Process LIDAR data to detect obstacles
        """
        obstacles = self.detect_obstacles(msg)

        # Publish detected obstacles
        obstacle_msg = Float32MultiArray()
        obstacle_msg.data = []

        for obstacle in obstacles:
            # Add [x, y, distance, angle] for each obstacle
            obstacle_msg.data.extend(obstacle)

        self.obstacle_publisher.publish(obstacle_msg)

        if obstacles:
            self.get_logger().info(f'Detected {len(obstacles)} obstacles')
        else:
            self.get_logger().info('No obstacles detected')

    def detect_obstacles(self, scan_msg):
        """
        Detect obstacles from LIDAR scan data
        Returns list of [x, y, distance, angle] for each obstacle
        """
        obstacles = []

        # Convert LIDAR ranges to Cartesian coordinates
        points = []
        for i, range_val in enumerate(scan_msg.ranges):
            if 0 < range_val < self.min_distance:
                angle = scan_msg.angle_min + i * scan_msg.angle_increment
                x = range_val * np.cos(angle)
                y = range_val * np.sin(angle)
                points.append((x, y, range_val, angle))

        # Group nearby points into obstacles
        if len(points) >= self.min_points:
            current_obstacle = [points[0]]

            for i in range(1, len(points)):
                prev_point = current_obstacle[-1]
                curr_point = points[i]

                # Calculate distance between consecutive points
                dist = np.sqrt((curr_point[0] - prev_point[0])**2 +
                              (curr_point[1] - prev_point[1])**2)

                if dist < self.max_gap:
                    # Points are close, add to current obstacle
                    current_obstacle.append(curr_point)
                else:
                    # Gap is too large, finalize current obstacle
                    if len(current_obstacle) >= self.min_points:
                        # Calculate centroid of the obstacle
                        centroid_x = sum(p[0] for p in current_obstacle) / len(current_obstacle)
                        centroid_y = sum(p[1] for p in current_obstacle) / len(current_obstacle)
                        avg_distance = sum(p[2] for p in current_obstacle) / len(current_obstacle)
                        avg_angle = sum(p[3] for p in current_obstacle) / len(current_obstacle)

                        obstacles.append([centroid_x, centroid_y, avg_distance, avg_angle])

                    # Start new obstacle
                    current_obstacle = [curr_point]

            # Process the last obstacle
            if len(current_obstacle) >= self.min_points:
                centroid_x = sum(p[0] for p in current_obstacle) / len(current_obstacle)
                centroid_y = sum(p[1] for p in current_obstacle) / len(current_obstacle)
                avg_distance = sum(p[2] for p in current_obstacle) / len(current_obstacle)
                avg_angle = sum(p[3] for p in current_obstacle) / len(current_obstacle)

                obstacles.append([centroid_x, centroid_y, avg_distance, avg_angle])

        return obstacles


def main(args=None):
    rclpy.init(args=args)
    obstacle_node = ObstacleDetectionNode()

    try:
        rclpy.spin(obstacle_node)
    except KeyboardInterrupt:
        pass
    finally:
        obstacle_node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()