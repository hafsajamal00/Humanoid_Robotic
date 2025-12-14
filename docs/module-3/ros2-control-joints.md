---
sidebar_position: 3
---

# ROS 2 Control & Joint Commands

## Overview

ROS 2 provides a comprehensive control framework for commanding robot joints and other actuators. In this chapter, we'll explore how to use the ROS 2 control ecosystem to send commands to humanoid robot joints, implement position, velocity, and effort control, and manage complex multi-joint trajectories.

## Learning Outcomes

After completing this chapter, you will be able to:

- Use ROS 2 Control to command robot joints
- Implement position, velocity, and effort control modes
- Create and execute multi-joint trajectories
- Monitor and respond to joint state feedback
- Handle control errors and safety limits

## Chapter Objectives

- Understand the ROS 2 Control architecture
- Implement joint position control for humanoid robots
- Create trajectory controllers for coordinated motion
- Monitor joint states and handle control errors
- Apply safety limits to joint commands

## ROS 2 Control Architecture

### Overview of ros2_control

The `ros2_control` framework provides a hardware abstraction layer that allows ROS 2 to interface with various robot hardware. The architecture includes:

1. **Hardware Interface**: Abstraction layer for physical hardware
2. **Controllers**: Software components that generate commands
3. **Controller Manager**: Orchestrates controller loading/unloading
4. **Resource Manager**: Manages hardware resources

### Key Components

- **Joint State Interface**: Reads current joint positions, velocities, efforts
- **Joint Command Interface**: Writes desired joint commands
- **Controllers**: Implement specific control behaviors (position, velocity, effort)

## Joint State Control

### Reading Joint States

```python
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState

class JointStateMonitor(Node):
    def __init__(self):
        super().__init__('joint_state_monitor')

        # Subscribe to joint states
        self.joint_state_subscriber = self.create_subscription(
            JointState,
            '/joint_states',
            self.joint_state_callback,
            10
        )

        self.joint_positions = {}
        self.joint_velocities = {}
        self.joint_efforts = {}

        self.get_logger().info('Joint State Monitor initialized')

    def joint_state_callback(self, msg):
        """
        Process joint state messages
        """
        for i, name in enumerate(msg.name):
            if i < len(msg.position):
                self.joint_positions[name] = msg.position[i]
            if i < len(msg.velocity):
                self.joint_velocities[name] = msg.velocity[i]
            if i < len(msg.effort):
                self.joint_efforts[name] = msg.effort[i]

        # Log some information
        self.get_logger().info(f'Received joint state for {len(msg.name)} joints')

    def get_joint_position(self, joint_name):
        """
        Get the current position of a specific joint
        """
        return self.joint_positions.get(joint_name, 0.0)

def main(args=None):
    rclpy.init(args=args)
    joint_monitor = JointStateMonitor()

    try:
        rclpy.spin(joint_monitor)
    except KeyboardInterrupt:
        pass
    finally:
        joint_monitor.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Joint Command Control

### Position Control

```python
import rclpy
from rclpy.node import Node
from std_msgs.msg import Float64MultiArray
from sensor_msgs.msg import JointState

class PositionController(Node):
    def __init__(self):
        super().__init__('position_controller')

        # Publisher for position commands (for example implementation)
        self.position_publisher = self.create_publisher(
            Float64MultiArray,
            '/position_commands',
            10
        )

        # Subscribe to joint states for feedback
        self.joint_state_subscriber = self.create_subscription(
            JointState,
            '/joint_states',
            self.joint_state_callback,
            10
        )

        self.current_positions = {}

        # Timer for control loop
        self.control_timer = self.create_timer(0.02, self.control_loop)  # 50 Hz

        self.get_logger().info('Position Controller initialized')

    def joint_state_callback(self, msg):
        """
        Update current joint positions
        """
        for i, name in enumerate(msg.name):
            if i < len(msg.position):
                self.current_positions[name] = msg.position[i]

    def control_loop(self):
        """
        Main control loop for position control
        """
        # Example: Move joints to a specific configuration
        target_positions = {
            'left_hip_joint': 0.1,
            'left_knee_joint': -0.5,
            'left_ankle_joint': 0.2,
            'right_hip_joint': 0.1,
            'right_knee_joint': -0.5,
            'right_ankle_joint': 0.2
        }

        # Check current positions and adjust commands
        commands = Float64MultiArray()

        for joint_name, target_pos in target_positions.items():
            current_pos = self.current_positions.get(joint_name, 0.0)

            # Simple proportional control
            error = target_pos - current_pos
            command = current_pos + 0.1 * error  # 10% of error

            commands.data.append(command)

        # Publish commands
        self.position_publisher.publish(commands)

def main(args=None):
    rclpy.init(args=args)
    pos_controller = PositionController()

    try:
        rclpy.spin(pos_controller)
    except KeyboardInterrupt:
        pass
    finally:
        pos_controller.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Trajectory Control

### Sending Joint Trajectories

