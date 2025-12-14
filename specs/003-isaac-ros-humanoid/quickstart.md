# Quickstart: Isaac ROS Humanoid Navigation

## Overview
This quickstart guide will help you set up and run the Isaac ROS Humanoid Navigation educational module using NVIDIA Isaac Sim, Isaac ROS VSLAM, and Nav2.

## Prerequisites

- NVIDIA GPU with CUDA support (RTX 30/40 series recommended)
- ROS 2 Humble Hawksbill installed
- NVIDIA Isaac Sim installed
- Isaac ROS packages installed
- Nav2 packages installed
- Docusaurus documentation system

## Setup

### 1. Clone the Repository
```bash
git clone <repository-url>
cd <repository-name>
```

### 2. Install Dependencies
```bash
# Install ROS 2 dependencies
rosdep install --from-paths src --ignore-src -r -y

# Install Python dependencies
pip3 install -r requirements.txt

# Install Docusaurus dependencies
cd docs
npm install
```

### 3. Configure Isaac Sim Environment
```bash
# Set Isaac Sim path
export ISAAC_SIM_PATH=/path/to/isaac-sim

# Source ROS 2 environment
source /opt/ros/humble/setup.bash
```

## Running the Isaac Sim Simulation

### 1. Launch Isaac Sim with Humanoid Robot
```bash
# Terminal 1 - Launch Isaac Sim
ros2 launch isaac_ros_examples isaac_sim.launch.py
```

### 2. Set up the Simulation Environment
```bash
# Terminal 2 - Configure simulation parameters
ros2 run isaac_ros_examples setup_environment.py --robot-model=models/humanoid/Atlas.urdf --scene=scenes/outdoor_park.usd
```

## Running VSLAM (Visual SLAM)

### 1. Start Isaac ROS VSLAM Components
```bash
# Terminal 1 - Start Isaac ROS stereo image processor
ros2 launch isaac_ros_visual_slam isaac_ros_stereo_image_processor.launch.py
```

### 2. Start Isaac ROS Visual SLAM
```bash
# Terminal 2 - Start VSLAM
ros2 launch isaac_ros_visual_slam isaac_ros_visual_slam.launch.py
```

### 3. Visualize VSLAM Results
```bash
# Terminal 3 - Launch RViz to visualize maps and poses
ros2 run rviz2 rviz2 -d /path/to/vslam_config.rviz
```

## Running Nav2 Path Planning for Humanoids

### 1. Launch Nav2 Stack for Humanoid
```bash
# Terminal 1 - Start Nav2 with humanoid-specific configuration
ros2 launch nav2_bringup navigation_launch.py use_sim_time:=true
```

### 2. Launch Navigation Interface
```bash
# Terminal 2 - Start navigation interface
ros2 run nav2_example_interfaces navigation_interface.py
```

### 3. Send Navigation Goal
```bash
# Send a navigation goal to the humanoid robot
python3 examples/send_navigation_goal.py --x 5.0 --y 3.0 --theta 1.57
```

## Running Complete AI-Robot Brain Integration

### 1. Launch Integrated System
```bash
# Launch the complete system with Isaac Sim, VSLAM, and Nav2
ros2 launch isaac_ros_humanoid_integration complete_system.launch.py
```

### 2. Set Goal in RViz
```bash
# In RViz, use the "2D Goal Pose" button to set navigation goals
```

## Testing the Educational Modules

### Chapter 1: NVIDIA Isaac Overview
```bash
# Run the Isaac Sim setup example
python3 examples/chapter_1_isaac_overview.py
```

### Chapter 2: Simulation & Synthetic Data Generation
```bash
# Generate synthetic training data
python3 examples/chapter_2_synthetic_data.py --duration 60 --output /data/synthetic
```

### Chapter 3: Isaac ROS VSLAM
```bash
# Run VSLAM example with performance metrics
python3 examples/chapter_3_vslam_example.py --evaluate
```

### Chapter 4: Nav2 Path Planning for Humanoids
```bash
# Run humanoid-specific navigation example
python3 examples/chapter_4_nav2_humanoid.py --constraints
```

## Docusaurus Documentation

### 1. Build Documentation
```bash
cd docs
npm run build
```

### 2. Serve Documentation Locally
```bash
cd docs
npm run serve
```

### 3. Access Documentation
Open `http://localhost:3000` in your browser to access the educational modules.

## Troubleshooting

### Common Issues:

1. **Isaac Sim won't start**
   - Check NVIDIA GPU drivers and CUDA installation
   - Verify Isaac Sim license

2. **VSLAM performance is slow**
   - Ensure GPU acceleration is enabled
   - Check CUDA compute capability of your GPU

3. **Navigation fails**
   - Verify robot configuration and constraints
   - Check map quality and localization accuracy

### Viewing Logs
```bash
# View logs for Isaac Sim
ros2 launch isaac_ros_examples isaac_sim.launch.py log_level:=debug

# View logs for VSLAM
ros2 launch isaac_ros_visual_slam isaac_ros_visual_slam.launch.py log_level:=debug

# View logs for Nav2
ros2 launch nav2_bringup navigation_launch.py log_level:=debug
```

## Performance Metrics

- **VSLAM Processing**: Should achieve >30 FPS with hardware acceleration
- **Navigation Accuracy**: Localization accuracy <0.05m for static environments
- **Path Planning**: Should find valid paths with 85%+ success rate
- **Simulation**: Should run at real-time speed (60 FPS)

## Next Steps

1. Explore the complete educational modules in the `docs/` directory
2. Experiment with different humanoid robot models
3. Try different environments and lighting conditions
4. Generate your own synthetic datasets
5. Customize navigation parameters for your specific use case