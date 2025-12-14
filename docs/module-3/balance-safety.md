---
sidebar_position: 4
---

# Balance & Safety Limits

## Overview

Maintaining balance and implementing safety limits are critical aspects of humanoid robotics. In this chapter, we'll explore the principles of humanoid balance control, methods for ensuring stability, and safety mechanisms that protect both the robot and its environment.

## Learning Outcomes

After completing this chapter, you will be able to:

- Understand the principles of humanoid balance and stability
- Implement balance control algorithms for humanoid robots
- Design and enforce safety limits for motion control
- Monitor and respond to balance disturbances
- Apply emergency stop procedures when needed

## Chapter Objectives

- Learn the physics of humanoid balance and stability
- Implement Zero Moment Point (ZMP) based balance control
- Design comprehensive safety systems for humanoid robots
- Create monitoring systems for balance and safety
- Implement emergency response procedures

## Principles of Humanoid Balance

### Center of Mass (CoM)

The Center of Mass is the point where the total mass of the robot can be considered to be concentrated. For humanoid robots:

- The CoM must remain within the support polygon to maintain balance
- The support polygon is defined by the feet in contact with the ground
- Dynamic balance requires CoM to be controlled during motion

### Support Polygon

The support polygon is the convex hull of all contact points with the ground:

- For double support (both feet on ground): The area between both feet
- For single support (one foot on ground): The area of the supporting foot
- For multi-contact (hands/feet): The area including all contact points

### Zero Moment Point (ZMP)

The Zero Moment Point is a concept used in bipedal locomotion to ensure dynamic stability:

- ZMP is the point where the net moment of the ground reaction force is zero
- For stability, ZMP must remain within the support polygon
- ZMP control is a common approach for humanoid balance

## Balance Control Algorithms

### Inverted Pendulum Model

The simplest model for humanoid balance treats the robot as an inverted pendulum:

```python
import rclpy
from rclpy.node import Node
import numpy as np

class InvertedPendulumController(Node):
    def __init__(self):
        super().__init__('inverted_pendulum_controller')

        # Robot parameters
        self.height = 0.8  # Height of CoM in meters
        self.gravity = 9.81  # Gravity constant
        self.pendulum_frequency = np.sqrt(self.gravity / self.height)

        # Balance control parameters
        self.com_x = 0.0  # Current CoM x position
        self.com_y = 0.0  # Current CoM y position
        self.zmp_x = 0.0  # Current ZMP x position
        self.zmp_y = 0.0  # Current ZMP y position

        # PID controller parameters
        self.kp = 10.0
        self.ki = 1.0
        self.kd = 5.0

        self.error_integral_x = 0.0
        self.error_integral_y = 0.0
        self.previous_error_x = 0.0
        self.previous_error_y = 0.0

        self.get_logger().info('Inverted Pendulum Controller initialized')

    def compute_balance_correction(self, current_com_x, current_com_y,
                                   target_com_x=0.0, target_com_y=0.0):
        """
        Compute balance correction using inverted pendulum model
        """
        # Calculate errors
        error_x = target_com_x - current_com_x
        error_y = target_com_y - current_com_y

        # Update integral terms
        self.error_integral_x += error_x * 0.02  # Assuming 50Hz control loop
        self.error_integral_y += error_y * 0.02

        # Calculate derivative terms
        derivative_x = (error_x - self.previous_error_x) / 0.02
        derivative_y = (error_y - self.previous_error_y) / 0.02

        # Store current errors for next iteration
        self.previous_error_x = error_x
        self.previous_error_y = error_y

        # PID control
        correction_x = (self.kp * error_x +
                       self.ki * self.error_integral_x +
                       self.kd * derivative_x)

        correction_y = (self.kp * error_y +
                       self.ki * self.error_integral_y +
                       self.kd * derivative_y)

        # Calculate target ZMP based on pendulum model
        target_zmp_x = current_com_x - correction_x / (self.pendulum_frequency ** 2)
        target_zmp_y = current_com_y - correction_y / (self.pendulum_frequency ** 2)

        return target_zmp_x, target_zmp_y

def main(args=None):
    rclpy.init(args=args)
    balance_controller = InvertedPendulumController()

    # Example usage would be integrated into a control loop
    # For demonstration, we'll just show the method
    com_x, com_y = 0.02, 0.01  # Current CoM slightly off target
    zmp_x, zmp_y = balance_controller.compute_balance_correction(com_x, com_y)

    print(f"Current CoM: ({com_x:.3f}, {com_y:.3f})")
    print(f"Target ZMP: ({zmp_x:.3f}, {zmp_y:.3f})")

    balance_controller.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
```

