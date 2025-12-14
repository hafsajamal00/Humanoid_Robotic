---
sidebar_position: 6
---

# RViz Visualization for Humanoid Motion Control

## Overview

In Module 2, we learned the basics of RViz visualization for sensor data. In this chapter, we'll focus on how to use RViz specifically for humanoid motion control visualization. This includes visualizing joint trajectories, robot models, balance information, and safety zones. RViz is essential for debugging and understanding humanoid robot behavior during motion control tasks.

## Learning Outcomes

After completing this chapter, you will be able to:

- Visualize humanoid robot models and joint trajectories in RViz
- Display balance and safety information using custom markers
- Create interactive tools for trajectory planning and debugging
- Monitor safety limits and emergency stops in real-time

## Chapter Objectives

- Set up RViz for humanoid robot visualization
- Visualize joint trajectories and robot motion
- Create balance and safety zone indicators
- Implement interactive trajectory planning tools

## Humanoid Robot Visualization

### Robot Model Display

RViz can visualize your humanoid robot using its URDF model. This is crucial for understanding the robot's current configuration and planned movements:

```yaml
# Example RViz configuration for humanoid robot
Panels:
  - Class: rviz_common/Displays
    Help Height: 78
    Name: Displays
    Property Tree Widget:
      Expanded:
        - /Global Options1
        - /Status1
        - /RobotModel1
        - /TF1
        - /MarkerArray1
      Splitter Ratio: 0.5
    Tree Height: 787
Visualization Manager:
  Class: ""
  Displays:
    - Class: rviz_default_plugins/RobotModel
      Collision Enabled: false
      Description File: ""
      Description Source: Topic
      Description Topic:
        Depth: 5
        Durability Policy: Volatile
        History Policy: Keep Last
        Reliability Policy: Reliable
        Value: /robot_description
      Enabled: true
      Links:
        All Links Enabled: true
        Expand Joint Details: false
        Expand Link Details: false
        Expand Tree: false
        Link Tree Style: Links in Alphabetic Order
      Name: RobotModel
      TF Prefix: ""
      Update Interval: 0
      Value: true
      Visual Enabled: true
```

### Joint State Visualization

Visualizing joint states helps understand the robot's current configuration:

```python
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
from visualization_msgs.msg import MarkerArray, Marker
from geometry_msgs.msg import Point
from std_msgs.msg import Header

class HumanoidJointVisualizer(Node):
    def __init__(self):
        super().__init__('humanoid_joint_visualizer')

        # Subscriber for joint states
        self.joint_subscriber = self.create_subscription(
            JointState,
            '/joint_states',
            self.joint_callback,
            10
        )

        # Publisher for joint visualization markers
        self.marker_publisher = self.create_publisher(
            MarkerArray,
            'joint_visualization_markers',
            10
        )

        self.get_logger().info('Humanoid Joint Visualizer initialized')

    def joint_callback(self, msg):
        """
        Visualize joint positions as markers
        """
        marker_array = MarkerArray()

        # Create markers for each joint position
        for i, joint_name in enumerate(msg.name):
            if i < len(msg.position):
                # Create a sphere marker for each joint
                marker = Marker()
                marker.header = Header()
                marker.header.frame_id = 'base_link'
                marker.header.stamp = self.get_clock().now().to_msg()
                marker.ns = 'joints'
                marker.id = i
                marker.type = Marker.SPHERE
                marker.action = Marker.ADD

                # Position based on joint index (simplified visualization)
                marker.pose.position.x = i * 0.1  # Spread joints horizontally
                marker.pose.position.y = msg.position[i] * 0.5  # Scale position for visibility
                marker.pose.position.z = 0.0
                marker.pose.orientation.w = 1.0

                # Set size and color based on joint value
                marker.scale.x = 0.05
                marker.scale.y = 0.05
                marker.scale.z = 0.05

                # Color based on position magnitude
                abs_pos = abs(msg.position[i])
                marker.color.r = min(1.0, abs_pos / 2.0)  # Red for large positions
                marker.color.g = 1.0 - marker.color.r
                marker.color.b = 0.5
                marker.color.a = 1.0

                marker_array.markers.append(marker)

        # Publish the marker array
        self.marker_publisher.publish(marker_array)

def main(args=None):
    rclpy.init(args=args)
    joint_visualizer = HumanoidJointVisualizer()

    try:
        rclpy.spin(joint_visualizer)
    except KeyboardInterrupt:
        pass
    finally:
        joint_visualizer.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Trajectory Visualization

### Visualizing Planned Trajectories

Visualizing planned trajectories helps debug and verify motion plans before execution:

```python
import rclpy
from rclpy.node import Node
from visualization_msgs.msg import Marker
from trajectory_msgs.msg import JointTrajectory
from geometry_msgs.msg import Point
from std_msgs.msg import Header

