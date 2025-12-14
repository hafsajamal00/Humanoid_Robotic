---
sidebar_position: 4
---

# Environment Building & Humanoid Spawning

## Overview

Creating custom environments and spawning humanoid robots is essential for testing and validating robotics applications. In this chapter, we'll explore how to build custom simulation environments in Gazebo and spawn humanoid robots with proper configuration for realistic physics interaction.

## Learning Outcomes

After completing this chapter, you will be able to:

- Create custom environments using SDF format with geometric shapes, textures, and lighting
- Spawn humanoid robot models into the simulation with proper URDF/SDF configuration
- Configure robot starting positions and orientations in custom environments
- Place obstacles and interactive objects in the environment
- Validate proper robot-environment interaction with physics properties

## Chapter Objectives

- Learn the fundamentals of SDF (Simulation Description Format)
- Create custom environment models with obstacles and terrain
- Implement proper robot spawning procedures
- Configure physics properties for environment objects
- Test robot-environment interactions

## Introduction to SDF (Simulation Description Format)

SDF (Simulation Description Format) is the native format for describing environments, robots, and objects in Gazebo. It's an XML-based format that defines the physical and visual properties of objects in the simulation.

### Basic SDF Structure

```xml
<?xml version="1.0" ?>
<sdf version="1.7">
  <world name="my_world">
    <include>
      <uri>model://ground_plane</uri>
    </include>

    <include>
      <uri>model://sun</uri>
    </include>

    <!-- Your custom environment elements go here -->

  </world>
</sdf>
```

### SDF Elements for Environments

Key elements for environment building:

- `<model>`: Defines a complete object with geometry, physics, and plugins
- `<link>`: Physical components of a model
- `<collision>`: Defines collision properties
- `<visual>`: Defines visual appearance
- `<joint>`: Connects links together
- `<physics>`: Defines global physics properties

## Creating Custom Environments

### Basic Environment with Walls

Let's create a simple arena environment:

```xml
<?xml version="1.0" ?>
<sdf version="1.7">
  <world name="simple_arena">
    <!-- Ground plane -->
    <include>
      <uri>model://ground_plane</uri>
    </include>

    <!-- Sun -->
    <include>
      <uri>model://sun</uri>
    </include>

    <!-- Arena walls -->
    <!-- North wall -->
    <model name="wall_north">
      <pose>0 5 1 0 0 0</pose>
      <static>true</static>
      <link name="link">
        <collision name="collision">
          <geometry>
            <box>
              <size>10 1 2</size>
            </box>
          </geometry>
        </collision>
        <visual name="visual">
          <geometry>
            <box>
              <size>10 1 2</size>
            </box>
          </geometry>
          <material>
            <ambient>0.5 0.5 0.5 1</ambient>
            <diffuse>0.8 0.8 0.8 1</diffuse>
          </material>
        </visual>
      </link>
    </model>

    <!-- South wall -->
    <model name="wall_south">
      <pose>0 -5 1 0 0 0</pose>
      <static>true</static>
      <link name="link">
        <collision name="collision">
          <geometry>
            <box>
              <size>10 1 2</size>
            </box>
          </geometry>
        </collision>
        <visual name="visual">
          <geometry>
            <box>
              <size>10 1 2</size>
            </box>
          </geometry>
          <material>
            <ambient>0.5 0.5 0.5 1</ambient>
            <diffuse>0.8 0.8 0.8 1</diffuse>
          </material>
        </visual>
      </link>
    </model>

    <!-- East wall -->
    <model name="wall_east">
      <pose>5 0 1 0 0 0</pose>
      <static>true</static>
      <link name="link">
        <collision name="collision">
          <geometry>
            <box>
              <size>1 10 2</size>
            </box>
          </geometry>
        </collision>
        <visual name="visual">
          <geometry>
            <box>
              <size>1 10 2</size>
            </box>
          </geometry>
          <material>
            <ambient>0.5 0.5 0.5 1</ambient>
            <diffuse>0.8 0.8 0.8 1</diffuse>
          </material>
        </visual>
      </link>
    </model>

    <!-- West wall -->
    <model name="wall_west">
      <pose>-5 0 1 0 0 0</pose>
      <static>true</static>
      <link name="link">
        <collision name="collision">
          <geometry>
            <box>
              <size>1 10 2</size>
            </box>
          </geometry>
        </collision>
        <visual name="visual">
          <geometry>
            <box>
              <size>1 10 2</size>
            </box>
          </geometry>
          <material>
            <ambient>0.5 0.5 0.5 1</ambient>
            <diffuse>0.8 0.8 0.8 1</diffuse>
          </material>
        </visual>
      </link>
    </model>
  </world>
</sdf>
```

Save this as `assets/simulation-configs/environments/basic-arena.sdf`.