### Capture Point Algorithm

The Capture Point is the point where the robot should step to stop its motion:

```python
import rclpy
from rclpy.node import Node
import numpy as np

class CapturePointController(Node):
    def __init__(self):
        super().__init__('capture_point_controller')

        # Robot parameters
        self.com_height = 0.8  # Height of CoM in meters
        self.gravity = 9.81

        self.get_logger().info('Capture Point Controller initialized')

    def calculate_capture_point(self, com_pos, com_vel):
        """
        Calculate the capture point where the robot should step
        to stop its motion
        """
        # Calculate the time constant for the inverted pendulum
        omega = np.sqrt(self.gravity / self.com_height)

        # Capture point = CoM position + CoM velocity / omega
        capture_point_x = com_pos[0] + com_vel[0] / omega
        capture_point_y = com_pos[1] + com_vel[1] / omega

        return np.array([capture_point_x, capture_point_y])

    def should_step(self, current_support_polygon, capture_point, safety_margin=0.05):
        """
        Determine if the robot needs to step to maintain balance
        """
        # Check if capture point is outside the support polygon
        # with a safety margin
        if (abs(capture_point[0]) > 0.1 + safety_margin or
            abs(capture_point[1]) > 0.05 + safety_margin):
            return True
        return False

def main(args=None):
    rclpy.init(args=args)
    cp_controller = CapturePointController()

    # Example: Robot with CoM offset and velocity
    com_pos = np.array([0.05, 0.02])  # 5cm forward, 2cm left
    com_vel = np.array([0.1, -0.05])  # Moving forward and right

    capture_point = cp_controller.calculate_capture_point(com_pos, com_vel)
    should_step = cp_controller.should_step(None, capture_point)

    print(f"CoM position: {com_pos}")
    print(f"CoM velocity: {com_vel}")
    print(f"Capture point: {capture_point}")
    print(f"Should step: {should_step}")

    cp_controller.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Safety Limits Implementation

### Joint Safety Limits

```python
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
from trajectory_msgs.msg import JointTrajectory

