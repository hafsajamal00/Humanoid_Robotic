#!/usr/bin/env python3

"""
Perception Integration Example

This example demonstrates how to integrate perception pipelines with sensor data
from multiple sources (LIDAR, Camera) as learned in User Story 1.
"""

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan, Image
from cv_bridge import CvBridge
import cv2
import numpy as np


class PerceptionIntegrationNode(Node):
    def __init__(self):
        super().__init__('perception_integration_node')

        # Initialize CV Bridge for image processing
        self.bridge = CvBridge()

        # Subscribe to sensor data (from User Story 1)
        self.lidar_subscription = self.create_subscription(
            LaserScan,
            'scan',
            self.lidar_callback,
            10
        )

        self.camera_subscription = self.create_subscription(
            Image,
            'camera/image_raw',
            self.camera_callback,
            10
        )

        # Publishers for processed data
        self.obstacle_publisher = self.create_publisher(
            LaserScan,
            'obstacles_filtered',
            10
        )

        self.feature_publisher = self.create_publisher(
            Image,
            'features_highlighted',
            10
        )

        # Store latest sensor data
        self.latest_lidar = None
        self.latest_camera = None

        # Processing parameters
        self.min_obstacle_distance = 1.0  # meters
        self.min_area = 100               # minimum area for features

        self.get_logger().info('Perception Integration Node initialized')

    def lidar_callback(self, msg):
        """
        Process LIDAR data using perception techniques
        """
        self.latest_lidar = msg

        # Apply perception processing to LIDAR data
        processed_scan = self.process_lidar_perception(msg)

        # Publish processed data
        self.obstacle_publisher.publish(processed_scan)

    def camera_callback(self, msg):
        """
        Process camera data using perception techniques
        """
        try:
            cv_image = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
            self.latest_camera = cv_image

            # Apply perception processing to camera data
            processed_image = self.process_camera_perception(cv_image)

            # Publish processed image
            result_msg = self.bridge.cv2_to_imgmsg(processed_image, encoding='bgr8')
            self.feature_publisher.publish(result_msg)

        except Exception as e:
            self.get_logger().error(f'Error processing camera image: {str(e)}')

    def process_lidar_perception(self, scan_msg):
        """
        Apply perception processing to LIDAR data
        This implements obstacle detection as learned in User Story 2
        """
        # Create a copy of the scan message
        processed_scan = LaserScan()
        processed_scan.header = scan_msg.header
        processed_scan.angle_min = scan_msg.angle_min
        processed_scan.angle_max = scan_msg.angle_max
        processed_scan.angle_increment = scan_msg.angle_increment
        processed_scan.time_increment = scan_msg.time_increment
        processed_scan.scan_time = scan_msg.scan_time
        processed_scan.range_min = scan_msg.range_min
        processed_scan.range_max = scan_msg.range_max

        # Apply filtering: keep only ranges that are likely obstacles
        processed_ranges = []
        for range_val in scan_msg.ranges:
            if 0 < range_val < self.min_obstacle_distance:
                # This range is likely an obstacle
                processed_ranges.append(range_val)
            else:
                # This range is either too far or invalid, mark as invalid
                processed_ranges.append(float('inf'))

        processed_scan.ranges = processed_ranges
        return processed_scan

    def process_camera_perception(self, image):
        """
        Apply perception processing to camera data
        This implements feature extraction as learned in User Story 2
        """
        # Create a copy of the image to draw on
        result_image = image.copy()

        # Convert to grayscale for processing
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        # Apply Gaussian blur to reduce noise
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)

        # Apply threshold to create binary image
        _, thresh = cv2.threshold(blurred, 127, 255, cv2.THRESH_BINARY)

        # Find contours (potential features)
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        # Filter contours by area to identify significant features
        significant_contours = []
        for contour in contours:
            area = cv2.contourArea(contour)
            if self.min_area < area:  # Only consider large enough features
                significant_contours.append(contour)

        # Draw contours and their properties on the result image
        for i, contour in enumerate(significant_contours):
            # Draw the contour
            cv2.drawContours(result_image, [contour], -1, (0, 255, 0), 2)

            # Calculate and draw center of mass
            M = cv2.moments(contour)
            if M["m00"] != 0:
                cx = int(M["m10"] / M["m00"])
                cy = int(M["m01"] / M["m00"])
                cv2.circle(result_image, (cx, cy), 5, (255, 0, 0), -1)

                # Draw area information
                area = cv2.contourArea(contour)
                cv2.putText(result_image, f'Area: {int(area)}', (cx - 30, cy - 20),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)

        # Add feature count to the image
        cv2.putText(result_image, f'Features: {len(significant_contours)}', (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

        return result_image

    def integrate_sensor_data(self):
        """
        Integrate data from multiple sensors using perception techniques
        """
        if self.latest_lidar is None or self.latest_camera is None:
            return  # Wait for both sensors to have data

        # Example integration: use LIDAR to identify region of interest in camera
        # This is a simplified example - real integration would be more sophisticated
        self.get_logger().info('Integrating LIDAR and camera perception data')

        # Find the closest obstacle direction from LIDAR
        min_distance = float('inf')
        closest_angle_index = -1

        for i, range_val in enumerate(self.latest_lidar.ranges):
            if 0 < range_val < min_distance:
                min_distance = range_val
                closest_angle_index = i

        if closest_angle_index != -1:
            closest_angle = (self.latest_lidar.angle_min +
                           closest_angle_index * self.latest_lidar.angle_increment)

            self.get_logger().info(
                f'Closest obstacle: {min_distance:.2f}m at {np.degrees(closest_angle):.1f}°'
            )

            # In a real system, we might use this information to focus camera processing
            # on the relevant area, or to validate camera features with LIDAR data


def main(args=None):
    rclpy.init(args=args)
    integration_node = PerceptionIntegrationNode()

    # Timer to integrate sensor data periodically
    integration_timer = integration_node.create_timer(0.5, integration_node.integrate_sensor_data)

    try:
        rclpy.spin(integration_node)
    except KeyboardInterrupt:
        pass
    finally:
        integration_node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()