### Adding Obstacles

You can also add various obstacles to challenge the humanoid robot:

```xml
<!-- Example: Adding a box obstacle -->
<model name="obstacle_box">
  <pose>0 0 0.5 0 0 0</pose>
  <link name="link">
    <collision name="collision">
      <geometry>
        <box>
          <size>0.5 0.5 1.0</size>
        </box>
      </geometry>
      <surface>
        <friction>
          <ode>
            <mu>1.0</mu>
            <mu2>1.0</mu2>
          </ode>
        </friction>
      </surface>
    </collision>
    <visual name="visual">
      <geometry>
        <box>
          <size>0.5 0.5 1.0</size>
        </box>
      </geometry>
      <material>
        <ambient>0.8 0.3 0.3 1</ambient>
        <diffuse>1.0 0.4 0.4 1</diffuse>
      </material>
    </visual>
    <inertial>
      <mass>1.0</mass>
      <inertia>
        <ixx>0.083</ixx>
        <ixy>0</ixy>
        <ixz>0</ixz>
        <iyy>0.083</iyy>
        <iyz>0</iyz>
        <izz>0.083</izz>
      </inertia>
    </inertial>
  </link>
</model>
```

## Humanoid Robot Spawning

### Using Gazebo Services to Spawn Robots

Gazebo provides services to dynamically spawn entities into the simulation. Here's how to spawn a humanoid robot using Python and ROS 2:

```python
import rclpy
from rclpy.node import Node
from gazebo_msgs.srv import SpawnEntity
from geometry_msgs.msg import Pose
from std_msgs.msg import String

class HumanoidSpawner(Node):
    def __init__(self):
        super().__init__('humanoid_spawner')

        # Create service client to spawn entities
        self.spawn_client = self.create_client(
            SpawnEntity,
            '/spawn_entity'
        )

        while not self.spawn_client.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('Waiting for spawn service...')

        self.get_logger().info('Humanoid spawner initialized')

    def spawn_humanoid_from_urdf(self, robot_name, urdf_file_path, x=0.0, y=0.0, z=1.0):
        """
        Spawn a humanoid robot from a URDF file
        """
        # Read the URDF file
        try:
            with open(urdf_file_path, 'r') as file:
                robot_description = file.read()
        except FileNotFoundError:
            self.get_logger().error(f'URDF file not found: {urdf_file_path}')
            return False

        # Create spawn request
        request = SpawnEntity.Request()
        request.name = robot_name
        request.xml = robot_description

        # Set initial pose
        request.initial_pose.position.x = x
        request.initial_pose.position.y = y
        request.initial_pose.position.z = z
        request.initial_pose.orientation.x = 0.0
        request.initial_pose.orientation.y = 0.0
        request.initial_pose.orientation.z = 0.0
        request.initial_pose.orientation.w = 1.0

        # Call the service
        future = self.spawn_client.call_async(request)

        # Wait for response
        while not future.done():
            rclpy.spin_once(self, timeout_sec=0.1)

        response = future.result()
        if response.success:
            self.get_logger().info(f'Successfully spawned {robot_name} at ({x}, {y}, {z})')
        else:
            self.get_logger().error(f'Failed to spawn {robot_name}: {response.status_message}')

        return response.success

    def spawn_basic_humanoid(self, robot_name, x=0.0, y=0.0, z=1.0):
        """
        Spawn a basic humanoid robot using a simple URDF definition
        """
        # Simple humanoid URDF (simplified for example)
        basic_humanoid_urdf = '''
        <?xml version="1.0"?>
        <robot name="{}">
          <link name="base_link">
            <visual>
              <geometry>
                <capsule length="0.8" radius="0.1"/>
              </geometry>
              <material name="blue">
                <color rgba="0 0 1 1"/>
              </material>
            </visual>
            <collision>
              <geometry>
                <capsule length="0.8" radius="0.1"/>
              </geometry>
            </collision>
            <inertial>
              <mass value="10.0"/>
              <inertia ixx="1.0" ixy="0.0" ixz="0.0" iyy="1.0" iyz="0.0" izz="1.0"/>
            </inertial>
          </link>

          <link name="head">
            <visual>
              <geometry>
                <sphere radius="0.15"/>
              </geometry>
              <material name="white">
                <color rgba="1 1 1 1"/>
              </material>
            </visual>
            <collision>
              <geometry>
                <sphere radius="0.15"/>
              </geometry>
            </collision>
            <inertial>
              <mass value="2.0"/>
              <inertia ixx="0.02" ixy="0.0" ixz="0.0" iyy="0.02" iyz="0.0" izz="0.02"/>
            </inertial>
          </link>

          <joint name="head_joint" type="fixed">
            <parent link="base_link"/>
            <child link="head"/>
            <origin xyz="0 0 0.5"/>
          </joint>
        </robot>
        '''.format(robot_name)

        request = SpawnEntity.Request()
        request.name = robot_name
        request.xml = basic_humanoid_urdf

        # Set initial pose
        request.initial_pose.position.x = x
        request.initial_pose.position.y = y
        request.initial_pose.position.z = z
        request.initial_pose.orientation.x = 0.0
        request.initial_pose.orientation.y = 0.0
        request.initial_pose.orientation.z = 0.0
        request.initial_pose.orientation.w = 1.0

        # Call the service
        future = self.spawn_client.call_async(request)

        # Wait for response
        while not future.done():
            rclpy.spin_once(self, timeout_sec=0.1)

        response = future.result()
        if response.success:
            self.get_logger().info(f'Successfully spawned basic {robot_name} at ({x}, {y}, {z})')
        else:
            self.get_logger().error(f'Failed to spawn {robot_name}: {response.status_message}')

        return response.success

def main(args=None):
    rclpy.init(args=args)
    spawner = HumanoidSpawner()

    # Example: spawn a humanoid robot after a brief delay
    import time
    time.sleep(2)  # Wait for Gazebo to be ready

    # Spawn a basic humanoid robot
    spawner.spawn_basic_humanoid("my_humanoid", 0.0, 0.0, 1.0)

    try:
        rclpy.spin(spawner)
    except KeyboardInterrupt:
        pass
    finally:
        spawner.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

Save this as `assets/code-examples/gazebo-physics/spawn-humanoid.py`.

## Placing Obstacles Programmatically

Here's how to place obstacles in the environment using Python:

```python
import rclpy
from rclpy.node import Node
from gazebo_msgs.srv import SpawnEntity
from geometry_msgs.msg import Pose
import math