class SafetyLimitsNode(Node):
    def __init__(self):
        super().__init__('safety_limits_node')

        # Subscribe to joint states
        self.joint_state_subscriber = self.create_subscription(
            JointState,
            '/joint_states',
            self.joint_state_callback,
            10
        )

        # Publisher for safe trajectories
        self.trajectory_publisher = self.create_publisher(
            JointTrajectory,
            '/safe_joint_trajectory',
            10
        )

        # Define safety limits for joints
        self.joint_limits = {
            'hip_joint': {'pos_min': -1.57, 'pos_max': 1.57,
                         'vel_max': 2.0, 'effort_max': 50.0},
            'knee_joint': {'pos_min': -2.36, 'pos_max': 0.0,
                          'vel_max': 2.0, 'effort_max': 60.0},
            'ankle_joint': {'pos_min': -0.52, 'pos_max': 0.52,
                           'vel_max': 3.0, 'effort_max': 30.0}
        }

        # Emergency stop state
        self.emergency_stop = False
        self.current_positions = {}
        self.current_velocities = {}
        self.current_efforts = {}

        # Timer for safety monitoring
        self.safety_timer = self.create_timer(0.01, self.safety_check)  # 100 Hz

        self.get_logger().info('Safety Limits Node initialized')

    def joint_state_callback(self, msg):
        """
        Update current joint states
        """
        for i, name in enumerate(msg.name):
            if i < len(msg.position):
                self.current_positions[name] = msg.position[i]
            if i < len(msg.velocity):
                self.current_velocities[name] = msg.velocity[i]
            if i < len(msg.effort):
                self.current_efforts[name] = msg.effort[i]

    def safety_check(self):
        """
        Perform safety checks on joint states
        """
        if self.emergency_stop:
            return

        for joint_name in self.current_positions.keys():
            if joint_name in self.joint_limits:
                limits = self.joint_limits[joint_name]

                # Check position limits
                pos = self.current_positions.get(joint_name, 0.0)
                if pos < limits['pos_min'] or pos > limits['pos_max']:
                    self.get_logger().error(f'Joint {joint_name} position limit exceeded: {pos:.3f}')
                    self.trigger_emergency_stop()

                # Check velocity limits
                vel = self.current_velocities.get(joint_name, 0.0)
                if abs(vel) > limits['vel_max']:
                    self.get_logger().error(f'Joint {joint_name} velocity limit exceeded: {vel:.3f}')
                    self.trigger_emergency_stop()

                # Check effort limits
                effort = self.current_efforts.get(joint_name, 0.0)
                if abs(effort) > limits['effort_max']:
                    self.get_logger().error(f'Joint {joint_name} effort limit exceeded: {effort:.3f}')
                    self.trigger_emergency_stop()

    def trigger_emergency_stop(self):
        """
        Trigger emergency stop and halt all motion
        """
        self.emergency_stop = True
        self.get_logger().fatal('EMERGENCY STOP TRIGGERED - Halting all motion')

        # Send zero commands to stop all joints
        self.send_zero_commands()

    def send_zero_commands(self):
        """
        Send zero commands to stop all joints
        """
        # Implementation would send zero-velocity or zero-position commands
        pass

    def is_safe_command(self, joint_names, positions, velocities=None, efforts=None):
        """
        Check if a command is safe to execute
        """
        if self.emergency_stop:
            return False

        for i, joint_name in enumerate(joint_names):
            if joint_name in self.joint_limits:
                limits = self.joint_limits[joint_name]

                # Check position
                if positions and i < len(positions):
                    pos = positions[i]
                    if pos < limits['pos_min'] or pos > limits['pos_max']:
                        return False

                # Check velocity
                if velocities and i < len(velocities):
                    vel = velocities[i]
                    if abs(vel) > limits['vel_max']:
                        return False

                # Check effort
                if efforts and i < len(efforts):
                    effort = efforts[i]
                    if abs(effort) > limits['effort_max']:
                        return False

        return True

def main(args=None):
    rclpy.init(args=args)
    safety_node = SafetyLimitsNode()

    try:
        rclpy.spin(safety_node)
    except KeyboardInterrupt:
        pass
    finally:
        safety_node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Balance Monitoring

### Center of Pressure (CoP) Monitoring

