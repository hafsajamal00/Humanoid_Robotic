#!/usr/bin/env python3

"""
Basic Camera Sensor Example

This example demonstrates how to create a ROS 2 node that subscribes to camera data.
It processes the image data and displays it using OpenCV.
"""

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2
import numpy as np


class CameraSubscriber(Node):
    def __init__(self):
        super().__init__('camera_subscriber')

        # Initialize CV Bridge to convert ROS Image messages to OpenCV format
        self.bridge = CvBridge()

        # Create subscription to camera data
        self.subscription = self.create_subscription(
            Image,
            'camera/image_raw',  # Standard camera topic name
            self.camera_callback,
            10  # QoS depth
        )

        self.get_logger().info('Camera Subscriber node initialized')

    def camera_callback(self, msg):
        """
        Process incoming camera data
        """
        try:
            # Convert ROS Image message to OpenCV image
            cv_image = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')

            # Get image information
            height, width, channels = cv_image.shape
            self.get_logger().info(f'Camera Image: {width}x{height}, {channels} channels')

            # Display the image using OpenCV
            cv2.imshow('Camera Feed', cv_image)
            key = cv2.waitKey(1) & 0xFF

            # Exit on 'q' key press
            if key == ord('q'):
                self.get_logger().info('Quitting camera display...')
                cv2.destroyAllWindows()

        except Exception as e:
            self.get_logger().error(f'Error processing camera image: {str(e)}')


def main(args=None):
    rclpy.init(args=args)

    camera_subscriber = CameraSubscriber()

    try:
        rclpy.spin(camera_subscriber)
    except KeyboardInterrupt:
        pass
    finally:
        # Clean up OpenCV windows
        cv2.destroyAllWindows()
        camera_subscriber.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()