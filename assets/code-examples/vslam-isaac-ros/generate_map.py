#!/usr/bin/env python3
"""
Isaac ROS VSLAM Map Generation Example
This script demonstrates how to generate and work with maps from Isaac ROS VSLAM
"""

import numpy as np
import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy
from sensor_msgs.msg import PointCloud2, PointField
from sensor_msgs_py import point_cloud2
from geometry_msgs.msg import PoseStamped, TransformStamped
from nav_msgs.msg import OccupancyGrid, MapMetaData
from std_msgs.msg import Header
from tf2_ros import TransformBroadcaster
import tf2_ros
import tf2_geometry_msgs
from builtin_interfaces.msg import Time
import time
from typing import List, Tuple, Optional, Dict
import struct
import math


class VSLAMMapGenerator(Node):
    """
    Node to demonstrate Isaac ROS VSLAM map generation and management
    """
    def __init__(self):
        super().__init__('vslam_map_generator')
        
        # Declare parameters
        self.declare_parameter('map_resolution', 0.05)  # meters per cell
        self.declare_parameter('map_width', 20.0)      # meters
        self.declare_parameter('map_height', 20.0)     # meters
        self.declare_parameter('map_origin_x', -10.0)  # meters
        self.declare_parameter('map_origin_y', -10.0)  # meters
        self.declare_parameter('publish_pointcloud', True)
        self.declare_parameter('publish_occupancy_grid', True)
        self.declare_parameter('max_map_points', 50000)
        
        # Get parameters
        self.map_resolution = self.get_parameter('map_resolution').value
        self.map_width = self.get_parameter('map_width').value
        self.map_height = self.get_parameter('map_height').value
        self.map_origin_x = self.get_parameter('map_origin_x').value
        self.map_origin_y = self.get_parameter('map_origin_y').value
        self.publish_pointcloud = self.get_parameter('publish_pointcloud').value
        self.publish_occupancy_grid = self.get_parameter('publish_occupancy_grid').value
        self.max_map_points = self.get_parameter('max_map_points').value
        
        # Calculate map dimensions in cells
        self.map_width_cells = int(self.map_width / self.map_resolution)
        self.map_height_cells = int(self.map_height / self.map_resolution)
        
        # Initialize map data
        self.point_cloud_data = np.zeros((0, 3), dtype=np.float32)  # x, y, z
        self.color_data = np.zeros((0, 3), dtype=np.uint8)  # r, g, b
        self.occupancy_grid = np.full((self.map_height_cells, self.map_width_cells), -1, dtype=np.int8)  # -1 = unknown
        
        # Publishers
        qos_profile = QoSProfile(
            reliability=ReliabilityPolicy.RELIABLE,
            history=HistoryPolicy.KEEP_LAST,
            depth=1
        )
        
        if self.publish_pointcloud:
            self.pointcloud_pub = self.create_publisher(PointCloud2, '/vslam/pointcloud_map', qos_profile)
        
        if self.publish_occupancy_grid:
            self.occupancy_grid_pub = self.create_publisher(OccupancyGrid, '/vslam/occupancy_map', qos_profile)
        
        # TF broadcaster for map frame
        self.tf_broadcaster = TransformBroadcaster(self)
        
        # Subscribers (for demonstration, simulating VSLAM pose and point data)
        self.pose_sub = self.create_subscription(
            PoseStamped, '/visual_slam/pose', self.pose_callback, qos_profile)
        
        # Timer to simulate map updates
        self.map_update_timer = self.create_timer(2.0, self.update_map)
        
        # Initialize map frame transform
        self.publish_map_transform()
        
        self.get_logger().info("VSLAM Map Generator initialized")
        self.get_logger().info(f"Map size: {self.map_width}m x {self.map_height}m at resolution {self.map_resolution}m/cell")

    def pose_callback(self, msg: PoseStamped):
        """
        Handle pose updates from VSLAM system
        """
        self.get_logger().debug(f"Received pose update at ({msg.pose.position.x}, {msg.pose.position.y})")

    def add_point_to_map(self, x: float, y: float, z: float, r: int = 255, g: int = 255, b: int = 255):
        """
        Add a point to the map with color information
        """
        if len(self.point_cloud_data) >= self.max_map_points:
            # Remove oldest points when at max capacity
            self.point_cloud_data = np.delete(self.point_cloud_data, 0, axis=0)
            self.color_data = np.delete(self.color_data, 0, axis=0)
        
        # Add new point
        new_point = np.array([[x, y, z]], dtype=np.float32)
        new_color = np.array([[r, g, b]], dtype=np.uint8)
        
        self.point_cloud_data = np.vstack([self.point_cloud_data, new_point])
        self.color_data = np.vstack([self.color_data, new_color])
        
        # Update occupancy grid
        self.update_occupancy_grid(x, y, 100)  # Mark as occupied (value 100)

    def update_occupancy_grid(self, x: float, y: float, value: int):
        """
        Update the occupancy grid at the given position
        """
        # Convert world coordinates to grid coordinates
        grid_x = int((x - self.map_origin_x) / self.map_resolution)
        grid_y = int((y - self.map_origin_y) / self.map_resolution)
        
        # Check bounds
        if 0 <= grid_x < self.map_width_cells and 0 <= grid_y < self.map_height_cells:
            # Update the grid cell with the new value
            self.occupancy_grid[grid_y, grid_x] = value

    def generate_simulated_map_data(self):
        """
        Generate simulated point cloud data to demonstrate map building
        """
        self.get_logger().info("Generating simulated map data...")
        
        # Clear existing map data
        self.point_cloud_data = np.zeros((0, 3), dtype=np.float32)
        self.color_data = np.zeros((0, 3), dtype=np.uint8)
        self.occupancy_grid = np.full((self.map_height_cells, self.map_width_cells), -1, dtype=np.int8)
        
        # Generate points for a simple environment (e.g., room with obstacles)
        np.random.seed(int(time.time()))  # For variation in generated data
        
        # Add wall points (perimeter of the map area)
        wall_thickness = 0.2
        wall_buffer = 1.0  # Space between walls and map edge
        
        # Bottom wall
        y_wall = self.map_origin_y + wall_buffer
        for x in np.arange(self.map_origin_x + wall_buffer, self.map_origin_x + self.map_width - wall_buffer, self.map_resolution):
            for _ in range(2):  # Add multiple points for wall thickness
                y_offset = np.random.uniform(0, wall_thickness)
                self.add_point_to_map(x, y_wall + y_offset, 0.0, 100, 100, 100)
        
        # Top wall
        y_wall = self.map_origin_y + self.map_height - wall_buffer
        for x in np.arange(self.map_origin_x + wall_buffer, self.map_origin_x + self.map_width - wall_buffer, self.map_resolution):
            for _ in range(2):
                y_offset = np.random.uniform(-wall_thickness, 0)
                self.add_point_to_map(x, y_wall + y_offset, 0.0, 100, 100, 100)
        
        # Left wall
        x_wall = self.map_origin_x + wall_buffer
        for y in np.arange(self.map_origin_y + wall_buffer, self.map_origin_y + self.map_height - wall_buffer, self.map_resolution):
            for _ in range(2):
                x_offset = np.random.uniform(0, wall_thickness)
                self.add_point_to_map(x_wall + x_offset, y, 0.0, 100, 100, 100)
        
        # Right wall
        x_wall = self.map_origin_x + self.map_width - wall_buffer
        for y in np.arange(self.map_origin_y + wall_buffer, self.map_origin_y + self.map_height - wall_buffer, self.map_resolution):
            for _ in range(2):
                x_offset = np.random.uniform(-wall_thickness, 0)
                self.add_point_to_map(x_wall + x_offset, y, 0.0, 100, 100, 100)
        
        # Add some obstacle points in the middle
        for _ in range(100):
            x_obs = np.random.uniform(self.map_origin_x + 5, self.map_origin_x + self.map_width - 5)
            y_obs = np.random.uniform(self.map_origin_y + 5, self.map_origin_y + self.map_height - 5)
            z_obs = np.random.uniform(0, 2)  # Height variation
            self.add_point_to_map(x_obs, y_obs, z_obs, 150, 100, 50)  # Different color for obstacles
        
        # Add some furniture points (table)
        table_x = self.map_origin_x + self.map_width/2
        table_y = self.map_origin_y + self.map_height/2
        for _ in range(200):
            x_furniture = table_x + np.random.uniform(-1.0, 1.0)
            y_furniture = table_y + np.random.uniform(-0.5, 0.5)
            z_furniture = np.random.uniform(0.7, 0.8)  # Table height
            self.add_point_to_map(x_furniture, y_furniture, z_furniture, 100, 50, 150)  # Purple for furniture

    def create_pointcloud2_message(self) -> Optional[PointCloud2]:
        """
        Create a PointCloud2 message from our point cloud data
        """
        if len(self.point_cloud_data) == 0:
            return None
        
        header = Header()
        header.stamp = self.get_clock().now().to_msg()
        header.frame_id = 'map'  # Use map frame for consistency
        
        # Define the fields for our point cloud (x, y, z, rgb)
        fields = [
            PointField(name='x', offset=0, datatype=PointField.FLOAT32, count=1),
            PointField(name='y', offset=4, datatype=PointField.FLOAT32, count=1),
            PointField(name='z', offset=8, datatype=PointField.FLOAT32, count=1),
            PointField(name='rgb', offset=12, datatype=PointField.UINT32, count=1)
        ]
        
        # Convert points and colors to the required format
        points_list = []
        for i in range(len(self.point_cloud_data)):
            # Pack RGB values into a single UINT32
            rgb = (self.color_data[i][0] << 16) | (self.color_data[i][1] << 8) | self.color_data[i][2]
            points_list.append([self.point_cloud_data[i][0], 
                               self.point_cloud_data[i][1], 
                               self.point_cloud_data[i][2], 
                               rgb])
        
        # Create the PointCloud2 message
        pointcloud_msg = point_cloud2.create_cloud(header, fields, points_list)
        return pointcloud_msg

    def create_occupancy_grid_message(self) -> Optional[OccupancyGrid]:
        """
        Create an OccupancyGrid message from our occupancy grid data
        """
        if self.occupancy_grid.size == 0:
            return None
        
        header = Header()
        header.stamp = self.get_clock().now().to_msg()
        header.frame_id = 'map'
        
        # Create metadata
        map_metadata = MapMetaData()
        map_metadata.map_load_time = header.stamp
        map_metadata.resolution = self.map_resolution
        map_metadata.width = self.map_width_cells
        map_metadata.height = self.map_height_cells
        
        # Set origin (position of the bottom-left pixel in the map frame)
        map_metadata.origin.position.x = self.map_origin_x
        map_metadata.origin.position.y = self.map_origin_y
        map_metadata.origin.position.z = 0.0
        map_metadata.origin.orientation.x = 0.0
        map_metadata.origin.orientation.y = 0.0
        map_metadata.origin.orientation.z = 0.0
        map_metadata.origin.orientation.w = 1.0
        
        # Flatten the occupancy grid and convert to list
        # Note: ROS2 occupancy grids have (0, 0) at bottom-left, so we need to flip along Y-axis
        flattened_grid = np.flipud(self.occupancy_grid).flatten().tolist()
        
        # Create the message
        occupancy_msg = OccupancyGrid()
        occupancy_msg.header = header
        occupancy_msg.info = map_metadata
        occupancy_msg.data = flattened_grid
        
        return occupancy_msg

    def publish_map_transform(self):
        """
        Publish the transform from odom to map frame
        """
        t = TransformStamped()

        t.header.stamp = self.get_clock().now().to_msg()
        t.header.frame_id = 'odom'
        t.child_frame_id = 'map'

        # For this example, we'll set a simple transform
        # In a real system, this would come from localization
        t.transform.translation.x = 0.0
        t.transform.translation.y = 0.0
        t.transform.translation.z = 0.0
        t.transform.rotation.x = 0.0
        t.transform.rotation.y = 0.0
        t.transform.rotation.z = 0.0
        t.transform.rotation.w = 1.0

        self.tf_broadcaster.sendTransform(t)

    def update_map(self):
        """
        Update the map with new data (simulated VSLAM mapping)
        """
        self.get_logger().info("Updating map with new data...")
        
        # For this example, we'll just add random points to simulate mapping
        # In a real system, this would come from VSLAM processing of camera data
        for _ in range(50):  # Add 50 new points each update
            # Generate points around the current "robot position" (just using random for simulation)
            x = np.random.uniform(self.map_origin_x, self.map_origin_x + self.map_width)
            y = np.random.uniform(self.map_origin_y, self.map_origin_y + self.map_height)
            z = np.random.uniform(0, 1.5)  # Height range
            r = np.random.randint(150, 255)
            g = np.random.randint(150, 255)
            b = np.random.randint(150, 255)
            
            self.add_point_to_map(x, y, z, r, g, b)
        
        # Publish the updated map data
        if self.publish_pointcloud and len(self.point_cloud_data) > 0:
            pointcloud_msg = self.create_pointcloud2_message()
            if pointcloud_msg:
                self.pointcloud_pub.publish(pointcloud_msg)
                self.get_logger().info(f"Published point cloud with {len(self.point_cloud_data)} points")
        
        if self.publish_occupancy_grid:
            occupancy_msg = self.create_occupancy_grid_message()
            if occupancy_msg:
                self.occupancy_grid_pub.publish(occupancy_msg)
                known_cells = np.sum(self.occupancy_grid != -1)
                total_cells = self.occupancy_grid.size
                coverage = (known_cells / total_cells) * 100 if total_cells > 0 else 0
                self.get_logger().info(f"Published occupancy grid. Map coverage: {coverage:.2f}%")
        
        # Publish transform
        self.publish_map_transform()

    def save_map_to_file(self, filename: str):
        """
        Save the current map to a file (simulated)
        """
        self.get_logger().info(f"Saving map to {filename}")
        # In a real implementation, this would save the map in various formats
        # such as PGM for occupancy grids or PCD for point clouds
        self.get_logger().info(f"Map saved with {len(self.point_cloud_data)} points")

    def load_map_from_file(self, filename: str):
        """
        Load a map from a file (simulated)
        """
        self.get_logger().info(f"Loading map from {filename}")
        # In a real implementation, this would load a saved map
        self.get_logger().info("Map loaded successfully")