```python
import rclpy
from rclpy.node import Node
import numpy as np

class BalanceMonitor(Node):
    def __init__(self):
        super().__init__('balance_monitor')

        # Foot dimensions (for support polygon calculation)
        self.foot_length = 0.25  # meters
        self.foot_width = 0.12   # meters

        # Support polygon vertices (in foot frame)
        self.support_polygon_left = np.array([
            [-self.foot_length/2, -self.foot_width/2],  # back-left
            [-self.foot_length/2, self.foot_width/2],   # back-right
            [self.foot_length/2, self.foot_width/2],    # front-right
            [self.foot_length/2, -self.foot_width/2]    # front-left
        ])

        self.support_polygon_right = self.support_polygon_left.copy()

        # Current CoP (Center of Pressure) from force sensors
        self.current_cop_left = np.array([0.0, 0.0])
        self.current_cop_right = np.array([0.0, 0.0])

        # Current CoM (Center of Mass) estimate
        self.current_com = np.array([0.0, 0.0, 0.8])  # x, y, z

        # Timer for balance monitoring
        self.monitor_timer = self.create_timer(0.02, self.balance_check)  # 50 Hz

        self.get_logger().info('Balance Monitor initialized')

    def is_point_in_polygon(self, point, polygon):
        """
        Check if a point is inside a polygon using ray casting algorithm
        """
        x, y = point
        n = len(polygon)
        inside = False

        p1x, p1y = polygon[0]
        for i in range(1, n + 1):
            p2x, p2y = polygon[i % n]
            if y > min(p1y, p2y):
                if y <= max(p1y, p2y):
                    if x <= max(p1x, p2x):
                        if p1y != p2y:
                            xinters = (y - p1y) * (p2x - p1x) / (p2y - p1y) + p1x
                        if p1x == p2x or x <= xinters:
                            inside = not inside
            p1x, p1y = p2x, p2y

        return inside

    def balance_check(self):
        """
        Check robot balance status
        """
        # Determine which foot is supporting (simplified)
        # In reality, this would come from force sensors
        support_foot = 'left'  # Simplified assumption

        if support_foot == 'left':
            cop = self.current_cop_left
            support_poly = self.support_polygon_left
        else:
            cop = self.current_cop_right
            support_poly = self.support_polygon_right

        # Check if CoP is within support polygon
        cop_in_support = self.is_point_in_polygon(cop, support_poly)

        # Check if CoM projection is within support polygon
        com_projection = self.current_com[:2]  # x, y projection
        com_in_support = self.is_point_in_polygon(com_projection, support_poly)

        if not cop_in_support:
            self.get_logger().warn('CoP outside support polygon')

        if not com_in_support:
            self.get_logger().error('CoM projection outside support polygon - UNSTABLE!')

        # Calculate margin of stability
        if cop_in_support and com_in_support:
            # Calculate distance to polygon edges as stability margin
            stability_margin = self.calculate_stability_margin(com_projection, support_poly)
            self.get_logger().info(f'Stability margin: {stability_margin:.3f}m')

    def calculate_stability_margin(self, point, polygon):
        """
        Calculate the minimum distance from a point to polygon edges
        """
        min_distance = float('inf')

        for i in range(len(polygon)):
            p1 = polygon[i]
            p2 = polygon[(i + 1) % len(polygon)]

            # Calculate distance from point to edge
            distance = self.distance_point_to_line_segment(point, p1, p2)
            min_distance = min(min_distance, distance)

        return min_distance

    def distance_point_to_line_segment(self, point, line_start, line_end):
        """
        Calculate distance from a point to a line segment
        """
        # Vector from line_start to line_end
        line_vec = line_end - line_start
        point_vec = point - line_start

        line_len_sq = np.dot(line_vec, line_vec)

        if line_len_sq == 0:
            # Line segment is actually a point
            return np.linalg.norm(point - line_start)

        # Project point_vec onto line_vec
        t = max(0, min(1, np.dot(point_vec, line_vec) / line_len_sq))

        # Find closest point on line segment
        projection = line_start + t * line_vec

        # Return distance to closest point
        return np.linalg.norm(point - projection)

def main(args=None):
    rclpy.init(args=args)
    balance_monitor = BalanceMonitor()

    try:
        rclpy.spin(balance_monitor)
    except KeyboardInterrupt:
        pass
    finally:
        balance_monitor.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Emergency Procedures

### Emergency Stop System

```python
import rclpy
from rclpy.node import Node
from std_msgs.msg import Bool
from geometry_msgs.msg import Twist