```python
import rclpy
from rclpy.node import Node
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint
from builtin_interfaces.msg import Duration

class TrajectoryController(Node):
    def __init__(self):
        super().__init__('trajectory_controller')

        # Publisher for joint trajectories
        self.trajectory_publisher = self.create_publisher(
            JointTrajectory,
            '/joint_trajectory_controller/joint_trajectory',
            10
        )

        # Timer to send a trajectory command
        self.trajectory_timer = self.create_timer(5.0, self.send_trajectory)

        self.get_logger().info('Trajectory Controller initialized')

    def send_trajectory(self):
        """
        Send a multi-point trajectory
        """
        trajectory_msg = JointTrajectory()
        trajectory_msg.joint_names = [
            'left_hip_joint', 'left_knee_joint', 'left_ankle_joint',
            'right_hip_joint', 'right_knee_joint', 'right_ankle_joint'
        ]

        # Define trajectory points
        points = []

        # Point 1: Initial position
        point1 = JointTrajectoryPoint()
        point1.positions = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
        point1.time_from_start = Duration(sec=0, nanosec=0)
        points.append(point1)

        # Point 2: First intermediate position
        point2 = JointTrajectoryPoint()
        point2.positions = [0.1, -0.2, 0.1, 0.1, -0.2, 0.1]
        point2.time_from_start = Duration(sec=2, nanosec=0)
        points.append(point2)

        # Point 3: Second intermediate position
        point3 = JointTrajectoryPoint()
        point3.positions = [0.05, -0.4, 0.15, 0.05, -0.4, 0.15]
        point3.time_from_start = Duration(sec=4, nanosec=0)
        points.append(point3)

        # Point 4: Final position
        point4 = JointTrajectoryPoint()
        point4.positions = [0.0, -0.5, 0.2, 0.0, -0.5, 0.2]
        point4.time_from_start = Duration(sec=6, nanosec=0)
        points.append(point4)

        trajectory_msg.points = points

        # Publish the trajectory
        self.trajectory_publisher.publish(trajectory_msg)
        self.get_logger().info('Published trajectory with {} points'.format(len(points)))

def main(args=None):
    rclpy.init(args=args)
    traj_controller = TrajectoryController()

    try:
        rclpy.spin(traj_controller)
    except KeyboardInterrupt:
        pass
    finally:
        traj_controller.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Safety and Limits

### Implementing Joint Limits

```python
import rclpy
from rclpy.node import Node
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint
from builtin_interfaces.msg import Duration
from sensor_msgs.msg import JointState

class SafeController(Node):
    def __init__(self):
        super().__init__('safe_controller')

        # Publisher for safe trajectories
        self.trajectory_publisher = self.create_publisher(
            JointTrajectory,
            '/joint_trajectory_controller/joint_trajectory',
            10
        )

        # Subscriber for joint states
        self.joint_state_subscriber = self.create_subscription(
            JointState,
            '/joint_states',
            self.joint_state_callback,
            10
        )

        # Define joint limits (example values)
        self.joint_limits = {
            'left_hip_joint': {'min': -1.57, 'max': 1.57},  # -90° to 90°
            'left_knee_joint': {'min': -2.36, 'max': 0.0},  # -135° to 0°
            'left_ankle_joint': {'min': -0.52, 'max': 0.52},  # -30° to 30°
            'right_hip_joint': {'min': -1.57, 'max': 1.57},
            'right_knee_joint': {'min': -2.36, 'max': 0.0},
            'right_ankle_joint': {'min': -0.52, 'max': 0.52}
        }

        self.current_positions = {}

        # Timer for safety checks
        self.safety_timer = self.create_timer(0.1, self.safety_check)

        self.get_logger().info('Safe Controller initialized')

    def joint_state_callback(self, msg):
        """
        Update current joint positions
        """
        for i, name in enumerate(msg.name):
            if i < len(msg.position):
                self.current_positions[name] = msg.position[i]

    def apply_joint_limits(self, joint_names, positions):
        """
        Apply joint limits to positions
        """
        limited_positions = []
        for joint_name, pos in zip(joint_names, positions):
            limits = self.joint_limits.get(joint_name, {'min': -float('inf'), 'max': float('inf')})
            limited_pos = max(limits['min'], min(limits['max'], pos))
            limited_positions.append(limited_pos)
        return limited_positions

    def safety_check(self):
        """
        Check for safety violations
        """
        for joint_name, current_pos in self.current_positions.items():
            limits = self.joint_limits.get(joint_name)
            if limits:
                if current_pos < limits['min'] or current_pos > limits['max']:
                    self.get_logger().warn(f'Joint {joint_name} out of limits: {current_pos:.3f}')

    def send_safe_trajectory(self, joint_names, positions, duration=2.0):
        """
        Send a trajectory with safety checks
        """
        # Apply joint limits
        safe_positions = self.apply_joint_limits(joint_names, positions)

        # Create trajectory message
        trajectory_msg = JointTrajectory()
        trajectory_msg.joint_names = joint_names

        point = JointTrajectoryPoint()
        point.positions = safe_positions
        point.time_from_start = Duration(sec=int(duration), nanosec=0)

        trajectory_msg.points = [point]

        # Publish the trajectory
        self.trajectory_publisher.publish(trajectory_msg)
        self.get_logger().info(f'Sent safe trajectory for {len(joint_names)} joints')