class TrajectoryVisualizer(Node):
    def __init__(self):
        super().__init__('trajectory_visualizer')

        # Subscriber for planned trajectories
        self.trajectory_subscriber = self.create_subscription(
            JointTrajectory,
            '/joint_trajectory_controller/joint_trajectory',
            self.trajectory_callback,
            10
        )

        # Publisher for trajectory visualization
        self.trajectory_marker_publisher = self.create_publisher(
            Marker,
            'trajectory_visualization',
            10
        )

        self.get_logger().info('Trajectory Visualizer initialized')

    def trajectory_callback(self, msg):
        """
        Visualize the planned trajectory as a line
        """
        if len(msg.points) < 2:
            return

        # Create a line marker for the trajectory
        trajectory_marker = Marker()
        trajectory_marker.header = Header()
        trajectory_marker.header.frame_id = 'base_link'
        trajectory_marker.header.stamp = self.get_clock().now().to_msg()
        trajectory_marker.ns = 'trajectory'
        trajectory_marker.id = 0
        trajectory_marker.type = Marker.LINE_STRIP
        trajectory_marker.action = Marker.ADD

        # Create points along the trajectory
        # This is a simplified representation - in practice, you'd map joint positions to 3D space
        for i, point in enumerate(msg.points):
            # For visualization, we'll create a path based on time and joint values
            p = Point()
            p.x = i * 0.1  # Position along path
            p.y = sum(point.positions) / len(point.positions) if point.positions else 0.0  # Average joint position
            p.z = 0.0
            trajectory_marker.points.append(p)

        # Set line properties
        trajectory_marker.scale.x = 0.02  # Line width
        trajectory_marker.color.r = 0.0
        trajectory_marker.color.g = 0.0
        trajectory_marker.color.b = 1.0  # Blue line
        trajectory_marker.color.a = 0.8  # Semi-transparent

        # Publish the trajectory marker
        self.trajectory_marker_publisher.publish(trajectory_marker)

def main(args=None):
    rclpy.init(args=args)
    traj_visualizer = TrajectoryVisualizer()

    try:
        rclpy.spin(traj_visualizer)
    except KeyboardInterrupt:
        pass
    finally:
        traj_visualizer.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Balance and Safety Visualization

### Center of Mass Visualization

Visualizing the Center of Mass (CoM) is crucial for balance control in humanoid robots:

