#!/usr/bin/env python3

"""
Perception: Point Cloud Processing Example

This example demonstrates how to create a perception pipeline that processes
3D point cloud data in ROS 2.
"""

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import PointCloud2, PointField
from std_msgs.msg import Header
import numpy as np
import struct


class PointCloudProcessingNode(Node):
    def __init__(self):
        super().__init__('point_cloud_processing_node')

        # Subscribe to point cloud data
        self.subscription = self.create_subscription(
            PointCloud2,
            'point_cloud',
            self.pointcloud_callback,
            10
        )

        # Publisher for processed point cloud (filtered)
        self.processed_publisher = self.create_publisher(
            PointCloud2,
            'point_cloud_filtered',
            10
        )

        # Parameters for point cloud processing
        self.ground_level = 0.1    # Height threshold to identify ground points
        self.min_height = -0.5     # Minimum height for points of interest
        self.max_height = 2.0      # Maximum height for points of interest
        self.min_distance = 0.5    # Minimum distance from robot
        self.max_distance = 10.0   # Maximum distance from robot

        self.get_logger().info('Point Cloud Processing Node initialized')

    def pointcloud_callback(self, msg):
        """
        Process point cloud data
        """
        # Convert PointCloud2 message to numpy array
        points = self.pointcloud_to_array(msg)

        if len(points) == 0:
            return

        # Process the point cloud
        processed_points = self.process_pointcloud(points)

        # Create and publish processed point cloud
        if len(processed_points) > 0:
            processed_msg = self.array_to_pointcloud2(processed_points, msg.header)
            self.processed_publisher.publish(processed_msg)

        self.get_logger().info(f'Processed {len(points)} points -> {len(processed_points)} points')

    def pointcloud_to_array(self, cloud_msg):
        """
        Convert PointCloud2 message to numpy array of points [x, y, z]
        """
        # Read the binary data
        points = []

        # Get the format of the point cloud
        field_names = [field.name for field in cloud_msg.fields]
        field_offsets = [field.offset for field in cloud_msg.fields]

        # Calculate point step (size of each point in bytes)
        point_step = cloud_msg.point_step

        # Parse each point
        for i in range(cloud_msg.width * cloud_msg.height):
            start_idx = i * point_step

            # Extract x, y, z values (assuming they are at offsets 0, 4, 8)
            x = struct.unpack('f', cloud_msg.data[start_idx:start_idx+4])[0]
            y = struct.unpack('f', cloud_msg.data[start_idx+4:start_idx+8])[0]
            z = struct.unpack('f', cloud_msg.data[start_idx+8:start_idx+12])[0]

            points.append([x, y, z])

        return np.array(points, dtype=np.float32)

    def process_pointcloud(self, points):
        """
        Process point cloud to filter and extract features
        """
        # Calculate distances from origin
        distances = np.sqrt(points[:, 0]**2 + points[:, 1]**2)

        # Apply filters
        # 1. Height filter (remove ground and points too high)
        height_mask = (points[:, 2] > self.min_height) & (points[:, 2] < self.max_height)

        # 2. Distance filter (remove points too close or too far)
        distance_mask = (distances > self.min_distance) & (distances < self.max_distance)

        # 3. Ground filter (remove ground points)
        ground_mask = points[:, 2] > self.ground_level

        # Combine all filters
        combined_mask = height_mask & distance_mask & ground_mask

        # Get filtered points
        filtered_points = points[combined_mask]

        # Additional processing: detect planar surfaces (e.g., tabletops)
        if len(filtered_points) > 100:  # Only if we have enough points
            # Simple plane detection - look for points with similar z values
            z_values = filtered_points[:, 2]
            z_mean = np.mean(z_values)
            z_std = np.std(z_values)

            # Points that are part of a horizontal surface (low z variation)
            surface_mask = np.abs(z_values - z_mean) < (0.2 * z_std + 0.05)  # 5cm tolerance

            if np.sum(surface_mask) > 50:  # If we have a significant surface
                self.get_logger().info(f'Detected horizontal surface at z ≈ {z_mean:.2f}m')

        return filtered_points

    def array_to_pointcloud2(self, points, header):
        """
        Convert numpy array of points to PointCloud2 message
        """
        # Create PointCloud2 message
        cloud_msg = PointCloud2()
        cloud_msg.header = header

        # Define fields (x, y, z coordinates)
        fields = [
            PointField(name='x', offset=0, datatype=PointField.FLOAT32, count=1),
            PointField(name='y', offset=4, datatype=PointField.FLOAT32, count=1),
            PointField(name='z', offset=8, datatype=PointField.FLOAT32, count=1)
        ]
        cloud_msg.fields = fields
        cloud_msg.point_step = 12  # 3 floats * 4 bytes each
        cloud_msg.row_step = cloud_msg.point_step * len(points)
        cloud_msg.height = 1
        cloud_msg.width = len(points)
        cloud_msg.is_dense = True

        # Pack points into binary data
        if len(points) > 0:
            # Convert points to bytes
            points_array = np.array(points, dtype=np.float32)
            cloud_msg.data = points_array.tobytes()
        else:
            cloud_msg.data = b''

        return cloud_msg


def main(args=None):
    rclpy.init(args=args)
    pc_node = PointCloudProcessingNode()

    try:
        rclpy.spin(pc_node)
    except KeyboardInterrupt:
        pass
    finally:
        pc_node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()