def main(args=None):
    rclpy.init(args=args)
    safe_controller = SafeController()

    # Example: Send a safe trajectory command
    joint_names = ['left_hip_joint', 'left_knee_joint', 'left_ankle_joint']
    positions = [0.5, -1.0, 0.3]  # Will be limited if exceeding joint limits

    def send_command():
        safe_controller.send_safe_trajectory(joint_names, positions)

    # Timer to send command after 2 seconds
    timer = safe_controller.create_timer(2.0, send_command)

    try:
        rclpy.spin(safe_controller)
    except KeyboardInterrupt:
        pass
    finally:
        safe_controller.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Advanced Control Concepts

### Velocity and Effort Control

In addition to position control, ROS 2 Control supports velocity and effort control:

```python
import rclpy
from rclpy.node import Node
from std_msgs.msg import Float64MultiArray

class MultiModeController(Node):
    def __init__(self):
        super().__init__('multi_mode_controller')

        # Publishers for different control modes
        self.position_publisher = self.create_publisher(
            Float64MultiArray,
            '/position_commands',
            10
        )

        self.velocity_publisher = self.create_publisher(
            Float64MultiArray,
            '/velocity_commands',
            10
        )

        self.effort_publisher = self.create_publisher(
            Float64MultiArray,
            '/effort_commands',
            10
        )

        self.control_mode = 'position'  # 'position', 'velocity', or 'effort'

        self.get_logger().info('Multi-Mode Controller initialized')

    def set_control_mode(self, mode):
        """
        Set the control mode
        """
        if mode in ['position', 'velocity', 'effort']:
            self.control_mode = mode
            self.get_logger().info(f'Control mode set to: {mode}')
        else:
            self.get_logger().error(f'Invalid control mode: {mode}')

    def send_command(self, joint_names, values):
        """
        Send commands based on current control mode
        """
        command_msg = Float64MultiArray()
        command_msg.data = values

        if self.control_mode == 'position':
            self.position_publisher.publish(command_msg)
        elif self.control_mode == 'velocity':
            self.velocity_publisher.publish(command_msg)
        elif self.control_mode == 'effort':
            self.effort_publisher.publish(command_msg)

def main(args=None):
    rclpy.init(args=args)
    multi_controller = MultiModeController()

    # Example usage
    joint_names = ['joint1', 'joint2', 'joint3']
    values = [0.5, 0.3, 0.1]

    multi_controller.set_control_mode('position')
    multi_controller.send_command(joint_names, values)

    try:
        rclpy.spin(multi_controller)
    except KeyboardInterrupt:
        pass
    finally:
        multi_controller.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Controller Configuration

### YAML Configuration Example

ROS 2 Control systems are typically configured using YAML files:

```yaml
# controller_manager:
#   ros__parameters:
#     update_rate: 100  # Hz

#     joint_trajectory_controller:
#       type: joint_trajectory_controller/JointTrajectoryController

#     joint_state_broadcaster:
#       type: joint_state_broadcaster/JointStateBroadcaster

# joint_trajectory_controller:
#   ros__parameters:
#     joints:
#       - left_hip_joint
#       - left_knee_joint
#       - left_ankle_joint
#       - right_hip_joint
#       - right_knee_joint
#       - right_ankle_joint

#     command_interfaces:
#       - position

#     state_interfaces:
#       - position
#       - velocity
```

## Best Practices

### 1. Proper Error Handling

Always implement proper error handling for control operations:

```python
def send_trajectory_with_error_handling(self, trajectory_msg):
    """
    Send trajectory with error handling
    """
    try:
        # Validate trajectory before sending
        if not self.validate_trajectory(trajectory_msg):
            self.get_logger().error('Invalid trajectory')
            return False

        # Send trajectory
        self.trajectory_publisher.publish(trajectory_msg)
        self.get_logger().info('Trajectory sent successfully')
        return True

    except Exception as e:
        self.get_logger().error(f'Error sending trajectory: {str(e)}')
        return False
```

### 2. State Monitoring

Monitor the robot's state continuously:

```python
def check_robot_state(self):
    """
    Check if robot is in a safe state for control
    """
    # Check if emergency stop is active
    if self.emergency_stop_active:
        return False

    # Check if joints are within safe limits
    for joint_name, pos in self.current_positions.items():
        limits = self.joint_limits.get(joint_name)
        if limits and (pos < limits['min'] or pos > limits['max']):
            return False

    return True
```

## Summary

In this chapter, we've learned how to:

1. Use ROS 2 Control to command robot joints
2. Implement position, velocity, and effort control modes
3. Create and execute multi-joint trajectories
4. Apply safety limits and handle control errors
5. Configure control systems using YAML files
6. Implement best practices for safe control

ROS 2 Control provides a robust framework for commanding humanoid robot joints. Understanding these concepts is crucial for implementing safe and effective motion control systems. In the next chapter, we'll explore balance control and safety limits in more detail.