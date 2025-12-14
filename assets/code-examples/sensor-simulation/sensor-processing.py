#!/usr/bin/env python3

"""
Sensor Data Processing Example

This example demonstrates how to process data from multiple sensors to create a perception pipeline.
"""

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan, Imu, Image
from geometry_msgs.msg import Point, PoseWithCovarianceStamped
from nav_msgs.msg import OccupancyGrid
from cv_bridge import CvBridge
import numpy as np
import math
import cv2
from scipy.spatial.transform import Rotation as R


class SensorProcessor(Node):
    def __init__(self):
        super().__init__('sensor_processor')

        # Subscribers for sensor data
        self.lidar_subscriber = self.create_subscription(
            LaserScan,
            '/scan',
            self.lidar_callback,
            10
        )

        self.imu_subscriber = self.create_subscription(
            Imu,
            '/imu/data',
            self.imu_callback,
            10
        )

        self.camera_subscriber = self.create_subscription(
            Image,
            '/camera/rgb/image_raw',
            self.camera_callback,
            10
        )

        # Publishers for processed data
        self.obstacle_publisher = self.create_publisher(
            Point,
            '/nearest_obstacle',
            10
        )

        self.map_publisher = self.create_publisher(
            OccupancyGrid,
            '/processed_map',
            10
        )

        self.pose_publisher = self.create_publisher(
            PoseWithCovarianceStamped,
            '/estimated_pose',
            10
        )

        # CV Bridge for image processing
        self.cv_bridge = CvBridge()

        # State variables
        self.current_pose = np.array([0.0, 0.0, 0.0])  # x, y, theta
        self.pose_covariance = np.eye(3) * 0.1  # Initial uncertainty

        # Timer for fusion cycle
        self.processing_timer = self.create_timer(0.05, self.process_sensors)  # 20 Hz

        self.get_logger().info('Sensor processor initialized')

    def lidar_callback(self, msg):
        """
        Process LiDAR data to detect obstacles and update map
        """
        # Find the nearest obstacle in the forward direction (+/- 30 degrees)
        # Calculate indices for forward sector (assuming -pi to pi range)
        angle_increment = msg.angle_increment
        forward_start_angle = -math.pi / 6  # -30 degrees
        forward_end_angle = math.pi / 6     # 30 degrees

        forward_start_idx = int((forward_start_angle - msg.angle_min) / angle_increment)
        forward_end_idx = int((forward_end_angle - msg.angle_min) / angle_increment)

        # Ensure indices are within valid range
        forward_start_idx = max(0, min(forward_start_idx, len(msg.ranges)))
        forward_end_idx = max(0, min(forward_end_idx, len(msg.ranges)))

        if forward_start_idx < len(msg.ranges) and forward_end_idx < len(msg.ranges):
            forward_ranges = msg.ranges[forward_start_idx:forward_end_idx]

            # Filter out invalid measurements (inf, NaN)
            valid_ranges = []
            valid_indices = []
            for i, r in enumerate(forward_ranges):
                if r != float('inf') and not math.isnan(r) and msg.range_min <= r <= msg.range_max:
                    valid_ranges.append(r)
                    valid_indices.append(i + forward_start_idx)

            if valid_ranges:
                min_range_idx = valid_ranges.index(min(valid_ranges))
                min_range = valid_ranges[min_range_idx]
                min_idx = valid_indices[min_range_idx]

                # Calculate angle of nearest obstacle
                obstacle_angle = msg.angle_min + min_idx * angle_increment

                # Create obstacle point in robot's frame
                obstacle_point = Point()
                obstacle_point.x = min_range * math.cos(obstacle_angle)
                obstacle_point.y = min_range * math.sin(obstacle_angle)
                obstacle_point.z = 0.0  # Assume obstacle is on ground plane

                # Publish nearest obstacle
                self.obstacle_publisher.publish(obstacle_point)

                self.get_logger().info(f'Nearest obstacle: {min_range:.2f}m at angle {math.degrees(obstacle_angle):.1f}°')

    def imu_callback(self, msg):
        """
        Process IMU data for orientation and stability
        """
        # Extract orientation from quaternion
        w, x, y, z = msg.orientation.w, msg.orientation.x, msg.orientation.y, msg.orientation.z

        # Convert to Euler angles
        sinr_cosp = 2 * (w * x + y * z)
        cosr_cosp = 1 - 2 * (x * x + y * y)
        roll = math.atan2(sinr_cosp, cosr_cosp)

        sinp = 2 * (w * y - z * x)
        pitch = math.asin(sinp)

        siny_cosp = 2 * (w * z + x * y)
        cosy_cosp = 1 - 2 * (y * y + z * z)
        yaw = math.atan2(siny_cosp, cosy_cosp)

        # Check for stability (roll and pitch near zero)
        stability_threshold = 0.2  # 0.2 radians ≈ 11 degrees
        is_stable = abs(roll) < stability_threshold and abs(pitch) < stability_threshold

        if not is_stable:
            self.get_logger().warn(f'Robot unstable! Roll: {math.degrees(roll):.1f}°, Pitch: {math.degrees(pitch):.1f}°')
        else:
            self.get_logger().info(f'Robot stable. Roll: {math.degrees(roll):.1f}°, Pitch: {math.degrees(pitch):.1f}°')

        # Update pose estimate based on IMU data
        dt = 0.01  # Assuming 100 Hz IMU data
        self.current_pose[2] += yaw * dt  # Update heading

        # Update uncertainty based on IMU measurements
        self.pose_covariance[2, 2] += 0.001  # Increase heading uncertainty

    def camera_callback(self, msg):
        """
        Process camera data for object detection
        """
        try:
            # Convert ROS Image to OpenCV format
            cv_image = self.cv_bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')

            # Simple color-based object detection (looking for red objects)
            hsv = cv2.cvtColor(cv_image, cv2.COLOR_BGR2HSV)

            # Define range for red color
            lower_red1 = np.array([0, 50, 50])
            upper_red1 = np.array([10, 255, 255])
            lower_red2 = np.array([170, 50, 50])
            upper_red2 = np.array([180, 255, 255])

            # Create masks for red color
            mask1 = cv2.inRange(hsv, lower_red1, upper_red1)
            mask2 = cv2.inRange(hsv, lower_red2, upper_red2)
            red_mask = mask1 + mask2

            # Find contours of red objects
            contours, _ = cv2.findContours(red_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

            # Process contours to find significant red objects
            for contour in contours:
                area = cv2.contourArea(contour)
                if area > 1000:  # Only consider objects larger than 1000 pixels
                    # Calculate center of the object
                    moments = cv2.moments(contour)
                    if moments['m00'] != 0:
                        cx = int(moments['m10'] / moments['m00'])
                        cy = int(moments['m01'] / moments['m00'])

                        self.get_logger().info(f'Red object detected at ({cx}, {cy}) with area {area}')

        except Exception as e:
            self.get_logger().error(f'Error processing camera image: {e}')

    def process_sensors(self):
        """
        Process data from all sensors and perform fusion
        """
        # This is where sensor fusion would happen
        # For this example, we'll just publish the current estimated pose

        self.publish_estimated_pose()

    def publish_estimated_pose(self):
        """
        Publish the estimated pose based on sensor fusion
        """
        pose_msg = PoseWithCovarianceStamped()
        pose_msg.header.stamp = self.get_clock().now().to_msg()
        pose_msg.header.frame_id = 'map'

        # Set pose
        pose_msg.pose.pose.position.x = float(self.current_pose[0])
        pose_msg.pose.pose.position.y = float(self.current_pose[1])
        pose_msg.pose.pose.position.z = 0.0  # Assume 2D navigation

        # Convert heading to quaternion
        heading = self.current_pose[2]
        w = math.cos(heading / 2)
        z = math.sin(heading / 2)
        pose_msg.pose.pose.orientation.w = w
        pose_msg.pose.pose.orientation.x = 0.0
        pose_msg.pose.pose.orientation.y = 0.0
        pose_msg.pose.pose.orientation.z = z

        # Set covariance
        cov_matrix = self.pose_covariance.flatten()
        pose_msg.pose.covariance = [float(val) for val in cov_matrix]

        self.pose_publisher.publish(pose_msg)

    def create_occupancy_map(self, lidar_data):
        """
        Create an occupancy map from LiDAR data
        """
        # This is a simplified example of occupancy mapping
        # In a real implementation, this would be more sophisticated
        map_msg = OccupancyGrid()
        map_msg.header.stamp = self.get_clock().now().to_msg()
        map_msg.header.frame_id = 'map'

        # Map parameters
        map_resolution = 0.1  # 10cm per cell
        map_width = 200  # 20m wide
        map_height = 200  # 20m tall
        map_origin_x = -10.0  # Center of map at (0,0)
        map_origin_y = -10.0

        map_msg.info.resolution = map_resolution
        map_msg.info.width = map_width
        map_msg.info.height = map_height
        map_msg.info.origin.position.x = map_origin_x
        map_msg.info.origin.position.y = map_origin_y
        map_msg.info.origin.position.z = 0.0
        map_msg.info.origin.orientation.w = 1.0

        # Initialize map with unknown values
        map_data = [-1] * (map_width * map_height)  # -1 = unknown

        # Process LiDAR ranges to update map
        if lidar_data:
            for i, range_val in enumerate(lidar_data.ranges):
                if range_val != float('inf') and not math.isnan(range_val):
                    # Calculate angle of this range measurement
                    angle = lidar_data.angle_min + i * lidar_data.angle_increment

                    # Calculate world coordinates of obstacle
                    world_x = range_val * math.cos(angle)
                    world_y = range_val * math.sin(angle)

                    # Convert to map coordinates
                    map_x = int((world_x - map_origin_x) / map_resolution)
                    map_y = int((world_y - map_origin_y) / map_resolution)

                    # Check if coordinates are within map bounds
                    if 0 <= map_x < map_width and 0 <= map_y < map_height:
                        # Mark as occupied (100 = definitely occupied)
                        map_data[map_y * map_width + map_x] = 100

        map_msg.data = map_data
        return map_msg


def main(args=None):
    rclpy.init(args=args)
    processor = SensorProcessor()

    try:
        rclpy.spin(processor)
    except KeyboardInterrupt:
        processor.get_logger().info('Shutting down sensor processor...')
    finally:
        processor.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()