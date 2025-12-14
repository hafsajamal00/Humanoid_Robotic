#!/usr/bin/env python3

"""
Sensor Data Visualization Example

This example demonstrates how to create a ROS 2 node that subscribes to multiple sensor types
and provides visualization of the sensor data.
"""

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan, Imu, Image
from cv_bridge import CvBridge
import cv2
import numpy as np
import math


class SensorVisualizationNode(Node):
    def __init__(self):
        super().__init__('sensor_visualization_node')

        # Initialize CV Bridge for image processing
        self.bridge = CvBridge()

        # Create subscriptions for different sensor types
        self.lidar_subscription = self.create_subscription(
            LaserScan,
            'scan',
            self.lidar_callback,
            10
        )

        self.imu_subscription = self.create_subscription(
            Imu,
            'imu/data',
            self.imu_callback,
            10
        )

        self.camera_subscription = self.create_subscription(
            Image,
            'camera/image_raw',
            self.camera_callback,
            10
        )

        # Store sensor data for visualization
        self.latest_lidar = None
        self.latest_imu = None
        self.latest_image = None

        # Visualization settings
        self.visualization_size = 400  # Size of visualization window
        self.lidar_max_range = 10.0   # Maximum range for LIDAR visualization

        self.get_logger().info('Sensor Visualization node initialized')

    def lidar_callback(self, msg):
        """Process LIDAR data and store for visualization"""
        self.latest_lidar = msg
        self.get_logger().info(f'LIDAR: {len(msg.ranges)} readings')

    def imu_callback(self, msg):
        """Process IMU data and store for visualization"""
        self.latest_imu = msg

        # Extract orientation for display
        orientation = msg.orientation
        roll, pitch, yaw = self.quaternion_to_euler(
            orientation.x, orientation.y, orientation.z, orientation.w
        )

        self.get_logger().info(
            f'IMU: Roll={math.degrees(roll):.1f}°, Pitch={math.degrees(pitch):.1f}°, Yaw={math.degrees(yaw):.1f}°'
        )

    def camera_callback(self, msg):
        """Process camera data and store for visualization"""
        try:
            self.latest_image = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
            height, width = self.latest_image.shape[:2]
            self.get_logger().info(f'Camera: {width}x{height} image')
        except Exception as e:
            self.get_logger().error(f'Error converting image: {str(e)}')

    def quaternion_to_euler(self, x, y, z, w):
        """Convert quaternion to Euler angles"""
        sinr_cosp = 2 * (w * x + y * z)
        cosr_cosp = 1 - 2 * (x * x + y * y)
        roll = math.atan2(sinr_cosp, cosr_cosp)

        sinp = 2 * (w * y - z * x)
        if abs(sinp) >= 1:
            pitch = math.copysign(math.pi / 2, sinp)
        else:
            pitch = math.asin(sinp)

        siny_cosp = 2 * (w * z + x * y)
        cosy_cosp = 1 - 2 * (y * y + z * z)
        yaw = math.atan2(siny_cosp, cosy_cosp)

        return roll, pitch, yaw

    def visualize_sensors(self):
        """Create a visualization combining all sensor data"""
        # Create a blank image for visualization
        viz_image = np.zeros((self.visualization_size, self.visualization_size, 3), dtype=np.uint8)

        # Visualize LIDAR data if available
        if self.latest_lidar:
            self.visualize_lidar(viz_image, self.latest_lidar)

        # Visualize IMU data if available
        if self.latest_imu:
            self.visualize_imu(viz_image, self.latest_imu)

        # Add text labels
        cv2.putText(viz_image, 'Sensor Visualization', (10, 20),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1, cv2.LINE_AA)
        cv2.putText(viz_image, 'LIDAR: Blue, IMU: Red', (10, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1, cv2.LINE_AA)

        return viz_image

    def visualize_lidar(self, image, lidar_msg):
        """Visualize LIDAR data as a polar plot"""
        center_x, center_y = self.visualization_size // 2, self.visualization_size // 2
        scale = (self.visualization_size // 2 - 20) / self.lidar_max_range

        for i, range_val in enumerate(lidar_msg.ranges):
            if 0 < range_val < self.lidar_max_range:
                # Calculate angle for this reading
                angle = lidar_msg.angle_min + i * lidar_msg.angle_increment

                # Convert polar to Cartesian coordinates
                x = int(center_x + range_val * scale * math.cos(angle))
                y = int(center_y + range_val * scale * math.sin(angle))

                # Draw the point
                cv2.circle(image, (x, y), 2, (255, 0, 0), -1)  # Blue for LIDAR

    def visualize_imu(self, image, imu_msg):
        """Visualize IMU orientation"""
        # Extract orientation
        orientation = imu_msg.orientation
        roll, pitch, yaw = self.quaternion_to_euler(
            orientation.x, orientation.y, orientation.z, orientation.w
        )

        # Draw orientation as a simple compass
        center_x, center_y = 50, self.visualization_size - 50
        arrow_length = 30

        # Calculate arrow direction based on yaw
        end_x = int(center_x + arrow_length * math.cos(yaw))
        end_y = int(center_y + arrow_length * math.sin(yaw))

        # Draw compass
        cv2.circle(image, (center_x, center_y), 35, (0, 0, 255), 1)  # Red circle for compass
        cv2.arrowedLine(image, (center_x, center_y), (end_x, end_y), (0, 0, 255), 2)  # Red arrow for orientation
        cv2.putText(image, 'N', (center_x - 5, center_y - 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 255), 1, cv2.LINE_AA)


def main(args=None):
    rclpy.init(args=args)

    viz_node = SensorVisualizationNode()

    try:
        while rclpy.ok():
            rclpy.spin_once(viz_node, timeout_sec=0.01)

            # Create and display visualization
            if viz_node.latest_lidar or viz_node.latest_imu:
                viz_image = viz_node.visualize_sensors()
                cv2.imshow('Sensor Visualization', viz_image)

                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'):
                    break

    except KeyboardInterrupt:
        pass
    finally:
        # Clean up OpenCV windows
        cv2.destroyAllWindows()
        viz_node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()