def create_demo_map():
    """
    Create a demonstration map with predefined features for humanoid navigation
    """
    print("Creating demonstration VSLAM map for humanoid navigation...")
    
    # Define key navigation areas for humanoid robots
    map_features = {
        "doorways": [
            {"position": (0.0, 5.0), "width": 0.8, "height": 2.0},
            {"position": (8.0, 0.0), "width": 0.8, "height": 2.0}
        ],
        "obstacles": [
            {"position": (3.0, 3.0), "size": (2.0, 1.0)},  # Table
            {"position": (7.0, 7.0), "size": (1.5, 1.5)},  # Chair cluster
        ],
        "navigation_points": [
            {"position": (1.0, 1.0), "type": "start"},
            {"position": (9.0, 9.0), "type": "goal"},
            {"position": (5.0, 5.0), "type": "checkpoint"}
        ]
    }
    
    print("Map features defined:")
    print(f"  - {len(map_features['doorways'])} doorways")
    print(f"  - {len(map_features['obstacles'])} obstacles")
    print(f"  - {len(map_features['navigation_points'])} navigation points")
    
    return map_features


def main(args=None):
    """
    Main function to run the VSLAM map generator
    """
    print("Isaac ROS VSLAM Map Generation Example")
    print("=" * 45)
    
    # Create demo map features
    demo_features = create_demo_map()
    
    print("\nStarting VSLAM map generation node...")
    print("This node simulates the map creation process for Isaac ROS VSLAM")
    print("It generates point clouds and occupancy grids from VSLAM data")
    
    rclpy.init(args=args)
    
    try:
        map_generator = VSLAMMapGenerator()
        
        # Generate initial simulated map data
        map_generator.generate_simulated_map_data()
        
        # Publish the initial map
        if map_generator.publish_pointcloud:
            pointcloud_msg = map_generator.create_pointcloud2_message()
            if pointcloud_msg:
                map_generator.pointcloud_pub.publish(pointcloud_msg)
        
        if map_generator.publish_occupancy_grid:
            occupancy_msg = map_generator.create_occupancy_grid_message()
            if occupancy_msg:
                map_generator.occupancy_grid_pub.publish(occupancy_msg)
        
        print("\nMap generator is running. It will continuously update the map as if receiving VSLAM data.")
        print("Publishing to:")
        if map_generator.publish_pointcloud:
            print("  - /vslam/pointcloud_map (PointCloud2)")
        if map_generator.publish_occupancy_grid:
            print("  - /vslam/occupancy_map (OccupancyGrid)")
        
        rclpy.spin(map_generator)
        
    except KeyboardInterrupt:
        print("\nShutting down VSLAM map generator...")
    finally:
        if 'map_generator' in locals():
            map_generator.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()