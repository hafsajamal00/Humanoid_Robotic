---
sidebar_position: 3
---

# Physics & Collisions

## Overview

Understanding physics and collision handling is fundamental to creating realistic digital twins of humanoid robots. In this chapter, we'll explore how Gazebo simulates physical forces, gravity, friction, and collision responses that make our humanoid robots behave realistically in virtual environments.

## Learning Outcomes

After completing this chapter, you will be able to:

- Configure gravity and other physics parameters for humanoid simulation
- Set up collision detection and response for robot models
- Understand friction models and their impact on robot locomotion
- Implement realistic joint dynamics and constraints
- Troubleshoot common physics-related issues in simulation

## Chapter Objectives

- Master Gazebo physics engine configuration
- Implement collision models for humanoid robots
- Configure friction parameters for realistic movement
- Understand joint dynamics and constraints
- Optimize physics parameters for performance and stability

## Physics Engine Fundamentals

Gazebo uses a physics engine (typically ODE, Bullet, or DART) to simulate realistic physical interactions. For humanoid robots, physics simulation is critical for:

- **Balance and Stability**: Understanding how robots maintain balance
- **Locomotion**: Simulating walking, running, and other movements
- **Manipulation**: Modeling how robots interact with objects
- **Safety**: Ensuring robots respond appropriately to physical interactions

### Key Physics Parameters

The main physics parameters that affect humanoid robot simulation include:

1. **Gravity**: The constant force pulling objects downward
2. **Friction**: The force resisting motion when surfaces contact
3. **Damping**: Energy dissipation that slows motion over time
4. **Restitution**: How "bouncy" collisions are (coefficient of restitution)
5. **Mass and Inertia**: Properties that determine how objects respond to forces

## Gravity Configuration

Gravity is the primary force that affects humanoid robots in simulation. For Earth-like conditions, gravity should be set to approximately 9.81 m/s² downward.

### Setting Global Gravity

```python
import rclpy
from rclpy.node import Node
from gazebo_msgs.srv import SetPhysicsProperties

class GravityConfigurator(Node):
    def __init__(self):
        super().__init__('gravity_configurator')

        self.gravity_client = self.create_client(
            SetPhysicsProperties,
            '/set_physics_properties'
        )

        while not self.gravity_client.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('Waiting for physics service...')

    def set_gravity(self, gravity_x=0.0, gravity_y=0.0, gravity_z=-9.81):
        """
        Set global gravity parameters
        """
        from gazebo_msgs.msg import ODEPhysics

        request = SetPhysicsProperties.Request()
        request.gravity.x = gravity_x
        request.gravity.y = gravity_y
        request.gravity.z = gravity_z

        # Include other required physics properties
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

        future = self.gravity_client.call_async(request)
        return future

def main(args=None):
    rclpy.init(args=args)
    gravity_node = GravityConfigurator()

    # Set Earth-like gravity
    future = gravity_node.set_gravity()

    try:
        rclpy.spin_once(gravity_node, timeout_sec=2)
    except KeyboardInterrupt:
        pass
    finally:
        gravity_node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

### Variable Gravity Scenarios

You can also simulate different gravitational environments:

```python
# Moon gravity (about 1/6 of Earth)
moon_gravity = -9.81 / 6  # ~1.63 m/s²

# Zero gravity (for space robotics simulation)
zero_gravity = 0.0
```

## Collision Detection and Response

Collision detection is essential for preventing robots from passing through objects and for simulating realistic physical interactions.

### Collision Models in URDF/SDF

In robot models, collisions are defined separately from visual elements:

```xml
<!-- Example collision definition in URDF -->
<link name="link_name">
  <collision>
    <origin xyz="0 0 0" rpy="0 0 0"/>
    <geometry>
      <box size="0.1 0.1 0.1"/>
    </geometry>
  </collision>

  <visual>
    <origin xyz="0 0 0" rpy="0 0 0"/>
    <geometry>
      <box size="0.1 0.1 0.1"/>
    </geometry>
  </visual>

  <inertial>
    <mass value="1.0"/>
    <inertia ixx="0.01" ixy="0.0" ixz="0.0"
             iyy="0.01" iyz="0.0" izz="0.01"/>
  </inertial>
</link>
```

### Collision Properties

Collision properties determine how objects interact:

- **Surface Properties**: Friction, restitution, and contact parameters
- **Collision Detection**: How contacts are detected and processed
- **Response Models**: How forces are calculated and applied

## Friction Models

Friction is critical for humanoid locomotion. Without proper friction, robots cannot walk or maintain balance effectively.

### Types of Friction

1. **Static Friction**: Prevents objects from starting to move
2. **Dynamic Friction**: Acts on objects in motion
3. **Rolling Friction**: Resistance to rolling motion

### Configuring Friction in SDF

```xml
<!-- Example friction configuration in SDF -->
<collision name="collision">
  <geometry>
    <box>
      <size>0.1 0.1 0.1</size>
    </box>
  </geometry>
  <surface>
    <friction>
      <ode>
        <mu>1.0</mu>      <!-- Static friction coefficient -->
        <mu2>1.0</mu2>    <!-- Secondary friction coefficient -->
        <slip1>0.0</slip1> <!-- Primary slip coefficient -->
        <slip2>0.0</slip2> <!-- Secondary slip coefficient -->
      </ode>
    </friction>
  </surface>
