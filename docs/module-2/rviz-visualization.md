---
sidebar_position: 5
---

# RViz Visualization

## Overview

RViz is the 3D visualization tool for ROS 2 that allows you to visualize robot models, sensor data, and other information in a 3D environment. In this chapter, we'll explore how to visualize sensor data and robot behavior using RViz, which is essential for debugging and understanding robotics applications.

## Learning Outcomes

After completing this chapter, you will be able to:

- Configure RViz for sensor data visualization
- Display various types of sensor data in RViz
- Create custom visualization markers
- Integrate RViz with your ROS 2 nodes

## Chapter Objectives

- Set up RViz configuration files for robotics visualization
- Publish visualization markers to display custom information
- Visualize LIDAR, camera, and other sensor data effectively
- Create interactive visualization tools for debugging

## Introduction to RViz

### What is RViz?

RViz is the 3D visualization tool for ROS 2 that provides a graphical interface to view:

- Robot models in 3D
- Sensor data (LIDAR, cameras, etc.)
- Coordinate frames
- Paths, trajectories, and other geometric information
- Any custom data published as visualization messages

### Installing and Running RViz

RViz comes with the standard ROS 2 installation. To run RViz:

```bash
ros2 run rviz2 rviz2
```

## Basic RViz Configuration

### Creating an RViz Configuration File

RViz configurations can be saved as `.rviz` files that store the visualization setup:

```yaml
# Example RViz configuration file
Panels:
  - Class: rviz_common/Displays
    Help Height: 78
    Name: Displays
    Property Tree Widget:
      Expanded:
        - /Global Options1
        - /Status1
        - /LaserScan1
        - /RobotModel1
        - /TF1
      Splitter Ratio: 0.5
    Tree Height: 787
  - Class: rviz_common/Selection
    Name: Selection
  - Class: rviz_common/Tool Properties
    Expanded:
      - /2D Goal Tool1
      - /Publish Point1
    Name: Tool Properties
    Splitter Ratio: 0.5886790156364441
Visualization Manager:
  Class: ""
  Displays:
    - Alpha: 0.5
      Cell Size: 1
      Class: rviz_default_plugins/Grid
      Color: 160; 160; 164
      Enabled: true
      Line Style:
        Line Width: 0.029999999329447746
        Value: Lines
      Name: Grid
      Normal Cell Count: 0
      Offset:
        X: 0
        Y: 0
        Z: 0
      Plane: XY
      Plane Cell Count: 10
      Reference Frame: <Fixed Frame>
      Value: true
    - Alpha: 1
      Autocompute Intensity Bounds: true
      Autocompute Value Bounds:
        Max Value: 10
        Min Value: -10
        Value: true
      Axis: Z
      Channel Name: intensity
      Class: rviz_default_plugins/LaserScan
      Color: 255; 255; 255
      Color Transformer: Intensity
      Decay Time: 0
      Enabled: true
      Invert Rainbow: false
      Max Color: 255; 255; 255
      Max Intensity: 0
      Min Color: 0; 0; 0
      Min Intensity: 0
      Name: LaserScan
      Position Transformer: XYZ
      Queue Size: 10
      Selectable: true
      Size (Pixels): 3
      Size (m): 0.009999999776482582
      Style: Flat Squares
      Topic:
        Depth: 5
        Durability Policy: Volatile
        History Policy: Keep Last
        Reliability Policy: Reliable
        Value: /scan
      Use Fixed Frame: true
      Use rainbow: true
      Value: true
  Enabled: true
  Global Options:
    Background Color: 48; 48; 48
    Fixed Frame: base_link
    Frame Rate: 30
  Name: root
  Tools:
    - Class: rviz_default_plugins/Interact
      Hide Inactive Objects: true
    - Class: rviz_default_plugins/MoveCamera
    - Class: rviz_default_plugins/Select
    - Class: rviz_default_plugins/FocusCamera
    - Class: rviz_default_plugins/Measure
    - Class: rviz_default_plugins/SetInitialPose
    - Class: rviz_default_plugins/SetGoal
    - Class: rviz_default_plugins/PublishPoint
  Transformation:
    Current:
      Class: rviz_default_plugins/TF
  Value: true
  Views:
    Current:
      Class: rviz_default_plugins/Orbit
      Distance: 10
      Enable Stereo Rendering:
        Stereo Eye Separation: 0.05999999865889549
        Stereo Focal Distance: 1
        Swap Stereo Eyes: false
        Value: false
      Focal Point:
        X: 0
        Y: 0
        Z: 0
      Focal Shape Fixed Size: true
      Focal Shape Size: 0.05000000074505806
      Invert Z Axis: false
      Name: Current View
      Near Clip Distance: 0.009999999776482582
      Pitch: 0.5
      Target Frame: base_link
      Value: Orbit (rviz)
      Yaw: 0.5
Window Geometry:
  Displays:
    collapsed: false
  Height: 1025
  Hide Left Dock: false
  Hide Right Dock: false
  QMainWindow State: 000000ff00000000fd0000000100000000000002a2000003a7fc0200000005fb000000100044006900730070006c006100790073010000003d000003a7000000c900fffffffb0000000800480065006c00700000000342000000bb0000006e00fffffffb0000000a0056006900650077007300000003b0000000b0000000a400fffffffb0000000c0054006f006f006c0073010000034c000001900000006e00fffffffb0000001e0054006f006f006c002000500072006f007000650072007400690065007302000001ed000001df00000185000000a3fb0000001200530065006c0065006300740069006f006e010000025a000000b200000000000000000000000200000490000000a9fc0100000001fb0000000a00560069006500770073030000004e00000080000002e10000019700000003000004a00000003efc0100000002fb0000000800540069006d00650000000000000004a0000002eb00fffffffb0000000800540069006d006501000000000000045000000000000000000000050f000003a700000004000000040000000800000008fc0000000100000002000000010000000a0054006f006f006c00730100000000ffffffff0000000000000000
  Width: 1853
  X: 67
  Y: 27
```

