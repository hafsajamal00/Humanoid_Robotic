# Quickstart Guide: Physical AI & Humanoid Robotics Book

## Overview
This guide helps you get started with the Physical AI & Humanoid Robotics educational content. The book is organized into modules that build on each other, with Modules 2-3 focusing on sensor integration & perception and humanoid motion control.

## Prerequisites
- Completion of Module 1 (ROS 2 fundamentals, nodes, topics, rclpy, URDF)
- Basic Python programming knowledge
- ROS 2 installed (Humble Hawksbill or later recommended)
- Basic understanding of Linux command line

## Setup Environment

### 1. Install ROS 2
```bash
# Follow official ROS 2 installation guide for your OS
# Recommended: ROS 2 Humble Hawksbill (LTS)
```

### 2. Verify Installation
```bash
# Check ROS 2 installation
ros2 --version

# Source ROS 2 environment
source /opt/ros/humble/setup.bash  # For Ubuntu
```

### 3. Install Required Packages
```bash
# Install common packages needed for the examples
sudo apt update
sudo apt install ros-humble-rclpy ros-humble-sensor-msgs ros-humble-geometry-msgs
sudo apt install ros-humble-ros2-control ros-humble-ros2-controllers
```

## Navigate the Content

### Module 2: Sensor Integration & Perception
1. **Sensor Types** - Learn about LIDAR, IMU, and camera sensors
2. **ROS 2 Sensor Nodes** - Work with sensor data streams
3. **Perception Pipelines** - Build Python-based perception systems
4. **RViz Visualization** - Visualize sensor data and robot state

### Module 3: Humanoid Motion Control
1. **Motion Control Basics** - Understand humanoid robot control
2. **ROS 2 Control & Joint Commands** - Control robot joints
3. **Balance & Safety Limits** - Implement safety measures
4. **Trajectory Planning & Execution** - Plan and execute movements

## First Exercise: Simple Sensor Node

Create your first sensor node following these steps:

1. Create a new ROS 2 package:
```bash
mkdir -p ~/ros2_ws/src
cd ~/ros2_ws/src
ros2 pkg create --build-type ament_python sensor_examples
```

2. Write a basic sensor subscriber (example from Chapter 2):
```python
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan

class SensorSubscriber(Node):
    def __init__(self):
        super().__init__('sensor_subscriber')
        self.subscription = self.create_subscription(
            LaserScan,
            'scan',
            self.listener_callback,
            10)

    def listener_callback(self, msg):
        self.get_logger().info(f'Distance: {msg.ranges[0]:.2f}m')

def main(args=None):
    rclpy.init(args=args)
    sensor_subscriber = SensorSubscriber()
    rclpy.spin(sensor_subscriber)
    sensor_subscriber.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
```

3. Run the example:
```bash
cd ~/ros2_ws
colcon build --packages-select sensor_examples
source install/setup.bash
ros2 run sensor_examples sensor_subscriber
```

## Development Best Practices

### For Code Examples
- Keep examples under 20 lines as specified
- Use clear variable names
- Include comments explaining key concepts
- Follow ROS 2 naming conventions
- Test examples in your environment

### For Learning
- Complete exercises in order
- Practice with simulation environments first
- Review ROS 2 fundamentals if needed
- Join the ROS community for additional help

## Troubleshooting

### Common Issues
- **Package not found**: Ensure you've sourced the ROS 2 environment
- **Permission errors**: Check your ROS 2 installation permissions
- **Network issues**: ROS 2 requires proper network configuration for multi-machine setups

### Getting Help
- Check the ROS 2 documentation
- Use the ROS answers forum
- Review the book's GitHub repository for errata

## Next Steps
1. Complete Module 2 before moving to Module 3
2. Practice with the simulation environments provided
3. Build on the examples to create your own robotics applications
4. Contribute back to the community by sharing your learnings