---
sidebar_position: 4
---

# Perception Pipelines in Python

## Overview

Perception pipelines are critical components in robotics that process raw sensor data to extract meaningful information about the environment. In this chapter, we'll explore how to create perception pipelines in Python that transform sensor inputs into actionable knowledge for robotic systems.

## Learning Outcomes

After completing this chapter, you will be able to:

- Design perception pipelines that process sensor data
- Implement obstacle detection and feature extraction algorithms
- Create multi-stage processing systems
- Evaluate perception pipeline performance
- Integrate data from multiple sensors in perception systems
- Optimize perception pipeline performance for real-time applications

## Chapter Objectives

- Build Python-based perception systems using ROS 2
- Implement common computer vision and sensor processing techniques
- Create modular perception components that can be reused
- Test and validate perception pipeline outputs

## Perception Pipeline Concepts

Perception pipelines in robotics typically follow a structured approach:

1. **Data Ingestion**: Receiving sensor data from various sources (LIDAR, cameras, IMU, etc.)
2. **Preprocessing**: Cleaning and conditioning the raw sensor data
3. **Feature Extraction**: Identifying relevant patterns and features
4. **Interpretation**: Understanding the meaning of extracted features
5. **Decision Making**: Using perception results to inform robot behavior
6. **Output Generation**: Creating structured information for other systems

## Introduction to Perception Pipelines

### What is a Perception Pipeline?

A perception pipeline is a series of data processing stages that transform raw sensor data into higher-level information about the environment. The typical structure includes:

1. **Data Acquisition**: Receiving raw sensor data
2. **Preprocessing**: Cleaning and conditioning the data
3. **Feature Extraction**: Identifying relevant features
4. **Interpretation**: Understanding the meaning of features
5. **Output Generation**: Creating structured information for other systems

### Perception Pipeline in ROS 2

In ROS 2, perception pipelines are typically implemented as nodes that subscribe to sensor topics, process the data, and publish higher-level information.

## Obstacle Detection Pipeline

### Basic Obstacle Detection from LIDAR

```python
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from std_msgs.msg import Float32MultiArray

class ObstacleDetector(Node):
    def __init__(self):
        super().__init__('obstacle_detector')

        # Subscribe to LIDAR data
        self.subscription = self.create_subscription(
            LaserScan,
            'scan',
            self.lidar_callback,
            10
        )

        # Publish obstacle information
        self.obstacle_publisher = self.create_publisher(
            Float32MultiArray,
            'obstacles',
            10
        )

        # Parameters for obstacle detection
        self.min_obstacle_distance = 1.0  # meters
        self.min_points_for_obstacle = 3  # consecutive points

        self.get_logger().info('Obstacle Detector initialized')

    def lidar_callback(self, msg):
        # Detect obstacles in LIDAR data
        obstacles = self.detect_obstacles(msg)

        # Publish obstacle information
        obstacle_msg = Float32MultiArray()
        obstacle_msg.data = obstacles
        self.obstacle_publisher.publish(obstacle_msg)

    def detect_obstacles(self, scan_msg):
        """
        Detect obstacles from LIDAR scan data
        Returns a list of [distance, angle] pairs for detected obstacles
        """
        obstacles = []

        for i, range_val in enumerate(scan_msg.ranges):
            if 0 < range_val < self.min_obstacle_distance:
                angle = scan_msg.angle_min + i * scan_msg.angle_increment
                obstacles.append([range_val, angle])

        return obstacles

def main(args=None):
    rclpy.init(args=args)
    obstacle_detector = ObstacleDetector()

    try:
        rclpy.spin(obstacle_detector)
    except KeyboardInterrupt:
        pass
    finally:
        obstacle_detector.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Feature Extraction Pipeline

### Edge Detection from Camera Data

```python
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2
import numpy as np

class FeatureExtractor(Node):
    def __init__(self):
        super().__init__('feature_extractor')

        # Initialize CV Bridge
        self.bridge = CvBridge()

        # Subscribe to camera data
        self.subscription = self.create_subscription(
            Image,
            'camera/image_raw',
            self.image_callback,
            10
        )

        # Publish processed image
        self.feature_publisher = self.create_publisher(
            Image,
            'camera/features',
            10
        )

        self.get_logger().info('Feature Extractor initialized')

    def image_callback(self, msg):
        try:
            # Convert ROS Image to OpenCV
            cv_image = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')

            # Extract features (edges in this example)
            processed_image = self.extract_features(cv_image)

            # Convert back to ROS Image and publish
            result_msg = self.bridge.cv2_to_imgmsg(processed_image, encoding='bgr8')
            self.feature_publisher.publish(result_msg)

        except Exception as e:
            self.get_logger().error(f'Error processing image: {str(e)}')

    def extract_features(self, image):
        """
        Extract features from the image (edges in this example)
        """
        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        # Apply Gaussian blur to reduce noise
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)

        # Apply Canny edge detection
        edges = cv2.Canny(blurred, 50, 150)

        # Convert back to 3-channel for display
        edge_image = cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR)

        return edge_image

