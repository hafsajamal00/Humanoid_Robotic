---
sidebar_position: 3
---

# ROS 2 Sensor Nodes & Data Streams

## Overview

In this chapter, we'll explore how to work with ROS 2 sensor nodes and data streams. You'll learn how to create nodes that interact with various sensor data types, process sensor information, and handle real-time sensor streams effectively.

## Learning Outcomes

After completing this chapter, you will be able to:

- Create ROS 2 nodes that subscribe to sensor data streams
- Process different types of sensor messages
- Handle sensor data in real-time applications
- Implement sensor data filtering and preprocessing

## Chapter Objectives

- Implement multi-sensor nodes that handle various data streams
- Apply filtering techniques to improve sensor data quality
- Synchronize data from multiple sensors based on timestamps
- Handle invalid sensor readings and implement error checking

## Working with Sensor Data Streams

### Understanding Sensor Topics

In ROS 2, sensor data is typically published to specific topics following naming conventions:

- LIDAR: `/scan`, `/laser_scan`, `/front_laser/scan`
- IMU: `/imu/data`, `/imu_raw`, `/imu/mag`
- Camera: `/camera/image_raw`, `/camera/color/image_raw`, `/camera/depth/image_raw`

### Creating a Multi-Sensor Node

Let's create a node that subscribes to multiple sensor streams:

```python
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan, Imu, Image
from cv_bridge import CvBridge
import cv2

class MultiSensorNode(Node):
    def __init__(self):
        super().__init__('multi_sensor_node')

        # Create subscribers for different sensor types
        self.lidar_subscription = self.create_subscription(
            LaserScan,
            'scan',
            self.lidar_callback,
            10)

        self.imu_subscription = self.create_subscription(
            Imu,
            'imu/data',
            self.imu_callback,
            10)

        self.camera_subscription = self.create_subscription(
            Image,
            'camera/image_raw',
            self.camera_callback,
            10)

        # Initialize CV Bridge for image processing
        self.bridge = CvBridge()

        # Initialize sensor data storage
        self.latest_lidar_data = None
        self.latest_imu_data = None
        self.latest_camera_data = None

        self.get_logger().info('Multi-sensor node initialized')

    def lidar_callback(self, msg):
        # Store the latest LIDAR data
        self.latest_lidar_data = msg
        self.get_logger().info(f'LIDAR data received: {len(msg.ranges)} ranges')

        # Example: Process LIDAR data for obstacle detection
        if msg.ranges:
            min_distance = min([r for r in msg.ranges if r > 0 and r < float('inf')], default=float('inf'))
            if min_distance < 1.0:  # Less than 1 meter
                self.get_logger().warn(f'Obstacle detected at {min_distance:.2f}m')

    def imu_callback(self, msg):
        # Store the latest IMU data
        self.latest_imu_data = msg
        self.get_logger().info(f'IMU data received: orientation ({msg.orientation.x:.2f}, {msg.orientation.y:.2f})')

    def camera_callback(self, msg):
        # Store the latest camera data
        self.latest_camera_data = msg
        self.get_logger().info(f'Camera data received: {msg.width}x{msg.height} image')

def main(args=None):
    rclpy.init(args=args)
    multi_sensor_node = MultiSensorNode()

    try:
        rclpy.spin(multi_sensor_node)
    except KeyboardInterrupt:
        pass
    finally:
        multi_sensor_node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Sensor Data Processing

### Real-time Processing Considerations

When working with sensor data streams, consider:

- **Processing latency**: How quickly does the data need to be processed?
- **Data frequency**: How often is data published?
- **Computational resources**: How much processing power is available?

### Example: Sensor Data Filtering

```python
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
import numpy as np

class FilteredLidarNode(Node):
    def __init__(self):
        super().__init__('filtered_lidar_node')
        self.subscription = self.create_subscription(
            LaserScan,
            'scan',
            self.lidar_callback,
            10)

        # Publisher for filtered data
        self.publisher = self.create_publisher(LaserScan, 'scan_filtered', 10)

        # Store previous readings for filtering
        self.previous_ranges = None
        self.get_logger().info('Filtered LIDAR node initialized')

    def lidar_callback(self, msg):
        # Apply simple moving average filter to reduce noise
        if self.previous_ranges is not None and len(msg.ranges) == len(self.previous_ranges):
            filtered_ranges = []
            for i, current_range in enumerate(msg.ranges):
                prev_range = self.previous_ranges[i]

                # Skip invalid readings
                if current_range <= 0 or current_range >= float('inf'):
                    filtered_ranges.append(prev_range if prev_range > 0 and prev_range < float('inf') else current_range)
                elif prev_range <= 0 or prev_range >= float('inf'):
                    filtered_ranges.append(current_range)
                else:
                    # Simple moving average
                    filtered_range = (current_range + prev_range) / 2.0
                    filtered_ranges.append(filtered_range)
            msg.ranges = filtered_ranges

        # Store current ranges for next iteration
        self.previous_ranges = list(msg.ranges)

        # Publish filtered data
        self.publisher.publish(msg)
        self.get_logger().info('Filtered LIDAR data published')

def main(args=None):
    rclpy.init(args=args)
    filtered_lidar_node = FilteredLidarNode()

    try:
        rclpy.spin(filtered_lidar_node)
    except KeyboardInterrupt:
        pass
    finally:
        filtered_lidar_node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Synchronizing Multiple Sensors

### Time Synchronization

When working with multiple sensors, it's important to synchronize data based on timestamps:

```python
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan, Imu
from rclpy.time import Time
from rclpy.duration import Duration

class SynchronizedSensorNode(Node):
    def __init__(self):
        super().__init__('synchronized_sensor_node')

        # Create subscribers for different sensor types
        self.lidar_subscription = self.create_subscription(
            LaserScan,
            'scan',
            self.lidar_callback,
            10)

        self.imu_subscription = self.create_subscription(
            Imu,
            'imu/data',
            self.imu_callback,
            10)

        # Buffer for storing sensor data with timestamps
        self.lidar_buffer = {}
        self.imu_buffer = {}

        # Time window for synchronization (in seconds)
        self.sync_window = Duration(seconds=0.1)  # 100ms window

        self.get_logger().info('Synchronized sensor node initialized')

    def lidar_callback(self, msg):
        # Store LIDAR data with timestamp
        timestamp = Time.from_msg(msg.header.stamp).nanoseconds
        self.lidar_buffer[timestamp] = msg

        # Try to synchronize with IMU data
        self.try_synchronize(timestamp)

    def imu_callback(self, msg):
        # Store IMU data with timestamp
        timestamp = Time.from_msg(msg.header.stamp).nanoseconds
        self.imu_buffer[timestamp] = msg

        # Try to synchronize with LIDAR data
        self.try_synchronize(timestamp)

    def try_synchronize(self, new_timestamp):
        # Look for matching timestamps within the synchronization window
        for lidar_time, lidar_data in self.lidar_buffer.items():
            for imu_time, imu_data in self.imu_buffer.items():
                time_diff = abs(lidar_time - imu_time)

                if time_diff <= self.sync_window.nanoseconds:
                    # Found synchronized data - process together
                    self.process_synchronized_data(lidar_data, imu_data)

                    # Remove processed data from buffers
                    del self.lidar_buffer[lidar_time]
                    del self.imu_buffer[imu_time]
                    return  # Process one pair at a time

    def process_synchronized_data(self, lidar_data, imu_data):
        # Process synchronized LIDAR and IMU data
        self.get_logger().info(f'Synchronized data: LIDAR with {len(lidar_data.ranges)} ranges and IMU orientation')

def main(args=None):
    rclpy.init(args=args)
    sync_node = SynchronizedSensorNode()

    try:
        rclpy.spin(sync_node)
    except KeyboardInterrupt:
        pass
    finally:
        sync_node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Sensor Data Quality and Validation

### Handling Invalid Data

Sensor data often contains invalid readings that need to be handled properly:

```python
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan

class RobustSensorNode(Node):
    def __init__(self):
        super().__init__('robust_sensor_node')
        self.subscription = self.create_subscription(
            LaserScan,
            'scan',
            self.lidar_callback,
            10)

        self.get_logger().info('Robust sensor node initialized')

    def lidar_callback(self, msg):
        # Validate and process sensor data
        valid_ranges = []
        invalid_count = 0

        for range_val in msg.ranges:
            if range_val >= msg.range_min and range_val <= msg.range_max:
                valid_ranges.append(range_val)
            else:
                invalid_count += 1

        if valid_ranges:
            avg_range = sum(valid_ranges) / len(valid_ranges)
            self.get_logger().info(f'Valid ranges: {len(valid_ranges)}, Average: {avg_range:.2f}m')
        else:
            self.get_logger().warn('No valid range data available')

        if invalid_count > 0:
            self.get_logger().info(f'Invalid readings: {invalid_count}')

def main(args=None):
    rclpy.init(args=args)
    robust_node = RobustSensorNode()

    try:
        rclpy.spin(robust_node)
    except KeyboardInterrupt:
        pass
    finally:
        robust_node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Best Practices for Sensor Data Handling

### 1. Use Appropriate QoS Settings

Different sensors may require different Quality of Service (QoS) settings:

```python
from rclpy.qos import QoSProfile, QoSHistoryPolicy, QoSReliabilityPolicy

# For real-time sensor data (like LIDAR)
sensor_qos = QoSProfile(
    history=QoSHistoryPolicy.KEEP_LAST,
    depth=10,
    reliability=QoSReliabilityPolicy.BEST_EFFORT,
    durability=rclpy.qos.QoSDurabilityPolicy.VOLATILE
)

# For critical sensor data (like IMU for safety)
critical_qos = QoSProfile(
    history=QoSHistoryPolicy.KEEP_LAST,
    depth=10,
    reliability=QoSReliabilityPolicy.RELIABLE,
    durability=rclpy.qos.QoSDurabilityPolicy.VOLATILE
)
```

### 2. Implement Proper Error Handling

Always handle potential errors in sensor data processing:

```python
def lidar_callback(self, msg):
    try:
        # Process sensor data
        if msg.ranges:
            min_distance = min([r for r in msg.ranges if r > 0 and r < float('inf')], default=float('inf'))
            if min_distance < 1.0:
                self.get_logger().warn(f'Obstacle detected at {min_distance:.2f}m')
    except ValueError as e:
        self.get_logger().error(f'Error processing LIDAR data: {e}')
    except Exception as e:
        self.get_logger().error(f'Unexpected error: {e}')
```

## Summary

In this chapter, we've learned how to:

1. Work with different types of sensor data streams in ROS 2
2. Create nodes that subscribe to multiple sensor types
3. Process and filter sensor data in real-time
4. Synchronize data from multiple sensors
5. Handle invalid data and implement error checking
6. Apply best practices for sensor data handling

These skills are essential for building robust perception systems in robotics. In the next chapter, we'll explore how to create perception pipelines that process this sensor data to extract meaningful information about the robot's environment.