## Publishing Data for RViz

### Visualizing LIDAR Data

RViz can directly visualize LIDAR data published as `sensor_msgs/LaserScan` messages:

```python
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
import math

class LidarVisualizer(Node):
    def __init__(self):
        super().__init__('lidar_visualizer')

        # Publisher for LIDAR data
        self.publisher = self.create_publisher(
            LaserScan,
            'scan',
            10
        )

        # Timer to publish data periodically
        self.timer = self.create_timer(0.1, self.publish_scan)

        self.get_logger().info('LIDAR Visualizer initialized')

    def publish_scan(self):
        """
        Publish a sample LIDAR scan
        """
        scan_msg = LaserScan()

        # Set header
        scan_msg.header.stamp = self.get_clock().now().to_msg()
        scan_msg.header.frame_id = 'laser_frame'

        # Set scan parameters
        scan_msg.angle_min = -math.pi / 2  # -90 degrees
        scan_msg.angle_max = math.pi / 2   # 90 degrees
        scan_msg.angle_increment = math.pi / 180  # 1 degree increments
        scan_msg.time_increment = 0.0
        scan_msg.scan_time = 0.1
        scan_msg.range_min = 0.1
        scan_msg.range_max = 10.0

        # Create sample ranges (simulated environment with obstacles)
        num_readings = int((scan_msg.angle_max - scan_msg.angle_min) / scan_msg.angle_increment) + 1
        scan_msg.ranges = []

        for i in range(num_readings):
            angle = scan_msg.angle_min + i * scan_msg.angle_increment

            # Simulate a circular obstacle at (2, 0) with radius 0.5
            x = 2.0
            y = 0.0
            distance_to_center = math.sqrt(x**2 + y**2)
            angle_to_center = math.atan2(y, x)

            # Calculate distance to obstacle
            angle_diff = abs(angle - angle_to_center)
            if angle_diff < 0.2:  # Within 0.2 radians of center direction
                distance = distance_to_center - 0.5  # Radius of obstacle
            else:
                distance = 8.0  # Far distance

            scan_msg.ranges.append(distance)

        # Publish the scan
        self.publisher.publish(scan_msg)

def main(args=None):
    rclpy.init(args=args)
    lidar_visualizer = LidarVisualizer()

    try:
        rclpy.spin(lidar_visualizer)
    except KeyboardInterrupt:
        pass
    finally:
        lidar_visualizer.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Visualization Markers

### Using Visualization Markers for Custom Objects

RViz can display custom objects using `visualization_msgs/Marker` messages:

```python
import rclpy
from rclpy.node import Node
from visualization_msgs.msg import Marker
from geometry_msgs.msg import Point
from std_msgs.msg import Header

