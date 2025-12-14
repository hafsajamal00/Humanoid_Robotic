---
title: "Chapter 4 - Nav2 Path Planning for Humanoids"
sidebar_position: 5
---

# Chapter 4: Nav2 Path Planning for Humanoids

## Introduction to Navigation for Humanoid Robots

Navigation for humanoid robots presents unique challenges compared to wheeled robots. While Navigation2 (Nav2) was originally designed with ground vehicles in mind, it can be adapted for bipedal locomotion with specific customizations. This chapter covers how to configure Nav2 specifically for humanoid robot path planning and navigation.

## Humanoid-Specific Navigation Challenges

Humanoid robots face several unique challenges when navigating:

- **Bipedal locomotion**: Unlike wheeled robots, humanoid robots must maintain balance while moving
- **Center of mass**: The high center of mass requires careful path planning to avoid falls
- **Joint limitations**: Hip, knee, and ankle joints have specific constraints that affect path execution
- **Step planning**: Each step must be carefully planned to maintain stability
- **Terrain requirements**: Different from wheeled robots; requires traversable ground surfaces

## Nav2 Architecture for Humanoid Robots

The Nav2 stack consists of several key components that need to be configured for humanoid robots:

### Global Planner
- Plans the overall path from start to goal
- For humanoids, this must consider terrain traversability and step-able surfaces
- Uses costmap to identify valid paths that are safe for bipedal locomotion

### Local Planner
- Executes short-term navigation commands
- For humanoids, this interfaces with the walking controller
- Handles real-time obstacle avoidance while maintaining balance

### Costmap
- Represents the environment with cost values
- For humanoids, costmaps must account for step height limitations
- Considers ground traversability rather than just obstacle avoidance

## Configuring Nav2 for Humanoid Robots

### Costmap Parameters

Humanoid robots have specific costmap requirements:

```yaml
# global_costmap_params.yaml
global_costmap:
  global_frame: map
  robot_base_frame: base_link
  update_frequency: 1.0
  static_map: true
  transform_tolerance: 0.5
  
  plugins:
    - {name: static_layer, type: "nav2_costmap_2d::StaticLayer"}
    - {name: obstacle_layer, type: "nav2_costmap_2d::VoxelLayer"}
    - {name: inflation_layer, type: "nav2_costmap_2d::InflationLayer"}
  
  inflation_layer:
    inflation_radius: 0.5  # Humanoid robot's safety radius
    cost_scaling_factor: 3.0
```

```yaml
# local_costmap_params.yaml
local_costmap:
  global_frame: odom
  robot_base_frame: base_link
  update_frequency: 5.0
  publish_frequency: 2.0
  static_map: false
  rolling_window: true
  width: 4
  height: 4
  resolution: 0.05
  
  plugins:
    - {name: obstacle_layer, type: "nav2_costmap_2d::ObstacleLayer"}
    - {name: voxel_layer, type: "nav2_costmap_2d::VoxelLayer"}
    - {name: inflation_layer, type: "nav2_costmap_2d::InflationLayer"}
```

### Planner Server Configuration

```yaml
# planner_server_params.yaml
planner_server:
  ros__parameters:
    expected_planner_frequency: 20.0
    planner_plugins: ["GridBased"]
    GridBased:
      plugin: "nav2_navfn_planner/NavfnPlanner"
      tolerance: 0.5
      use_astar: false
      allow_unknown: true
```

## Humanoid-Specific Navigation Considerations

### Step Height and Clearance

Humanoid robots have specific limitations that affect navigation:

- **Step height**: Maximum height difference that can be traversed in a single step
- **Step length**: Maximum distance between consecutive foot placements
- **Ground clearance**: Minimum height for obstacles that can be stepped over

### Balance and Stability

When planning paths for humanoid robots, consider:

- **ZMP (Zero Momentum Point)**: Path should keep ZMP within the support polygon
- **Foot placement**: Planned steps should maintain balance at each position
- **Turning radius**: Humanoids have limitations on how sharply they can turn

### Walking Controller Integration

The navigation system must interface with the humanoid's walking controller:

- **Step-by-step execution**: Rather than continuous motion, humanoids move step-by-step
- **Balance preservation**: Each step must maintain robot stability
- **Timing coordination**: Proper timing between steps is crucial for stable walking

## Implementation Example

### Launch File for Humanoid Navigation