```python
import rclpy
from rclpy.node import Node
from visualization_msgs.msg import Marker
from geometry_msgs.msg import Point
from std_msgs.msg import Header
import numpy as np

class BalanceVisualizer(Node):
    def __init__(self):
        super().__init__('balance_visualizer')

        # Publisher for CoM visualization
        self.com_marker_publisher = self.create_publisher(
            Marker,
            'com_visualization',
            10
        )

        # Publisher for support polygon
        self.support_polygon_publisher = self.create_publisher(
            Marker,
            'support_polygon_visualization',
            10
        )

        # Timer to publish balance visualization
        self.timer = self.create_timer(0.1, self.publish_balance_visualization)

        # Simulated CoM and support polygon data
        self.com_x = 0.0
        self.com_y = 0.0
        self.com_z = 0.8  # Height of CoM

        self.get_logger().info('Balance Visualizer initialized')

    def publish_balance_visualization(self):
        """
        Visualize Center of Mass and support polygon
        """
        # Publish CoM marker
        com_marker = Marker()
        com_marker.header = Header()
        com_marker.header.frame_id = 'base_link'
        com_marker.header.stamp = self.get_clock().now().to_msg()
        com_marker.ns = 'balance'
        com_marker.id = 0
        com_marker.type = Marker.SPHERE
        com_marker.action = Marker.ADD

        # Set CoM position
        com_marker.pose.position.x = self.com_x
        com_marker.pose.position.y = self.com_y
        com_marker.pose.position.z = self.com_z
        com_marker.pose.orientation.w = 1.0

        # Set CoM size and color
        com_marker.scale.x = 0.05
        com_marker.scale.y = 0.05
        com_marker.scale.z = 0.05
        com_marker.color.r = 1.0  # Red for CoM
        com_marker.color.g = 0.0
        com_marker.color.b = 0.0
        com_marker.color.a = 1.0

        # Publish CoM marker
        self.com_marker_publisher.publish(com_marker)

        # Publish support polygon (simplified as a rectangle)
        support_marker = Marker()
        support_marker.header = Header()
        support_marker.header.frame_id = 'base_link'
        support_marker.header.stamp = self.get_clock().now().to_msg()
        support_marker.ns = 'balance'
        support_marker.id = 1
        support_marker.type = Marker.LINE_STRIP
        support_marker.action = Marker.ADD

        # Define support polygon vertices (feet area)
        foot_length = 0.2
        foot_width = 0.1
        vertices = [
            Point(x=foot_length/2, y=foot_width/2, z=0.0),
            Point(x=foot_length/2, y=-foot_width/2, z=0.0),
            Point(x=-foot_length/2, y=-foot_width/2, z=0.0),
            Point(x=-foot_length/2, y=foot_width/2, z=0.0),
            Point(x=foot_length/2, y=foot_width/2, z=0.0)  # Close the loop
        ]
        support_marker.points = vertices

        # Set support polygon properties
        support_marker.scale.x = 0.01  # Line width
        support_marker.color.r = 0.0
        support_marker.color.g = 1.0  # Green for support polygon
        support_marker.color.b = 0.0
        support_marker.color.a = 1.0

        # Publish support polygon
        self.support_polygon_publisher.publish(support_marker)

def main(args=None):
    rclpy.init(args=args)
    balance_visualizer = BalanceVisualizer()

    try:
        rclpy.spin(balance_visualizer)
    except KeyboardInterrupt:
        pass
    finally:
        balance_visualizer.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

### Safety Zone Visualization

Visualizing safety zones helps ensure the robot operates within safe boundaries:

```python
import rclpy
from rclpy.node import Node
from visualization_msgs.msg import Marker
from geometry_msgs.msg import Point
from std_msgs.msg import Header
import numpy as np