class MarkerVisualizer(Node):
    def __init__(self):
        super().__init__('marker_visualizer')

        # Publisher for visualization markers
        self.marker_publisher = self.create_publisher(
            Marker,
            'visualization_marker',
            10
        )

        # Timer to publish markers
        self.timer = self.create_timer(1.0, self.publish_markers)

        self.get_logger().info('Marker Visualizer initialized')

    def publish_markers(self):
        """
        Publish various visualization markers
        """
        # Create a cube marker
        cube_marker = Marker()
        cube_marker.header = Header()
        cube_marker.header.frame_id = 'base_link'
        cube_marker.header.stamp = self.get_clock().now().to_msg()
        cube_marker.ns = 'objects'
        cube_marker.id = 0
        cube_marker.type = Marker.CUBE
        cube_marker.action = Marker.ADD

        # Set position
        cube_marker.pose.position.x = 2.0
        cube_marker.pose.position.y = 0.0
        cube_marker.pose.position.z = 0.5
        cube_marker.pose.orientation.x = 0.0
        cube_marker.pose.orientation.y = 0.0
        cube_marker.pose.orientation.z = 0.0
        cube_marker.pose.orientation.w = 1.0

        # Set scale (width, height, depth)
        cube_marker.scale.x = 1.0
        cube_marker.scale.y = 1.0
        cube_marker.scale.z = 1.0

        # Set color (red, green, blue, alpha)
        cube_marker.color.r = 1.0
        cube_marker.color.g = 0.0
        cube_marker.color.b = 0.0
        cube_marker.color.a = 1.0

        # Set lifetime (0 means forever)
        cube_marker.lifetime.sec = 0
        cube_marker.lifetime.nanosec = 0

        # Publish the cube marker
        self.marker_publisher.publish(cube_marker)

        # Create a line marker
        line_marker = Marker()
        line_marker.header = Header()
        line_marker.header.frame_id = 'base_link'
        line_marker.header.stamp = self.get_clock().now().to_msg()
        line_marker.ns = 'paths'
        line_marker.id = 1
        line_marker.type = Marker.LINE_STRIP
        line_marker.action = Marker.ADD

        # Create points for the line
        p1 = Point()
        p1.x = 0.0
        p1.y = 0.0
        p1.z = 0.0

        p2 = Point()
        p2.x = 3.0
        p2.y = 2.0
        p2.z = 0.0

        p3 = Point()
        p3.x = 5.0
        p3.y = 0.0
        p3.z = 0.0

        line_marker.points = [p1, p2, p3]

        # Set line properties
        line_marker.scale.x = 0.1  # Line width
        line_marker.color.r = 0.0
        line_marker.color.g = 1.0
        line_marker.color.b = 0.0
        line_marker.color.a = 1.0

        # Publish the line marker
        self.marker_publisher.publish(line_marker)

def main(args=None):
    rclpy.init(args=args)
    marker_visualizer = MarkerVisualizer()

    try:
        rclpy.spin(marker_visualizer)
    except KeyboardInterrupt:
        pass
    finally:
        marker_visualizer.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Point Cloud Visualization

### Publishing Point Clouds for RViz