def main(args=None):
    rclpy.init(args=args)
    feature_extractor = FeatureExtractor()

    try:
        rclpy.spin(feature_extractor)
    except KeyboardInterrupt:
        pass
    finally:
        feature_extractor.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Multi-Stage Perception Pipeline

### Combining LIDAR and Camera Data

```python
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan, Image
from cv_bridge import CvBridge
import cv2
import numpy as np

class MultiModalPerception(Node):
    def __init__(self):
        super().__init__('multi_modal_perception')

        # Initialize CV Bridge
        self.bridge = CvBridge()

        # Subscribe to multiple sensor types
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

        # Store synchronized data
        self.latest_lidar = None
        self.latest_camera = None

        # Timer for processing synchronized data
        self.timer = self.create_timer(0.1, self.process_fusion)

        self.get_logger().info('Multi-Modal Perception initialized')

    def lidar_callback(self, msg):
        self.latest_lidar = msg

    def camera_callback(self, msg):
        try:
            self.latest_camera = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
        except Exception as e:
            self.get_logger().error(f'Error converting camera image: {str(e)}')

    def process_fusion(self):
        """
        Process synchronized LIDAR and camera data
        """
        if self.latest_lidar is None or self.latest_camera is None:
            return  # Wait for both sensors to have data

        # Perform simple fusion: overlay LIDAR points on camera image
        # This is a simplified example - real fusion would be more sophisticated
        fused_image = self.fuse_lidar_camera(
            self.latest_lidar,
            self.latest_camera
        )

        # Publish fused result
        result_msg = self.bridge.cv2_to_imgmsg(fused_image, encoding='bgr8')
        # Note: We would need to create a publisher for this in a real implementation

        self.get_logger().info('Processed multi-modal perception')

    def fuse_lidar_camera(self, lidar_msg, camera_image):
        """
        Project LIDAR points onto camera image (simplified)
        """
        # This is a simplified projection - in reality, you'd need proper
        # calibration between LIDAR and camera
        height, width = camera_image.shape[:2]
        center_x, center_y = width // 2, height // 2

        # Scale factor for projection (simplified)
        scale = min(width, height) / (2 * 10.0)  # Assuming 10m max range

        # Create a copy of the image to draw on
        result_image = camera_image.copy()

        # Project LIDAR points onto image
        for i, range_val in enumerate(lidar_msg.ranges):
            if 0 < range_val < 10.0:  # Valid range
                angle = lidar_msg.angle_min + i * lidar_msg.angle_increment
                x = int(center_x + range_val * scale * np.cos(angle))
                y = int(center_y + range_val * scale * np.sin(angle))

                # Make sure the point is within image bounds
                if 0 <= x < width and 0 <= y < height:
                    # Draw the point in red
                    cv2.circle(result_image, (x, y), 2, (0, 0, 255), -1)

        return result_image

def main(args=None):
    rclpy.init(args=args)
    perception_node = MultiModalPerception()

    try:
        rclpy.spin(perception_node)
    except KeyboardInterrupt:
        pass
    finally:
        perception_node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Point Cloud Processing

### Creating Point Clouds from Multiple Sensors

```python
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan, PointCloud2, PointField
from std_msgs.msg import Header
import numpy as np

class PointCloudGenerator(Node):
    def __init__(self):
        super().__init__('point_cloud_generator')

        # Subscribe to LIDAR data
        self.subscription = self.create_subscription(
            LaserScan,
            'scan',
            self.lidar_callback,
            10
        )

        # Publisher for point cloud
        self.pc_publisher = self.create_publisher(
            PointCloud2,
            'point_cloud',
            10
        )

        self.get_logger().info('Point Cloud Generator initialized')

    def lidar_callback(self, scan_msg):
        """
        Convert LIDAR scan to point cloud
        """
        # Convert LIDAR scan to point cloud
        points = self.lidar_to_pointcloud(scan_msg)

        # Create PointCloud2 message
        pc_msg = self.create_pointcloud2_msg(points, scan_msg.header)

        # Publish point cloud
        self.pc_publisher.publish(pc_msg)

    def lidar_to_pointcloud(self, scan_msg):
        """
        Convert LaserScan to array of 3D points
        """
        points = []

        for i, range_val in enumerate(scan_msg.ranges):
            if 0 < range_val < scan_msg.range_max:
                angle = scan_msg.angle_min + i * scan_msg.angle_increment

                # Convert polar to Cartesian coordinates (z=0 for 2D LIDAR)
                x = range_val * np.cos(angle)
                y = range_val * np.sin(angle)
                z = 0.0  # LIDAR is typically 2D

                points.append([x, y, z])

        return np.array(points, dtype=np.float32)

    def create_pointcloud2_msg(self, points, header):
        """
        Create PointCloud2 message from array of points
        """
        # Create PointCloud2 message
        pc_msg = PointCloud2()
        pc_msg.header = header

        # Define fields (x, y, z coordinates)
        fields = [
            PointField(name='x', offset=0, datatype=PointField.FLOAT32, count=1),
            PointField(name='y', offset=4, datatype=PointField.FLOAT32, count=1),
            PointField(name='z', offset=8, datatype=PointField.FLOAT32, count=1)
        ]
        pc_msg.fields = fields
        pc_msg.point_step = 12  # 3 floats * 4 bytes each
        pc_msg.row_step = pc_msg.point_step * len(points)
        pc_msg.is_dense = True

        # Pack points into binary data
        if len(points) > 0:
            # Convert points to bytes
            points_array = np.array(points, dtype=np.float32)
            pc_msg.data = points_array.tobytes()
            pc_msg.height = 1
            pc_msg.width = len(points)
        else:
            pc_msg.height = 1
            pc_msg.width = 0

        return pc_msg