class SafetyZoneVisualizer(Node):
    def __init__(self):
        super().__init__('safety_zone_visualizer')

        # Publisher for safety zones
        self.safety_zone_publisher = self.create_publisher(
            Marker,
            'safety_zone_visualization',
            10
        )

        # Publisher for joint limit visualization
        self.joint_limit_publisher = self.create_publisher(
            MarkerArray,
            'joint_limit_visualization',
            10
        )

        # Timer to publish safety visualization
        self.timer = self.create_timer(0.5, self.publish_safety_visualization)

        # Joint limits for visualization
        self.joint_limits = {
            'hip_joint': {'min': -1.57, 'max': 1.57},      # -90° to 90°
            'knee_joint': {'min': -2.36, 'max': 0.0},      # -135° to 0°
            'ankle_joint': {'min': -0.52, 'max': 0.52}     # -30° to 30°
        }

        self.get_logger().info('Safety Zone Visualizer initialized')

    def publish_safety_visualization(self):
        """
        Visualize safety zones and limits
        """
        # Publish workspace safety boundary
        safety_marker = Marker()
        safety_marker.header = Header()
        safety_marker.header.frame_id = 'base_link'
        safety_marker.header.stamp = self.get_clock().now().to_msg()
        safety_marker.ns = 'safety'
        safety_marker.id = 0
        safety_marker.type = Marker.CUBE
        safety_marker.action = Marker.ADD

        # Define a cubic safety zone
        safety_marker.pose.position.x = 0.0
        safety_marker.pose.position.y = 0.0
        safety_marker.pose.position.z = 0.5
        safety_marker.pose.orientation.w = 1.0

        # Set size of safety zone (2m x 2m x 1m)
        safety_marker.scale.x = 2.0
        safety_marker.scale.y = 2.0
        safety_marker.scale.z = 1.0

        # Semi-transparent red for safety zone
        safety_marker.color.r = 1.0
        safety_marker.color.g = 0.0
        safety_marker.color.b = 0.0
        safety_marker.color.a = 0.2

        # Publish safety zone
        self.safety_zone_publisher.publish(safety_marker)

        # Publish joint limit visualization as markers
        marker_array = MarkerArray()

        for i, (joint_name, limits) in enumerate(self.joint_limits.items()):
            # Create a marker to represent the joint's position limits
            limit_marker = Marker()
            limit_marker.header = Header()
            limit_marker.header.frame_id = 'base_link'
            limit_marker.header.stamp = self.get_clock().now().to_msg()
            limit_marker.ns = 'joint_limits'
            limit_marker.id = i
            limit_marker.type = Marker.TEXT_VIEW_FACING
            limit_marker.action = Marker.ADD

            # Position the marker based on joint index
            limit_marker.pose.position.x = i * 0.3
            limit_marker.pose.position.y = 0.0
            limit_marker.pose.position.z = 1.0
            limit_marker.pose.orientation.w = 1.0

            # Set text content
            limit_marker.text = f"{joint_name}: [{limits['min']:.2f}, {limits['max']:.2f}]"

            # Set text properties
            limit_marker.scale.z = 0.1  # Text size
            limit_marker.color.r = 1.0
            limit_marker.color.g = 1.0
            limit_marker.color.b = 0.0
            limit_marker.color.a = 1.0

            marker_array.markers.append(limit_marker)

        # Publish joint limit markers
        self.joint_limit_publisher.publish(marker_array)

def main(args=None):
    rclpy.init(args=args)
    safety_visualizer = SafetyZoneVisualizer()

    try:
        rclpy.spin(safety_visualizer)
    except KeyboardInterrupt:
        pass
    finally:
        safety_visualizer.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Emergency Stop Visualization

### Visualizing Emergency Stop State

Visualizing the emergency stop state is critical for safety monitoring:

```python
import rclpy
from rclpy.node import Node
from visualization_msgs.msg import Marker
from std_msgs.msg import Bool, Header

class EmergencyStopVisualizer(Node):
    def __init__(self):
        super().__init__('emergency_stop_visualizer')

        # Subscriber for emergency stop status
        self.emergency_stop_subscriber = self.create_subscription(
            Bool,
            '/emergency_stop',
            self.emergency_stop_callback,
            10
        )

        # Publisher for emergency stop visualization
        self.emergency_visual_publisher = self.create_publisher(
            Marker,
            'emergency_stop_visualization',
            10
        )

        # Initial state
        self.emergency_active = False

        self.get_logger().info('Emergency Stop Visualizer initialized')

    def emergency_stop_callback(self, msg):
        """
        Handle emergency stop status updates
        """
        self.emergency_active = msg.data
        self.publish_emergency_visualization()

    def publish_emergency_visualization(self):
        """
        Visualize emergency stop state
        """
        # Create a large visual indicator for emergency stop
        emergency_marker = Marker()
        emergency_marker.header = Header()
        emergency_marker.header.frame_id = 'base_link'
        emergency_marker.header.stamp = self.get_clock().now().to_msg()
        emergency_marker.ns = 'emergency'
        emergency_marker.id = 0
        emergency_marker.type = Marker.TEXT_VIEW_FACING
        emergency_marker.action = Marker.ADD

        # Position the emergency indicator
        emergency_marker.pose.position.x = 0.0
        emergency_marker.pose.position.y = 0.0
        emergency_marker.pose.position.z = 1.5
        emergency_marker.pose.orientation.w = 1.0

        # Set text based on emergency state
        if self.emergency_active:
            emergency_marker.text = "EMERGENCY STOP ACTIVE"
            emergency_marker.color.r = 1.0  # Red
            emergency_marker.color.g = 0.0
            emergency_marker.color.b = 0.0
        else:
            emergency_marker.text = "SYSTEM NORMAL"
            emergency_marker.color.r = 0.0  # Green
            emergency_marker.color.g = 1.0
            emergency_marker.color.b = 0.0

        emergency_marker.color.a = 1.0

        # Set text size
        emergency_marker.scale.z = 0.2

        # Publish emergency visualization
        self.emergency_visual_publisher.publish(emergency_marker)

def main(args=None):
    rclpy.init(args=args)
    emergency_visualizer = EmergencyStopVisualizer()

    try:
        rclpy.spin(emergency_visualizer)
    except KeyboardInterrupt:
        pass
    finally:
        emergency_visualizer.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Integration with Motion Control

### Combined Visualization Node

A comprehensive visualization node that combines all elements:

```python
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
from visualization_msgs.msg import MarkerArray, Marker
from trajectory_msgs.msg import JointTrajectory
from std_msgs.msg import Bool, Header
from geometry_msgs.msg import Point
import numpy as np