class ObstaclePlacer(Node):
    def __init__(self):
        super().__init__('obstacle_placer')

        # Create service client to spawn entities
        self.spawn_client = self.create_client(
            SpawnEntity,
            '/spawn_entity'
        )

        while not self.spawn_client.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('Waiting for spawn service...')

        self.get_logger().info('Obstacle placer initialized')

    def spawn_cube_obstacle(self, name, x=0.0, y=0.0, z=0.5, size=1.0, mass=1.0):
        """
        Spawn a cube-shaped obstacle
        """
        cube_sdf = f'''
        <sdf version="1.7">
          <model name="{name}">
            <pose>{x} {y} {z} 0 0 0</pose>
            <link name="link">
              <collision name="collision">
                <geometry>
                  <box>
                    <size>{size} {size} {size}</size>
                  </box>
                </geometry>
                <surface>
                  <friction>
                    <ode>
                      <mu>1.0</mu>
                      <mu2>1.0</mu2>
                    </ode>
                  </friction>
                </surface>
              </collision>
              <visual name="visual">
                <geometry>
                  <box>
                    <size>{size} {size} {size}</size>
                  </box>
                </geometry>
                <material>
                  <ambient>0.8 0.3 0.3 1</ambient>
                  <diffuse>1.0 0.4 0.4 1</diffuse>
                </material>
              </visual>
              <inertial>
                <mass>{mass}</mass>
                <inertia>
                  <ixx>{mass * (size*size + size*size) / 12}</ixx>
                  <ixy>0</ixy>
                  <ixz>0</ixz>
                  <iyy>{mass * (size*size + size*size) / 12}</iyy>
                  <iyz>0</iyz>
                  <izz>{mass * (size*size + size*size) / 12}</izz>
                </inertia>
              </inertial>
            </link>
          </model>
        </sdf>
        '''

        request = SpawnEntity.Request()
        request.name = name
        request.xml = cube_sdf
        request.initial_pose.position.x = x
        request.initial_pose.position.y = y
        request.initial_pose.position.z = z
        request.initial_pose.orientation.w = 1.0

        future = self.spawn_client.call_async(request)

        while not future.done():
            rclpy.spin_once(self, timeout_sec=0.1)

        response = future.result()
        if response.success:
            self.get_logger().info(f'Successfully spawned {name} at ({x}, {y}, {z})')
        else:
            self.get_logger().error(f'Failed to spawn {name}: {response.status_message}')

        return response.success

    def create_obstacle_course(self):
        """
        Create a simple obstacle course
        """
        obstacles = [
            {"name": "obstacle_1", "x": 2.0, "y": 0.0, "z": 0.5, "size": 0.5, "mass": 2.0},
            {"name": "obstacle_2", "x": -1.5, "y": 1.5, "z": 0.5, "size": 0.7, "mass": 3.0},
            {"name": "obstacle_3", "x": 0.0, "y": -2.0, "z": 0.5, "size": 0.4, "mass": 1.5},
            {"name": "obstacle_4", "x": 1.5, "y": 2.0, "z": 0.5, "size": 0.6, "mass": 2.5},
        ]

        for obs_data in obstacles:
            self.spawn_cube_obstacle(**obs_data)

