"""
Sensor Integration for VLA System

This module handles integration of various sensors in the VLA system,
providing environmental awareness for the vision component.
"""

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image, LaserScan, CameraInfo, Imu
from std_msgs.msg import String
from nav_msgs.msg import Odometry
from geometry_msgs.msg import Point
from typing import Dict, Any, List, Optional
import json


class SensorIntegration(Node):
    def __init__(self):
        super().__init__('sensor_integration')
        
        # Publishers
        self.environment_state_publisher = self.create_publisher(
            String,  # In a real system, this would be a custom message type
            'environment_state',
            10
        )
        
        self.fused_data_publisher = self.create_publisher(
            String,  # Fused sensor data
            'fused_sensor_data',
            10
        )
        
        # Subscribers for different sensor types
        self.image_subscription = self.create_subscription(
            Image,
            'camera/image_raw',
            self.image_callback,
            10
        )
        
        self.lidar_subscription = self.create_subscription(
            LaserScan,
            'scan',  # Common topic name for LIDAR data
            self.lidar_callback,
            10
        )
        
        self.odom_subscription = self.create_subscription(
            Odometry,
            'odom',
            self.odom_callback,
            10
        )
        
        self.imu_subscription = self.create_subscription(
            Imu,
            'imu',
            self.imu_callback,
            10
        )
        
        # Internal state for sensor fusion
        self.current_state = {
            'timestamp': 0,
            'position': {'x': 0.0, 'y': 0.0, 'z': 0.0},
            'orientation': {'x': 0.0, 'y': 0.0, 'z': 0.0, 'w': 1.0},
            'linear_velocity': {'x': 0.0, 'y': 0.0, 'z': 0.0},
            'angular_velocity': {'x': 0.0, 'y': 0.0, 'z': 0.0},
            'lidar_data': {'ranges': [], 'min_angle': 0.0, 'max_angle': 0.0, 'angle_increment': 0.0},
            'camera_data': {'timestamp': 0, 'encoding': '', 'height': 0, 'width': 0},
            'imu_data': {'linear_acceleration': [0.0, 0.0, 0.0], 'angular_velocity': [0.0, 0.0, 0.0]},
            'obstacles': [],  # Processed obstacle information
            'free_space': []   # Processed free space information
        }
        
        # Timer for publishing fused data
        self.fusion_timer = self.create_timer(0.1, self.publish_fused_data)  # 10Hz
        
        self.get_logger().info("Sensor Integration module initialized")

    def image_callback(self, msg: Image):
        """Handle camera image data."""
        self.current_state['camera_data'] = {
            'timestamp': msg.header.stamp.sec + msg.header.stamp.nanosec * 1e-9,
            'encoding': msg.encoding,
            'height': msg.height,
            'width': msg.width
        }
        
        self.current_state['timestamp'] = msg.header.stamp.sec + msg.header.stamp.nanosec * 1e-9
        self.get_logger().debug(f"Received image data: {msg.width}x{msg.height}")

    def lidar_callback(self, msg: LaserScan):
        """Handle LIDAR scan data."""
        self.current_state['lidar_data'] = {
            'ranges': list(msg.ranges),
            'min_angle': msg.angle_min,
            'max_angle': msg.angle_max,
            'angle_increment': msg.angle_increment,
            'timestamp': msg.header.stamp.sec + msg.header.stamp.nanosec * 1e-9
        }
        
        # Process LIDAR data to detect obstacles
        self.process_lidar_obstacles(msg)
        
        self.current_state['timestamp'] = msg.header.stamp.sec + msg.header.stamp.nanosec * 1e-9
        self.get_logger().debug(f"Received LIDAR data with {len(msg.ranges)} range measurements")

    def odom_callback(self, msg: Odometry):
        """Handle odometry data."""
        self.current_state['position'] = {
            'x': msg.pose.pose.position.x,
            'y': msg.pose.pose.position.y,
            'z': msg.pose.pose.position.z
        }
        
        self.current_state['orientation'] = {
            'x': msg.pose.pose.orientation.x,
            'y': msg.pose.pose.orientation.y,
            'z': msg.pose.pose.orientation.z,
            'w': msg.pose.pose.orientation.w
        }
        
        self.current_state['linear_velocity'] = {
            'x': msg.twist.twist.linear.x,
            'y': msg.twist.twist.linear.y,
            'z': msg.twist.twist.linear.z
        }
        
        self.current_state['angular_velocity'] = {
            'x': msg.twist.twist.angular.x,
            'y': msg.twist.twist.angular.y,
            'z': msg.twist.twist.angular.z
        }
        
        self.current_state['timestamp'] = msg.header.stamp.sec + msg.header.stamp.nanosec * 1e-9
        self.get_logger().debug(f"Updated position: ({msg.pose.pose.position.x:.2f}, {msg.pose.pose.position.y:.2f})")

    def imu_callback(self, msg: Imu):
        """Handle IMU data."""
        self.current_state['imu_data'] = {
            'linear_acceleration': [
                msg.linear_acceleration.x,
                msg.linear_acceleration.y,
                msg.linear_acceleration.z
            ],
            'angular_velocity': [
                msg.angular_velocity.x,
                msg.angular_velocity.y,
                msg.angular_velocity.z
            ],
            'timestamp': msg.header.stamp.sec + msg.header.stamp.nanosec * 1e-9
        }
        
        self.current_state['timestamp'] = msg.header.stamp.sec + msg.header.stamp.nanosec * 1e-9
        self.get_logger().debug("Updated IMU data")

    def process_lidar_obstacles(self, scan_msg: LaserScan):
        """Process LIDAR data to detect obstacles."""
        obstacles = []
        free_space = []
        
        # Simple obstacle detection: anything within a threshold distance is an obstacle
        obstacle_threshold = 0.8  # meters
        
        for i, range_val in enumerate(scan_msg.ranges):
            if not (float('inf') == range_val or float('nan') == range_val):
                angle = scan_msg.angle_min + i * scan_msg.angle_increment
                
                if range_val < obstacle_threshold:
                    # Calculate approximate position of obstacle in robot's frame
                    x = range_val * __import__('math').cos(angle)
                    y = range_val * __import__('math').sin(angle)
                    
                    obstacles.append({
                        'x': x,
                        'y': y,
                        'range': range_val,
                        'angle': angle
                    })
                else:
                    # Mark as free space if beyond threshold
                    x = range_val * __import__('math').cos(angle)
                    y = range_val * __import__('math').sin(angle)
                    
                    free_space.append({
                        'x': x,
                        'y': y,
                        'range': range_val,
                        'angle': angle
                    })
        
        self.current_state['obstacles'] = obstacles
        self.current_state['free_space'] = free_space

    def publish_environment_state(self):
        """Publish the current environment state."""
        state_msg = String()
        state_msg.data = json.dumps(self.current_state, indent=2)
        self.environment_state_publisher.publish(state_msg)

    def publish_fused_data(self):
        """Publish fused sensor data with obstacle information."""
        # Create fused data combining position, obstacles, and other relevant info
        fused_data = {
            'timestamp': self.current_state['timestamp'],
            'robot_position': self.current_state['position'],
            'robot_orientation': self.current_state['orientation'],
            'obstacles': self.current_state['obstacles'],
            'free_space': self.current_state['free_space'],
            'lidar_ranges_count': len(self.current_state['lidar_data']['ranges']),
            'has_camera': self.current_state['camera_data']['width'] > 0
        }
        
        fused_msg = String()
        fused_msg.data = json.dumps(fused_data, indent=2)
        self.fused_data_publisher.publish(fused_msg)

    def get_robot_position(self) -> Dict[str, float]:
        """Get the current robot position."""
        return self.current_state['position'].copy()

    def get_obstacle_positions(self) -> List[Dict[str, float]]:
        """Get positions of detected obstacles."""
        return self.current_state['obstacles'].copy()

    def get_free_space_positions(self) -> List[Dict[str, float]]:
        """Get positions of free space."""
        return self.current_state['free_space'].copy()

    def is_obstacle_at_position(self, x: float, y: float, tolerance: float = 0.5) -> bool:
        """Check if there's an obstacle at the given position."""
        for obstacle in self.current_state['obstacles']:
            distance = ((obstacle['x'] - x) ** 2 + (obstacle['y'] - y) ** 2) ** 0.5
            if distance < tolerance:
                return True
        return False


def main(args=None):
    rclpy.init(args=args)
    
    sensor_integration = SensorIntegration()
    
    try:
        rclpy.spin(sensor_integration)
    except KeyboardInterrupt:
        pass
    finally:
        sensor_integration.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()