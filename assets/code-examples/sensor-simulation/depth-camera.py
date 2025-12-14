#!/usr/bin/env python3

"""
Depth Camera Simulation Example

This example demonstrates how to simulate a depth camera that publishes data following ROS 2 standards.
"""

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image, CameraInfo
from cv_bridge import CvBridge
import numpy as np
import cv2
import math


class DepthCameraSimulator(Node):
    def __init__(self):
        super().__init__('depth_camera_simulator')

        # Publishers for camera image and depth image
        self.rgb_publisher = self.create_publisher(
            Image,
            '/camera/rgb/image_raw',
            10
        )

        self.depth_publisher = self.create_publisher(
            Image,
            '/camera/depth/image_raw',
            10
        )

        self.info_publisher = self.create_publisher(
            CameraInfo,
            '/camera/camera_info',
            10
        )

        # Camera parameters
        self.width = 640
        self.height = 480
        self.fps = 30

        # CV Bridge for converting between ROS and OpenCV formats
        self.cv_bridge = CvBridge()

        # Timer for camera publishing
        self.camera_timer = self.create_timer(1.0/self.fps, self.publish_camera_images)

        self.get_logger().info('Depth camera simulator initialized')

    def create_rgb_image(self):
        """
        Create a simulated RGB image
        """
        # Create a blank image
        img = np.zeros((self.height, self.width, 3), dtype=np.uint8)

        # Add some test patterns
        # Draw a grid
        for i in range(0, self.width, 50):
            cv2.line(img, (i, 0), (i, self.height), (50, 50, 50), 1)
        for i in range(0, self.height, 50):
            cv2.line(img, (0, i), (self.width, i), (50, 50, 50), 1)

        # Draw some colored shapes at different depths
        cv2.rectangle(img, (100, 100), (200, 200), (255, 0, 0), -1)  # Blue square
        cv2.circle(img, (300, 150), 50, (0, 255, 0), -1)  # Green circle
        cv2.ellipse(img, (450, 150), (60, 40), 0, 0, 360, (0, 0, 255), -1)  # Red ellipse

        # Add some noise to make it more realistic
        noise = np.random.normal(0, 10, img.shape).astype(np.int16)
        img = np.clip(img.astype(np.int16) + noise, 0, 255).astype(np.uint8)

        return img

    def create_depth_image(self):
        """
        Create a simulated depth image
        """
        # Create a depth image (values in meters)
        depth_img = np.ones((self.height, self.width), dtype=np.float32) * 10.0  # Default max distance

        # Create some depth regions
        # Region 1: Close object at (100, 100)-(200, 200)
        depth_img[100:200, 100:200] = 2.0  # 2 meters away

        # Region 2: Medium distance object at (300, 100)-(400, 200)
        depth_img[100:200, 300:400] = 4.0  # 4 meters away

        # Region 3: Far object at (450, 100)-(550, 200)
        depth_img[100:200, 450:550] = 6.0  # 6 meters away

        # Add some noise to make it more realistic
        noise = np.random.normal(0, 0.01, depth_img.shape).astype(np.float32)  # 1cm noise
        depth_img = np.clip(depth_img + noise, 0.1, 10.0)  # Clamp between 0.1m and 10m

        return depth_img

    def publish_camera_images(self):
        """
        Publish simulated RGB and depth camera images
        """
        # Create RGB image
        rgb_img = self.create_rgb_image()

        # Convert OpenCV image to ROS Image message
        rgb_msg = self.cv_bridge.cv2_to_imgmsg(rgb_img, encoding='bgr8')
        rgb_msg.header.stamp = self.get_clock().now().to_msg()
        rgb_msg.header.frame_id = 'camera_link'

        # Create depth image
        depth_img = self.create_depth_image()

        # Convert OpenCV depth image to ROS Image message
        depth_msg = self.cv_bridge.cv2_to_imgmsg(depth_img, encoding='32FC1')
        depth_msg.header.stamp = self.get_clock().now().to_msg()
        depth_msg.header.frame_id = 'camera_link'

        # Publish images
        self.rgb_publisher.publish(rgb_msg)
        self.depth_publisher.publish(depth_msg)

        # Create and publish camera info
        self.publish_camera_info()

        self.get_logger().info(f'Published camera images: {self.width}x{self.height}')

    def publish_camera_info(self):
        """
        Publish camera information
        """
        info_msg = CameraInfo()
        info_msg.header.stamp = self.get_clock().now().to_msg()
        info_msg.header.frame_id = 'camera_link'

        # Image dimensions
        info_msg.width = self.width
        info_msg.height = self.height

        # Camera intrinsic parameters (for a typical camera)
        # These would be calibrated values in a real system
        fx = self.width / (2 * math.tan(math.radians(60) / 2))  # Approximate focal length
        fy = fx  # Square pixels
        cx = self.width / 2  # Principal point x
        cy = self.height / 2  # Principal point y

        info_msg.k = [fx, 0.0, cx,
                      0.0, fy, cy,
                      0.0, 0.0, 1.0]

        # Distortion coefficients (assuming no distortion for simplicity)
        info_msg.d = [0.0, 0.0, 0.0, 0.0, 0.0]

        # Rectification matrix (identity for monocular camera)
        info_msg.r = [1.0, 0.0, 0.0,
                      0.0, 1.0, 0.0,
                      0.0, 0.0, 1.0]

        # Projection matrix
        info_msg.p = [fx, 0.0, cx, 0.0,
                      0.0, fy, cy, 0.0,
                      0.0, 0.0, 1.0, 0.0]

        self.info_publisher.publish(info_msg)


def main(args=None):
    rclpy.init(args=args)
    camera_sim = DepthCameraSimulator()

    try:
        rclpy.spin(camera_sim)
    except KeyboardInterrupt:
        camera_sim.get_logger().info('Shutting down depth camera simulator...')
    finally:
        camera_sim.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()