def main(args=None):
    rclpy.init(args=args)
    pc_generator = PointCloudGenerator()

    try:
        rclpy.spin(pc_generator)
    except KeyboardInterrupt:
        pass
    finally:
        pc_generator.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Performance Considerations

### Optimizing Perception Pipelines

When implementing perception pipelines, consider these performance factors:

1. **Computational Efficiency**: Use efficient algorithms and data structures
2. **Memory Management**: Avoid unnecessary data copies
3. **Real-time Constraints**: Ensure processing completes within timing requirements
4. **Resource Utilization**: Balance CPU, GPU, and memory usage

### Example: Optimized Processing with Threading

```python
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2
from threading import Thread, Lock
import queue

class OptimizedPerception(Node):
    def __init__(self):
        super().__init__('optimized_perception')

        self.bridge = CvBridge()

        # Queue for processing
        self.image_queue = queue.Queue(maxsize=2)  # Limit queue size
        self.processing_lock = Lock()

        # Subscribe to camera data
        self.subscription = self.create_subscription(
            Image,
            'camera/image_raw',
            self.image_callback,
            10
        )

        # Start processing thread
        self.processing_thread = Thread(target=self.process_images)
        self.processing_thread.daemon = True
        self.processing_thread.start()

        self.get_logger().info('Optimized Perception initialized')

    def image_callback(self, msg):
        """
        Non-blocking image callback - just queue the image
        """
        try:
            # Try to add to queue, but don't block if queue is full
            if self.image_queue.qsize() < 2:
                cv_image = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
                self.image_queue.put_nowait(cv_image)
        except queue.Full:
            # Skip this frame if queue is full
            self.get_logger().warn('Image queue full, skipping frame')

    def process_images(self):
        """
        Separate thread for image processing
        """
        while rclpy.ok():
            try:
                # Get image from queue (with timeout to allow thread to exit)
                cv_image = self.image_queue.get(timeout=0.1)

                # Process the image
                with self.processing_lock:
                    processed_image = self.process_image(cv_image)

                # Log processing info
                self.get_logger().info(f'Processed image: {cv_image.shape}')

            except queue.Empty:
                continue  # Check again if ROS is still running
            except Exception as e:
                self.get_logger().error(f'Error in processing thread: {str(e)}')

    def process_image(self, image):
        """
        Actual image processing function
        """
        # Example: Simple edge detection
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        edges = cv2.Canny(gray, 50, 150)
        return cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR)

def main(args=None):
    rclpy.init(args=args)
    opt_perception = OptimizedPerception()

    try:
        rclpy.spin(opt_perception)
    except KeyboardInterrupt:
        pass
    finally:
        opt_perception.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Integrating Perception with Sensor Data

### Combining Multiple Data Sources

In real robotics applications, perception systems often need to integrate data from multiple sensors. This approach, known as sensor fusion, can improve the accuracy and reliability of perception results.

The integration process typically involves:

1. **Temporal Alignment**: Synchronizing data from different sensors based on timestamps
2. **Spatial Alignment**: Transforming data to a common coordinate frame
3. **Data Association**: Matching features across different sensor modalities
4. **Fusion Algorithm**: Combining the information using appropriate techniques

### Example: LIDAR-Camera Integration

```python
# This example demonstrates how to integrate LIDAR and camera perception
# by projecting LIDAR points into the camera image plane

import numpy as np

def project_lidar_to_camera(lidar_points, camera_matrix, transformation):
    """
    Project 3D LIDAR points to 2D camera image coordinates
    """
    # Apply transformation from LIDAR frame to camera frame
    transformed_points = apply_transformation(lidar_points, transformation)

    # Project 3D points to 2D image coordinates
    projected_points = []
    for point in transformed_points:
        x, y, z = point
        # Apply camera intrinsic matrix
        u = (camera_matrix[0, 0] * x + camera_matrix[0, 2] * z) / z
        v = (camera_matrix[1, 1] * y + camera_matrix[1, 2] * z) / z
        projected_points.append((u, v))

    return projected_points
```

## Summary

In this chapter, we've learned how to:

1. Create perception pipelines that process sensor data
2. Implement obstacle detection and feature extraction algorithms
3. Build multi-stage processing systems
4. Fuse data from multiple sensors
5. Integrate perception results with sensor data from different modalities
6. Optimize perception pipeline performance

Perception pipelines are essential for robotics applications, transforming raw sensor data into meaningful information that enables robots to understand and interact with their environment. In the next chapter, we'll explore how to visualize sensor data and perception results using RViz.