class HumanoidControlVisualizer(Node):
    def __init__(self):
        super().__init__('humanoid_control_visualizer')

        # Subscribers
        self.joint_subscriber = self.create_subscription(
            JointState,
            '/joint_states',
            self.joint_callback,
            10
        )

        self.trajectory_subscriber = self.create_subscription(
            JointTrajectory,
            '/joint_trajectory_controller/joint_trajectory',
            self.trajectory_callback,
            10
        )

        self.emergency_stop_subscriber = self.create_subscription(
            Bool,
            '/emergency_stop',
            self.emergency_stop_callback,
            10
        )

        # Publishers
        self.visualization_publisher = self.create_publisher(
            MarkerArray,
            'humanoid_control_visualization',
            10
        )

        # State variables
        self.current_positions = {}
        self.emergency_active = False
        self.planned_trajectory = None

        # Timer for visualization updates
        self.timer = self.create_timer(0.1, self.publish_visualization)

        self.get_logger().info('Humanoid Control Visualizer initialized')

    def joint_callback(self, msg):
        """
        Update current joint positions
        """
        for i, name in enumerate(msg.name):
            if i < len(msg.position):
                self.current_positions[name] = msg.position[i]

    def trajectory_callback(self, msg):
        """
        Store planned trajectory for visualization
        """
        self.planned_trajectory = msg

    def emergency_stop_callback(self, msg):
        """
        Update emergency stop state
        """
        self.emergency_active = msg.data

    def publish_visualization(self):
        """
        Publish comprehensive visualization
        """
        marker_array = MarkerArray()

        # Add current joint position indicators
        for i, (joint_name, position) in enumerate(self.current_positions.items()):
            # Create a marker for each joint position
            joint_marker = Marker()
            joint_marker.header = Header()
            joint_marker.header.frame_id = 'base_link'
            joint_marker.header.stamp = self.get_clock().now().to_msg()
            joint_marker.ns = 'current_joints'
            joint_marker.id = i
            joint_marker.type = Marker.CYLINDER
            joint_marker.action = Marker.ADD

            # Position based on joint index and value
            joint_marker.pose.position.x = i * 0.1
            joint_marker.pose.position.y = position * 0.3
            joint_marker.pose.position.z = 0.1
            joint_marker.pose.orientation.w = 1.0

            # Size and color based on position
            joint_marker.scale.x = 0.03
            joint_marker.scale.y = 0.03
            joint_marker.scale.z = abs(position) * 0.2 + 0.05

            # Color based on position and safety
            joint_marker.color.r = min(1.0, abs(position) / 1.57)  # Red for extreme positions
            joint_marker.color.g = 1.0 - joint_marker.color.r
            joint_marker.color.b = 0.5
            joint_marker.color.a = 0.8

            marker_array.markers.append(joint_marker)

        # Add emergency stop indicator
        emergency_marker = Marker()
        emergency_marker.header = Header()
        emergency_marker.header.frame_id = 'base_link'
        emergency_marker.header.stamp = self.get_clock().now().to_msg()
        emergency_marker.ns = 'emergency'
        emergency_marker.id = 999
        emergency_marker.type = Marker.TEXT_VIEW_FACING
        emergency_marker.action = Marker.ADD

        emergency_marker.pose.position.x = 0.0
        emergency_marker.pose.position.y = 0.0
        emergency_marker.pose.position.z = 1.0
        emergency_marker.pose.orientation.w = 1.0

        if self.emergency_active:
            emergency_marker.text = "EMERGENCY STOP"
            emergency_marker.color.r = 1.0
            emergency_marker.color.g = 0.0
            emergency_marker.color.b = 0.0
        else:
            emergency_marker.text = "NORMAL OPERATION"
            emergency_marker.color.r = 0.0
            emergency_marker.color.g = 1.0
            emergency_marker.color.b = 0.0

        emergency_marker.color.a = 1.0
        emergency_marker.scale.z = 0.15

        marker_array.markers.append(emergency_marker)

        # Publish all visualization markers
        self.visualization_publisher.publish(marker_array)

def main(args=None):
    rclpy.init(args=args)
    control_visualizer = HumanoidControlVisualizer()

    try:
        rclpy.spin(control_visualizer)
    except KeyboardInterrupt:
        pass
    finally:
        control_visualizer.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## RViz Configuration for Humanoid Control

### Optimized RViz Setup

For humanoid motion control, your RViz configuration should include:

1. **RobotModel** display to visualize the robot's current configuration
2. **TF** display to visualize coordinate frames and transformations
3. **Marker/MarkerArray** displays for custom visualization elements
4. **JointState** display for detailed joint information
5. **InteractiveMarkers** for manual trajectory planning (if available)

### Configuration Best Practices

When configuring RViz for humanoid control:

1. **Use appropriate coordinate frames**: Set the fixed frame to a stable reference like `odom` or `map`
2. **Organize displays logically**: Group related displays together
3. **Use appropriate update rates**: Balance visualization quality with performance
4. **Color-code safety information**: Use red for dangerous states, green for safe states
5. **Include time stamps**: Ensure all visualization messages have current time stamps

## Summary

In this chapter, we've learned how to use RViz specifically for humanoid motion control visualization. We covered:

1. Visualizing humanoid robot models and joint states
2. Displaying planned trajectories for motion control
3. Creating balance and safety zone indicators
4. Visualizing emergency stop states
5. Integrating all visualization elements into a comprehensive display

RViz is an essential tool for debugging and understanding humanoid motion control systems. Proper visualization helps identify potential issues before they become safety concerns and provides valuable feedback during robot operation.