class EmergencyStopNode(Node):
    def __init__(self):
        super().__init__('emergency_stop_node')

        # Publisher for emergency stop commands
        self.emergency_stop_publisher = self.create_publisher(
            Bool,
            '/emergency_stop',
            10
        )

        # Publisher to stop base motion
        self.cmd_vel_publisher = self.create_publisher(
            Twist,
            '/cmd_vel',
            10
        )

        # Subscriber for emergency stop requests
        self.emergency_stop_subscriber = self.create_subscription(
            Bool,
            '/request_emergency_stop',
            self.emergency_stop_callback,
            10
        )

        # Emergency stop state
        self.emergency_active = False
        self.previous_state = False

        # Timer for continuous monitoring
        self.monitor_timer = self.create_timer(0.01, self.monitor_system)

        self.get_logger().info('Emergency Stop System initialized')

    def emergency_stop_callback(self, msg):
        """
        Handle emergency stop requests
        """
        if msg.data and not self.emergency_active:
            self.activate_emergency_stop()
        elif not msg.data and self.emergency_active:
            self.deactivate_emergency_stop()

    def activate_emergency_stop(self):
        """
        Activate emergency stop
        """
        self.emergency_active = True
        self.get_logger().fatal('EMERGENCY STOP ACTIVATED')

        # Stop all motion
        self.stop_all_motion()

        # Publish emergency stop message
        stop_msg = Bool()
        stop_msg.data = True
        self.emergency_stop_publisher.publish(stop_msg)

    def deactivate_emergency_stop(self):
        """
        Deactivate emergency stop (with safety checks)
        """
        # In a real system, you'd want to perform safety checks here
        # before deactivating emergency stop
        self.emergency_active = False
        self.get_logger().info('Emergency stop deactivated')

    def stop_all_motion(self):
        """
        Stop all robot motion immediately
        """
        # Stop base motion
        stop_cmd = Twist()
        self.cmd_vel_publisher.publish(stop_cmd)

        # Additional stop commands would go here for arms, head, etc.

    def monitor_system(self):
        """
        Monitor system for emergency conditions
        """
        # Check for various emergency conditions
        # This is a simplified example
        if self.emergency_active:
            # Keep publishing stop commands while emergency is active
            self.stop_all_motion()

def main(args=None):
    rclpy.init(args=args)
    em_node = EmergencyStopNode()

    try:
        rclpy.spin(em_node)
    except KeyboardInterrupt:
        pass
    finally:
        em_node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Safety System Integration

### Comprehensive Safety Node