```xml
<!-- humanoid_navigation.launch.py -->
from launch import LaunchDescription
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
import os

def generate_launch_description():
    # Parameters files
    bt_xml_file = os.path.join(
        get_package_share_directory('nav2_bt_navigator'),
        'behavior_trees',
        'navigate_w_replanning_and_recovery.xml'
    )
    
    config_dir = os.path.join(
        get_package_share_directory('physical_ai_humanoid_navigation'),
        'config'
    )
    
    return LaunchDescription([
        Node(
            package='nav2_controller',
            executable='controller_server',
            name='controller_server',
            parameters=[os.path.join(config_dir, 'humanoid_controller_params.yaml')],
            output='screen'
        ),
        
        Node(
            package='nav2_planner',
            executable='planner_server',
            name='planner_server',
            parameters=[os.path.join(config_dir, 'planner_server_params.yaml')],
            output='screen'
        ),
        
        Node(
            package='nav2_recoveries',
            executable='recoveries_server',
            name='recoveries_server',
            parameters=[os.path.join(config_dir, 'humanoid_recovery_params.yaml')],
            output='screen'
        ),
        
        Node(
            package='nav2_bt_navigator',
            executable='bt_navigator',
            name='bt_navigator',
            parameters=[{
                'bt_xml_filename': bt_xml_file,
                'default_server_timeout': 20
            }],
            output='screen'
        ),
        
        Node(
            package='nav2_lifecycle_manager',
            executable='lifecycle_manager',
            name='lifecycle_manager_navigation',
            parameters=[{
                'use_sim_time': True,
                'autostart': True,
                'node_names': [
                    'controller_server',
                    'planner_server',
                    'recoveries_server',
                    'bt_navigator'
                ]
            }],
        )
    ])
```

### Controller Configuration

```yaml
# humanoid_controller_params.yaml
controller_server:
  ros__parameters:
    use_sim_time: True
    controller_frequency: 10.0  # Lower frequency for humanoid step-by-step movement
    min_x_velocity_threshold: 0.001
    min_y_velocity_threshold: 0.001
    min_theta_velocity_threshold: 0.001
    progress_checker_plugin: "progress_checker"
    goal_checker_plugin: "goal_checker"
    controller_plugins: ["FollowPath"]
    
    # Progress checker parameters
    progress_checker:
      plugin: "nav2_controller::SimpleProgressChecker"
      required_movement_radius: 0.5
      movement_time_allowance: 10.0
    
    # Goal checker parameters
    goal_checker:
      plugin: "nav2_controller::SimpleGoalChecker"
      xy_goal_tolerance: 0.25  # Larger tolerance for humanoid locomotion
      yaw_goal_tolerance: 0.25
      stateful: True
    
    # Controller specific parameters
    FollowPath:
      plugin: "nav2_regulated_pure_pursuit_controller::RegulatedPurePursuitController"
      desired_linear_vel: 0.2  # Slower speed for humanoid stability
      lookahead_dist: 0.6
      min_lookahead_dist: 0.3
      max_lookahead_dist: 0.9
      lookahead_time: 1.5
      transform_tolerance: 0.1
      heading_scoring: false
      rotation_speed_slowing_factor: 1.0
      max_allowed_time_to_collision_up_to_carrot: 1.0
      use_regulated_linear_velocity_scaling: true
      use_cost_regulated_linear_velocity_scaling: true
      regulated_linear_scaling_min_radius: 0.9
      regulated_linear_scaling_min_speed: 0.05
      use_rotate_to_heading: true
      rotate_to_heading_angular_vel: 0.4
      max_angular_accel: 0.5
```

## Integration with Isaac Sim and Isaac ROS

To effectively use Nav2 with the Isaac ecosystem:

- **Localization**: Use Isaac ROS VSLAM output for accurate robot positioning
- **Mapping**: Integrate maps generated by Isaac ROS VSLAM with Nav2 costmaps
- **Simulation**: Test navigation behaviors in Isaac Sim before physical deployment

## Safety Considerations

When implementing navigation for humanoid robots:

- **Emergency stop**: Implement reliable stop mechanisms
- **Fall detection**: Monitor for loss of balance or stability
- **Stair detection**: Avoid paths that lead to stairs or ledges
- **Obstacle validation**: Ensure obstacles are truly impassable rather than step-able

## Performance Evaluation

Evaluate humanoid navigation performance using:

- **Success rate**: Percentage of goals reached successfully
- **Time to goal**: How long it takes to reach destinations
- **Path efficiency**: How close to optimal the path is
- **Stability**: How well the robot maintains balance during navigation
- **Step accuracy**: How accurately steps are executed along the planned path

## Learning Outcomes

By the end of this chapter, you should be able to:

- Configure Nav2 for humanoid robot navigation requirements
- Set up costmaps for bipedal locomotion constraints
- Integrate Nav2 with Isaac ROS perception systems
- Implement safety considerations for humanoid navigation
- Evaluate navigation performance for humanoid robots

## Prerequisites

Before working with Nav2 path planning:

- Complete Chapter 1: NVIDIA Isaac Overview & Brain Simulation
- Complete Chapter 2: Simulation & Synthetic Data Generation
- Complete Chapter 3: Isaac ROS VSLAM & Navigation
- Have Isaac Sim running with a configured humanoid robot
- Have Nav2 packages installed and accessible

## Next Steps

The next chapter will cover the integration of all Isaac components into a complete AI-Robot Brain system for humanoid navigation.