```python
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import PointCloud2, PointField
from std_msgs.msg import Header
import numpy as np

class PointCloudVisualizer(Node):
    def __init__(self):
        super().__init__('point_cloud_visualizer')

        # Publisher for point cloud
        self.pc_publisher = self.create_publisher(
            PointCloud2,
            'pointcloud',
            10
        )

        # Timer to publish point cloud
        self.timer = self.create_timer(0.5, self.publish_pointcloud)

        self.get_logger().info('Point Cloud Visualizer initialized')

    def publish_pointcloud(self):
        """
        Publish a sample point cloud
        """
        # Create sample points (simulating a plane with some obstacles)
        num_points = 500
        x = np.random.uniform(-5, 5, num_points)
        y = np.random.uniform(-3, 3, num_points)

        # Create a ground plane with some obstacles
        z = np.zeros(num_points)
        for i in range(num_points):
            # Add some random obstacles
            if abs(x[i]) < 1.0 and abs(y[i]) < 1.0:
                z[i] = np.random.uniform(0.5, 2.0)  # Obstacle
            else:
                z[i] = 0.0  # Ground level

        # Combine into points array
        points = np.column_stack((x, y, z)).astype(np.float32)

        # Create PointCloud2 message
        pc_msg = PointCloud2()
        pc_msg.header = Header()
        pc_msg.header.stamp = self.get_clock().now().to_msg()
        pc_msg.header.frame_id = 'map'

        # Define fields (x, y, z coordinates)
        fields = [
            PointField(name='x', offset=0, datatype=PointField.FLOAT32, count=1),
            PointField(name='y', offset=4, datatype=PointField.FLOAT32, count=1),
            PointField(name='z', offset=8, datatype=PointField.FLOAT32, count=1)
        ]
        pc_msg.fields = fields
        pc_msg.point_step = 12  # 3 floats * 4 bytes each
        pc_msg.row_step = pc_msg.point_step * num_points
        pc_msg.height = 1
        pc_msg.width = num_points
        pc_msg.is_dense = True

        # Pack points into binary data
        pc_msg.data = points.tobytes()

        # Publish point cloud
        self.pc_publisher.publish(pc_msg)

def main(args=None):
    rclpy.init(args=args)
    pc_visualizer = PointCloudVisualizer()

    try:
        rclpy.spin(pc_visualizer)
    except KeyboardInterrupt:
        pass
    finally:
        pc_visualizer.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Interactive Markers

### Creating Interactive Markers

Interactive markers allow users to interact with objects in RViz:

```python
import rclpy
from rclpy.node import Node
from visualization_msgs.msg import InteractiveMarker, InteractiveMarkerControl
from visualization_msgs.msg import Marker
from geometry_msgs.msg import Point, Pose, Quaternion
from std_msgs.msg import Header

class InteractiveMarkerDemo(Node):
    def __init__(self):
        super().__init__('interactive_marker_demo')

        # Publisher for interactive markers
        self.imarker_server = self.create_publisher(
            InteractiveMarker,
            '/basic_controls/update',
            10
        )

        # Timer to publish interactive marker
        self.timer = self.create_timer(1.0, self.publish_interactive_marker)

        self.get_logger().info('Interactive Marker Demo initialized')

    def publish_interactive_marker(self):
        """
        Publish an interactive marker
        """
        # Create interactive marker
        int_marker = InteractiveMarker()
        int_marker.header = Header()
        int_marker.header.frame_id = 'base_link'
        int_marker.header.stamp = self.get_clock().now().to_msg()
        int_marker.name = 'simple_6dof'
        int_marker.description = 'Simple 6-DOF Control'
        int_marker.pose.position.x = 1.0
        int_marker.pose.position.y = 0.0
        int_marker.pose.position.z = 0.0

        # Create a control for moving in the plane
        control = InteractiveMarkerControl()
        control.orientation = Quaternion(x=1.0, y=0.0, z=0.0, w=1.0)
        control.name = 'move_xy'
        control.interaction_mode = InteractiveMarkerControl.MOVE_PLANE

        # Add a marker to the control
        marker = Marker()
        marker.type = Marker.CYLINDER
        marker.scale.x = 0.3
        marker.scale.y = 0.3
        marker.scale.z = 0.05
        marker.color.r = 0.5
        marker.color.g = 0.5
        marker.color.b = 0.5
        marker.color.a = 1.0

        control.markers.append(marker)
        control.always_visible = True
        int_marker.controls.append(control)

        # Add another control for rotation
        control = InteractiveMarkerControl()
        control.orientation = Quaternion(x=1.0, y=0.0, z=0.0, w=1.0)
        control.name = 'rotate_x'
        control.interaction_mode = InteractiveMarkerControl.ROTATE_AXIS
        int_marker.controls.append(control)

        # Publish the interactive marker
        self.imarker_server.publish(int_marker)