def main(args=None):
    rclpy.init(args=args)
    placer = ObstaclePlacer()

    # Create an obstacle course
    import time
    time.sleep(2)  # Wait for Gazebo to be ready

    placer.create_obstacle_course()

    try:
        rclpy.spin(placer)
    except KeyboardInterrupt:
        pass
    finally:
        placer.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

Save this as `assets/code-examples/gazebo-physics/place-obstacles.py`.

## Environment Configuration Concepts

### Physics Properties for Environments

When creating environments, consider these physics properties:

1. **Friction**: Determines how objects interact when in contact
2. **Restitution**: How "bouncy" objects are (0 = no bounce, 1 = perfectly elastic)
3. **Mass**: Affects how objects respond to forces
4. **Inertia**: How objects resist changes in rotational motion

### Best Practices for Environment Building

1. **Start Simple**: Begin with basic geometric shapes before adding complexity
2. **Validate Physics**: Test interactions to ensure realistic behavior
3. **Consider Performance**: Complex environments can slow down simulation
4. **Document Layouts**: Keep track of object positions for reproducible experiments
5. **Test with Robots**: Always validate environments with actual robot models

## Integrating with Previous Concepts

The environments we create should work with the physics concepts from the previous chapter:

```python
import rclpy
from rclpy.node import Node
from gazebo_msgs.srv import SetPhysicsProperties, SpawnEntity
from gazebo_msgs.msg import ODEPhysics
from geometry_msgs.msg import Vector3

class IntegratedEnvironmentBuilder(Node):
    def __init__(self):
        super().__init__('integrated_environment_builder')

        # Physics service client
        self.physics_client = self.create_client(
            SetPhysicsProperties,
            '/set_physics_properties'
        )

        # Spawn service client
        self.spawn_client = self.create_client(
            SpawnEntity,
            '/spawn_entity'
        )

        while not self.physics_client.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('Waiting for physics service...')

        while not self.spawn_client.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('Waiting for spawn service...')

        self.get_logger().info('Integrated environment builder initialized')

    def setup_optimized_environment(self):
        """
        Set up physics properties optimized for humanoid environment interaction
        """
        # Configure physics for humanoid simulation
        request = SetPhysicsProperties.Request()

        # Set gravity (Earth-like)
        request.gravity = Vector3()
        request.gravity.x = 0.0
        request.gravity.y = 0.0
        request.gravity.z = -9.81

        # Configure ODE physics engine with parameters optimized for humanoid interaction
        request.ode_config = ODEPhysics()
        request.ode_config.auto_disable_bodies = False
        request.ode_config.sor_pgs_precon_iters = 0
        request.ode_config.sor_pgs_iters = 50
        request.ode_config.sor_pgs_w = 1.3
        request.ode_config.contact_surface_layer = 0.001
        request.ode_config.contact_max_correcting_vel = 100.0
        request.ode_config.cfm = 0.0
        request.ode_config.erp = 0.2
        request.ode_config.max_contacts = 20

        future = self.physics_client.call_async(request)

        while not future.done():
            rclpy.spin_once(self, timeout_sec=0.1)

        response = future.result()
        if response.success:
            self.get_logger().info('Successfully configured physics for humanoid environment')
        else:
            self.get_logger().error(f'Failed to configure physics: {response.status_message}')

        return response.success

def main(args=None):
    rclpy.init(args=args)
    builder = IntegratedEnvironmentBuilder()

    # Set up optimized physics
    builder.setup_optimized_environment()

    try:
        rclpy.spin(builder)
    except KeyboardInterrupt:
        pass
    finally:
        builder.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Troubleshooting Common Issues

### Robot Falls Through Floor

- Check if the ground plane model is included in the world
- Verify collision properties are properly defined
- Ensure static property is set for immovable objects

### Robot Doesn't Respond to Physics

- Verify mass and inertia properties are defined
- Check if the robot is set as static (should be false)
- Ensure physics engine is properly configured

### Slow Simulation

- Reduce complexity of collision geometries
- Lower the number of contact points
- Simplify visual geometries
- Consider using primitive shapes instead of complex meshes

## Summary

In this chapter, we've learned how to:

1. Create custom environments using SDF format
2. Spawn humanoid robots into simulation with proper configuration
3. Place obstacles and interactive objects in the environment
4. Configure physics properties for realistic interactions
5. Integrate environment building with physics concepts
6. Troubleshoot common environment-related issues

These skills are essential for creating diverse testing scenarios for humanoid robots in digital twin applications. In the next chapter, we'll explore how to use Unity for enhanced rendering and human-robot interaction visualization.