```python
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState, Imu
from geometry_msgs.msg import Vector3
import numpy as np

class ComprehensiveSafetyNode(Node):
    def __init__(self):
        super().__init__('comprehensive_safety_node')

        # Subscribe to multiple sensor sources
        self.joint_state_subscriber = self.create_subscription(
            JointState,
            '/joint_states',
            self.joint_state_callback,
            10
        )

        self.imu_subscriber = self.create_subscription(
            Imu,
            '/imu/data',
            self.imu_callback,
            10
        )

        # Safety parameters
        self.tilt_threshold = 0.5  # Radians (~28 degrees)
        self.angular_velocity_threshold = 2.0  # Rad/s
        self.safety_timeout = 1.0  # Seconds without valid data

        # State variables
        self.last_joint_update = self.get_clock().now()
        self.last_imu_update = self.get_clock().now()
        self.current_orientation = Vector3(x=0.0, y=0.0, z=0.0)
        self.current_angular_velocity = Vector3(x=0.0, y=0.0, z=0.0)
        self.emergency_stop = False

        # Timer for safety checks
        self.safety_timer = self.create_timer(0.02, self.safety_check)  # 50 Hz

        self.get_logger().info('Comprehensive Safety Node initialized')

    def joint_state_callback(self, msg):
        """
        Update joint state timestamp
        """
        self.last_joint_update = self.get_clock().now()

    def imu_callback(self, msg):
        """
        Process IMU data for orientation and angular velocity
        """
        self.last_imu_update = self.get_clock().now()

        # Extract orientation (simplified - converting quaternion to euler)
        # In a real implementation, you'd use proper quaternion-to-euler conversion
        self.current_orientation.x = msg.orientation.x
        self.current_orientation.y = msg.orientation.y
        self.current_orientation.z = msg.orientation.z

        # Angular velocity
        self.current_angular_velocity = msg.angular_velocity

    def safety_check(self):
        """
        Perform comprehensive safety checks
        """
        current_time = self.get_clock().now()

        # Check for data timeouts
        if (current_time - self.last_joint_update).nanoseconds / 1e9 > self.safety_timeout:
            self.get_logger().error('Joint state timeout - emergency stop')
            self.trigger_emergency_stop()
            return

        if (current_time - self.last_imu_update).nanoseconds / 1e9 > self.safety_timeout:
            self.get_logger().error('IMU timeout - emergency stop')
            self.trigger_emergency_stop()
            return

        # Check orientation limits
        tilt_magnitude = np.sqrt(
            self.current_orientation.x**2 +
            self.current_orientation.y**2
        )

        if tilt_magnitude > self.tilt_threshold:
            self.get_logger().error(f'Excessive tilt: {tilt_magnitude:.3f} rad')
            self.trigger_emergency_stop()
            return

        # Check angular velocity limits
        ang_vel_magnitude = np.sqrt(
            self.current_angular_velocity.x**2 +
            self.current_angular_velocity.y**2 +
            self.current_angular_velocity.z**2
        )

        if ang_vel_magnitude > self.angular_velocity_threshold:
            self.get_logger().error(f'Excessive angular velocity: {ang_vel_magnitude:.3f} rad/s')
            self.trigger_emergency_stop()
            return

        # If we passed all checks and were in emergency state, clear it
        if self.emergency_stop:
            self.get_logger().info('Safety conditions restored')
            self.emergency_stop = False

    def trigger_emergency_stop(self):
        """
        Trigger emergency stop
        """
        if not self.emergency_stop:
            self.emergency_stop = True
            self.get_logger().fatal('EMERGENCY STOP TRIGGERED')
            # In a real system, you would send stop commands to all controllers

def main(args=None):
    rclpy.init(args=args)
    safety_node = ComprehensiveSafetyNode()

    try:
        rclpy.spin(safety_node)
    except KeyboardInterrupt:
        pass
    finally:
        safety_node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Best Practices for Safety

### 1. Defense in Depth

Implement multiple layers of safety:

1. **Hardware limits**: Physical joint stops and current limits
2. **Firmware limits**: Low-level safety checks in motor controllers
3. **Software limits**: ROS 2 level safety checks
4. **Application limits**: High-level behavior safety

### 2. Graceful Degradation

Design systems to fail safely:

```python
def handle_sensor_failure(self, sensor_name):
    """
    Handle sensor failures gracefully
    """
    self.get_logger().warn(f'Sensor {sensor_name} failure detected')

    # Switch to safe mode based on remaining sensors
    if sensor_name == 'imu':
        # Use joint encoders to estimate orientation
        self.control_mode = 'encoder_based_balance'
    elif sensor_name == 'ft_sensors':
        # Use model-based force estimation
        self.control_mode = 'model_based_control'
```

### 3. Regular Safety Testing

Implement automated safety tests:

```python
def run_safety_tests(self):
    """
    Run automated safety tests
    """
    tests_passed = True

    # Test 1: Joint limit enforcement
    if not self.test_joint_limits():
        tests_passed = False

    # Test 2: Emergency stop response
    if not self.test_emergency_stop():
        tests_passed = False

    # Test 3: Balance recovery
    if not self.test_balance_recovery():
        tests_passed = False

    return tests_passed
```

## Summary

In this chapter, we've learned how to:

1. Understand the principles of humanoid balance and stability
2. Implement balance control algorithms like ZMP and Capture Point
3. Design comprehensive safety limits for joint control
4. Monitor robot balance using CoP and CoM calculations
5. Implement emergency stop procedures
6. Apply best practices for safe humanoid control

Balance and safety are fundamental to humanoid robotics. Proper implementation of these systems is essential for reliable and safe operation of humanoid robots. In the next chapter, we'll explore trajectory planning and execution for complex humanoid movements.