def main(args=None):
    rclpy.init(args=args)
    imarker_demo = InteractiveMarkerDemo()

    try:
        rclpy.spin(imarker_demo)
    except KeyboardInterrupt:
        pass
    finally:
        imarker_demo.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Best Practices for RViz Visualization

### Optimizing Visualization Performance

When working with RViz visualization, consider these best practices:

1. **Limit Data Rate**: Don't publish visualization data at too high a frequency
2. **Reduce Data Size**: Use appropriate resolution for point clouds and other data
3. **Use Appropriate Frame Rates**: Match visualization update rates to actual data rates
4. **Optimize Marker Usage**: Combine multiple markers when possible

### Example: Efficient Marker Management

```python
import rclpy
from rclpy.node import Node
from visualization_msgs.msg import Marker, MarkerArray
from geometry_msgs.msg import Point
from std_msgs.msg import Header

class EfficientMarkerManager(Node):
    def __init__(self):
        super().__init__('efficient_marker_manager')

        # Publisher for marker arrays
        self.marker_array_publisher = self.create_publisher(
            MarkerArray,
            'visualization_marker_array',
            10
        )

        # Timer to publish marker arrays
        self.timer = self.create_timer(0.5, self.publish_marker_array)

        self.get_logger().info('Efficient Marker Manager initialized')

    def publish_marker_array(self):
        """
        Publish an array of markers efficiently
        """
        marker_array = MarkerArray()

        # Create multiple markers in a single array
        for i in range(10):
            marker = Marker()
            marker.header = Header()
            marker.header.frame_id = 'base_link'
            marker.header.stamp = self.get_clock().now().to_msg()
            marker.ns = 'obstacles'
            marker.id = i
            marker.type = Marker.CUBE
            marker.action = Marker.ADD

            # Position markers in a line
            marker.pose.position.x = i * 0.5
            marker.pose.position.y = 0.0
            marker.pose.position.z = 0.5
            marker.pose.orientation.w = 1.0

            # Set size and color
            marker.scale.x = 0.3
            marker.scale.y = 0.3
            marker.scale.z = 0.3
            marker.color.r = 1.0
            marker.color.a = 1.0

            marker_array.markers.append(marker)

        # Add a special marker to clear old ones if needed
        clear_marker = Marker()
        clear_marker.header.frame_id = 'base_link'
        clear_marker.ns = 'obstacles'
        clear_marker.id = 999  # High ID to distinguish
        clear_marker.action = Marker.DELETEALL

        # Publish the marker array
        self.marker_array_publisher.publish(marker_array)

def main(args=None):
    rclpy.init(args=args)
    marker_manager = EfficientMarkerManager()

    try:
        rclpy.spin(marker_manager)
    except KeyboardInterrupt:
        pass
    finally:
        marker_manager.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Configuring RViz for Different Use Cases

### Robot Visualization

For visualizing a complete robot with sensor data:

1. Add a **RobotModel** display to show the robot's URDF model
2. Add **TF** display to visualize coordinate frames
3. Add sensor-specific displays (LaserScan, Image, PointCloud2, etc.)
4. Add custom markers for paths, goals, and other information

### Setting Up the Display

In RViz, you would typically configure:

- **Fixed Frame**: Usually `map`, `odom`, or `base_link`
- **RobotModel**: Set the robot description parameter
- **LaserScan**: Point to the `/scan` topic
- **Camera**: For image visualization
- **PointCloud2**: For 3D point cloud data
- **Marker/MarkerArray**: For custom visualization

## Summary

In this chapter, we've learned how to:

1. Configure RViz for sensor data visualization
2. Publish various types of sensor data for RViz
3. Create custom visualization markers for special objects
4. Use interactive markers for user interaction
5. Optimize visualization performance

RViz is an essential tool for robotics development, allowing you to visualize what your robot perceives and how it behaves in its environment. Proper visualization helps with debugging, understanding system behavior, and demonstrating robotics applications.

The combination of sensor data visualization, custom markers, and interactive tools makes RViz a powerful environment for developing and debugging robotics applications.