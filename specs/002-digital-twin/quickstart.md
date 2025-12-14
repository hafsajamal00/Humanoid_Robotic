# Quickstart Guide: Physical AI & Humanoid Robotics — Module 2: The Digital Twin

**Date**: 2025-12-12
**Feature**: Physical AI & Humanoid Robotics — Module 2: The Digital Twin
**Branch**: 002-digital-twin

## Overview

This quickstart guide provides the essential steps to set up and run the digital twin simulation environment for educational purposes. This includes Gazebo physics simulation, Unity visualization, and sensor simulation components.

## Prerequisites

### System Requirements
- Operating System: Linux (Ubuntu 22.04 LTS), Windows 10/11, or macOS 12+
- RAM: 8GB minimum, 16GB recommended
- CPU: Multi-core processor (Intel i5/AMD Ryzen 5 or better)
- GPU: Dedicated graphics card recommended for Unity rendering
- Disk Space: 10GB free space

### Software Dependencies
1. **ROS 2 Humble Hawksbill**
   - Installation: Follow official ROS 2 installation guide for your platform
   - Environment setup: Source ROS 2 setup script

2. **Gazebo Harmonic**
   - Installation: `sudo apt install gazebo` (Ubuntu) or equivalent for other platforms
   - Verify: `gazebo --version`

3. **Unity 2022.3 LTS**
   - Download from Unity Hub
   - Install Unity Robotics Package via Package Manager

4. **Python 3.8+**
   - Verify: `python3 --version`
   - Required packages: `pip3 install rclpy`

## Installation Steps

### 1. Set Up ROS 2 Environment
```bash
# Source ROS 2 setup
source /opt/ros/humble/setup.bash

# Create workspace for simulation packages
mkdir -p ~/digital_twin_ws/src
cd ~/digital_twin_ws
colcon build
source install/setup.bash
```

### 2. Install Gazebo Simulation Packages
```bash
# Install Gazebo Harmonic and ROS 2 bridge
sudo apt install ros-humble-gazebo-ros-pkgs ros-humble-gazebo-dev
sudo apt install ros-humble-ros-gz
```

### 3. Clone Simulation Assets
```bash
cd ~/digital_twin_ws/src
git clone [repository-url]  # Replace with actual repository URL
cd ~/digital_twin_ws
colcon build
source install/setup.bash
```

### 4. Unity Setup
1. Open Unity Hub and create a new 3D project
2. Open Package Manager (Window > Package Manager)
3. Install "ROS TCP Connector" from Unity Robotics Package
4. Import any required humanoid robot models

## Running the Simulation

### 1. Launch Gazebo Environment
```bash
# Source the workspace
source ~/digital_twin_ws/install/setup.bash

# Launch the digital twin simulation
ros2 launch digital_twin_simulation digital_twin.launch.py
```

### 2. Start Unity Visualization
1. In Unity, open the digital twin visualization scene
2. Configure the ROS TCP Connector IP and port
3. Press Play to start visualization

### 3. Run Sensor Simulation Examples
```bash
# Terminal 1: Launch the simulation
source ~/digital_twin_ws/install/setup.bash
ros2 launch digital_twin_simulation digital_twin.launch.py

# Terminal 2: Run LiDAR sensor example
source ~/digital_twin_ws/install/setup.bash
ros2 run digital_twin_examples lidar_sensor_example.py

# Terminal 3: Run IMU sensor example
source ~/digital_twin_ws/install/setup.bash
ros2 run digital_twin_examples imu_sensor_example.py
```

## Basic Examples

### Example 1: Simple Robot Spawn
```bash
# Spawn a humanoid robot in the default environment
ros2 run digital_twin_examples spawn_humanoid.py --model_name my_robot --x 0 --y 0 --z 1
```

### Example 2: Physics Parameter Adjustment
```bash
# Set gravity to Earth normal
ros2 service call /world/default/set_gravity gazebo_msgs/srv/SetGravity "{gravity: {x: 0.0, y: 0.0, z: -9.8}}"

# Adjust friction parameters
ros2 service call /world/default/set_physics_parameters gazebo_msgs/srv/SetPhysics "{ode_config: {mu: 1.0, mu2: 1.0}}"
```

### Example 3: Sensor Data Subscription
```bash
# Monitor LiDAR data
ros2 topic echo /my_robot/lidar_scan sensor_msgs/msg/LaserScan

# Monitor IMU data
ros2 topic echo /my_robot/imu sensor_msgs/msg/Imu
```

## Verification Steps

1. **Gazebo Visualization**: Confirm the robot appears in Gazebo with proper physics behavior
2. **Unity Sync**: Verify that Unity visualization updates in sync with Gazebo simulation
3. **Sensor Data**: Check that sensor topics are publishing data using `ros2 topic list` and `ros2 topic echo`
4. **Robot Control**: Test basic movement commands to ensure robot responds appropriately

## Troubleshooting

### Common Issues

**Issue**: Gazebo fails to start
- Solution: Check ROS 2 environment is sourced, verify Gazebo installation

**Issue**: Unity visualization not updating
- Solution: Verify ROS TCP Connector settings, check network connectivity between ROS and Unity

**Issue**: Sensor topics not publishing
- Solution: Confirm sensor plugins are loaded in robot URDF, check Gazebo simulation is running

**Issue**: Performance problems (low FPS)
- Solution: Reduce rendering quality in Unity, simplify environment geometry, check hardware requirements

## Next Steps

1. Complete the introductory tutorial: "Intro to Gazebo & Digital Twins"
2. Explore physics parameters in "Physics & Collisions" chapter
3. Create custom environments in "Environment Building & Humanoid Spawning"
4. Integrate Unity visualization in "Unity Overview for Robotics"
5. Experiment with sensor simulation in "Sensor Simulation (LiDAR, Depth, IMU)"

## Support Resources

- ROS 2 Documentation: https://docs.ros.org/
- Gazebo Documentation: https://gazebosim.org/docs/
- Unity Robotics Package: https://github.com/Unity-Technologies/ROS-TCP-Connector
- Simulation tutorials: [Link to Module 2 documentation]