</collision>
```

### Friction in Humanoid Robotics

For humanoid robots, friction is particularly important for:

- **Foot-ground contact**: Essential for walking and balance
- **Hand-object interaction**: Important for manipulation tasks
- **Joint constraints**: Affects how joints behave under load

## Joint Dynamics and Constraints

Humanoid robots have complex joint systems that require careful modeling for realistic behavior.

### Joint Types in Simulation

1. **Revolute Joints**: Rotational motion (like hinges)
2. **Prismatic Joints**: Linear motion (like sliders)
3. **Ball Joints**: 3D rotational motion
4. **Fixed Joints**: No motion (for connecting parts)

### Joint Limits and Dynamics

```xml
<!-- Example joint configuration in URDF -->
<joint name="hip_joint" type="revolute">
  <parent link="torso"/>
  <child link="thigh"/>
  <origin xyz="0 0 -0.1" rpy="0 0 0"/>
  <axis xyz="0 0 1"/>
  <limit lower="-1.57" upper="1.57" effort="100" velocity="3.0"/>
  <dynamics damping="1.0" friction="0.1"/>
</joint>
```

### Joint Control in Simulation

```python
import rclpy
from rclpy.node import Node
from std_msgs.msg import Float64MultiArray
from sensor_msgs.msg import JointState

class JointDynamicsController(Node):
    def __init__(self):
        super().__init__('joint_dynamics_controller')

        # Publisher for joint commands
        self.joint_command_publisher = self.create_publisher(
            Float64MultiArray,
            '/position_commands',  # This would be specific to your robot
            10
        )

        # Subscriber for joint states
        self.joint_state_subscriber = self.create_subscription(
            JointState,
            '/joint_states',
            self.joint_state_callback,
            10
        )

        self.current_positions = {}

        self.get_logger().info('Joint dynamics controller initialized')

    def joint_state_callback(self, msg):
        """
        Update current joint positions
        """
        for i, name in enumerate(msg.name):
            if i < len(msg.position):
                self.current_positions[name] = msg.position[i]

    def send_joint_command(self, joint_names, positions):
        """
        Send position commands to joints
        """
        command_msg = Float64MultiArray()
        command_msg.data = positions

        self.joint_command_publisher.publish(command_msg)
        self.get_logger().info(f'Sent joint command for {len(joint_names)} joints')

def main(args=None):
    rclpy.init(args=args)
    controller = JointDynamicsController()

    try:
        rclpy.spin(controller)
    except KeyboardInterrupt:
        pass
    finally:
        controller.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Physics Optimization

### Performance Considerations

Physics simulation can be computationally expensive. To optimize performance:

1. **Reduce Update Rate**: Balance accuracy with performance
2. **Simplify Models**: Use simpler collision geometries when possible
3. **Limit Contact Points**: Reduce the number of contact calculations
4. **Adjust Solver Parameters**: Tune physics solver settings

### Stability Considerations

For stable simulation:

1. **Time Step**: Use appropriate physics time steps (typically 0.001s)
2. **Iterations**: Adjust solver iterations for convergence
3. **Constraints**: Ensure joint limits and constraints are realistic
4. **Mass Ratios**: Avoid extreme mass ratios between connected bodies

## Troubleshooting Physics Issues

### Common Problems and Solutions

1. **Objects Falling Through Each Other**:
   - Check collision geometries
   - Verify physics update rate
   - Adjust ERP (Error Reduction Parameter)

2. **Unstable Joints**:
   - Review joint limits and dynamics
   - Check mass and inertia properties
   - Verify solver parameters

3. **Excessive Bouncing**:
   - Reduce restitution coefficients
   - Increase damping values
   - Adjust contact parameters

4. **Robot Sliding Instead of Walking**:
   - Increase friction coefficients
   - Verify foot geometry and collision models
   - Check center of mass positioning

## Advanced Physics Concepts

### Center of Mass and Stability

The center of mass (CoM) is crucial for humanoid stability:

```python
def calculate_com(robot_parts):
    """
    Calculate center of mass for robot parts
    """
    total_mass = 0.0
    weighted_pos = [0.0, 0.0, 0.0]

    for part in robot_parts:
        mass = part.mass
        pos = [part.x, part.y, part.z]

        total_mass += mass
        weighted_pos[0] += mass * pos[0]
        weighted_pos[1] += mass * pos[1]
        weighted_pos[2] += mass * pos[2]

    if total_mass > 0:
        com_x = weighted_pos[0] / total_mass
        com_y = weighted_pos[1] / total_mass
        com_z = weighted_pos[2] / total_mass
        return [com_x, com_y, com_z]

    return [0.0, 0.0, 0.0]
```

### Zero Moment Point (ZMP)

ZMP is important for humanoid locomotion:

```python
def calculate_zmp_forces(foot_positions, applied_forces):
    """
    Calculate Zero Moment Point for humanoid balance
    """
    # Simplified ZMP calculation
    # In practice, this would involve more complex dynamics
    total_force = sum(f[2] for f in applied_forces)  # Sum of Z forces
    moment_x = sum(f[2] * p[0] - f[0] * p[2] for f, p in zip(applied_forces, foot_positions))
    moment_y = sum(f[0] * p[2] - f[2] * p[0] for f, p in zip(applied_forces, foot_positions))

    if abs(total_force) > 0.001:  # Avoid division by zero
        zmp_x = moment_y / total_force
        zmp_y = -moment_x / total_force
        return [zmp_x, zmp_y]

    return [0.0, 0.0]
```

## Summary

In this chapter, we've covered:

1. The fundamentals of physics simulation in Gazebo
2. How to configure gravity and other physics parameters
3. Collision detection and response for humanoid robots
4. Friction models and their importance for locomotion
5. Joint dynamics and constraints for realistic movement
6. Optimization and troubleshooting techniques
7. Advanced concepts like center of mass and ZMP

Understanding these physics concepts is essential for creating realistic digital twins that accurately represent the behavior of physical humanoid robots. In the next chapter, we'll explore how to build custom environments and spawn humanoid robots in Gazebo.