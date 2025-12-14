#!/usr/bin/env python3

"""
Perception: Feature Extraction Example

This example demonstrates how to create a perception pipeline that extracts features
from camera images in ROS 2.
"""

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2
import numpy as np


class FeatureExtractionNode(Node):
    def __init__(self):
        super().__init__('feature_extraction_node')

        # Initialize CV Bridge
        self.bridge = CvBridge()

        # Subscribe to camera data
        self.subscription = self.create_subscription(
            Image,
            'camera/image_raw',
            self.image_callback,
            10
        )

        # Publisher for processed image with features highlighted
        self.feature_publisher = self.create_publisher(
            Image,
            'camera/features',
            10
        )

        # Parameters for feature extraction
        self.min_area = 100      # Minimum area for a contour to be considered a feature
        self.max_area = 10000    # Maximum area to filter out large background elements

        self.get_logger().info('Feature Extraction Node initialized')

    def image_callback(self, msg):
        """
        Process camera image to extract features
        """
        try:
            # Convert ROS Image to OpenCV
            cv_image = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')

            # Extract features and draw them on the image
            processed_image = self.extract_features(cv_image)

            # Publish the processed image
            result_msg = self.bridge.cv2_to_imgmsg(processed_image, encoding='bgr8')
            self.feature_publisher.publish(result_msg)

        except Exception as e:
            self.get_logger().error(f'Error processing image: {str(e)}')

    def extract_features(self, image):
        """
        Extract features from the image and highlight them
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
            if self.min_area < area < self.max_area:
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

            # Draw bounding rectangle
            x, y, w, h = cv2.boundingRect(contour)
            cv2.rectangle(result_image, (x, y), (x + w, y + h), (255, 0, 255), 1)

        # Add feature count to the image
        cv2.putText(result_image, f'Features: {len(significant_contours)}', (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

        return result_image


def main(args=None):
    rclpy.init(args=args)
    feature_node = FeatureExtractionNode()

    try:
        rclpy.spin(feature_node)
    except KeyboardInterrupt:
        pass
    finally:
        feature_node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()