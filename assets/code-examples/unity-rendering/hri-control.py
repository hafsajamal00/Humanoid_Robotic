#!/usr/bin/env python3

"""
Human-Robot Interaction Control Example

This example demonstrates how to implement HRI controls that can be triggered from Unity UI.
"""

import rclpy
from rclpy.node import Node
from std_msgs.msg import String, Bool, Float32
from geometry_msgs.msg import Twist, Pose
from sensor_msgs.msg import JointState
from builtin_interfaces.msg import Time
import socket
import threading
import json
import struct


class HRIControlNode(Node):
    def __init__(self):
        super().__init__('hri_control_node')

        # ROS publishers for robot control
        self.cmd_vel_publisher = self.create_publisher(
            Twist,
            'cmd_vel',
            10
        )

        self.emergency_stop_publisher = self.create_publisher(
            Bool,
            'emergency_stop',
            10
        )

        self.robot_command_publisher = self.create_publisher(
            String,
            'robot/command',
            10
        )

        # ROS subscribers for robot state
        self.robot_state_subscriber = self.create_subscription(
            String,
            'robot/state',
            self.robot_state_callback,
            10
        )

        # Unity connection parameters
        self.unity_ip = '127.0.0.1'
        self.unity_port = 5006  # Different port for HRI
        self.socket = None
        self.connected = False

        # Robot state
        self.robot_mode = "idle"  # idle, autonomous, manual, emergency
        self.is_autonomous = False
        self.speed_multiplier = 1.0

        # Start Unity connection thread
        self.connection_thread = threading.Thread(target=self.connect_to_unity, daemon=True)
        self.connection_thread.start()

        # Timer for periodic status updates
        self.status_timer = self.create_timer(0.5, self.publish_status)

        self.get_logger().info('HRI control node initialized')

    def connect_to_unity(self):
        """
        Establish connection to Unity for HRI
        """
        while rclpy.ok():
            try:
                self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                self.socket.connect((self.unity_ip, self.unity_port))
                self.connected = True
                self.get_logger().info(f'Connected to Unity HRI at {self.unity_ip}:{self.unity_port}')

                # Send initial connection message
                self.send_to_unity({
                    'type': 'hri_connection',
                    'robot_mode': self.robot_mode,
                    'timestamp': self.get_clock().now().seconds_nanoseconds()
                })

                # Start listening for HRI commands
                self.listen_to_hri_commands()

            except ConnectionRefusedError:
                self.get_logger().warn(f'Could not connect to Unity HRI at {self.unity_ip}:{self.unity_port}')
                self.connected = False

            except Exception as e:
                self.get_logger().error(f'HRI connection error: {e}')
                self.connected = False

            # Retry connection every 5 seconds
            self.get_logger().info('Retrying Unity HRI connection in 5 seconds...')
            import time
            time.sleep(5)

    def listen_to_hri_commands(self):
        """
        Listen for HRI commands from Unity
        """
        while self.connected and rclpy.ok():
            try:
                # Receive message length
                length_data = self.socket.recv(4)
                if not length_data:
                    break

                message_length = struct.unpack('!I', length_data)[0]

                # Receive message data
                message_data = self.socket.recv(message_length)
                if not message_data:
                    break

                # Parse JSON message
                message = json.loads(message_data.decode('utf-8'))

                # Process HRI command
                self.process_hri_command(message)

            except Exception as e:
                self.get_logger().error(f'Error receiving HRI command: {e}')
                self.connected = False
                break

    def process_hri_command(self, message):
        """
        Process incoming HRI commands from Unity
        """
        cmd_type = message.get('type', '')

        if cmd_type == 'movement_command':
            self.handle_movement_command(message)
        elif cmd_type == 'behavior_command':
            self.handle_behavior_command(message)
        elif cmd_type == 'safety_command':
            self.handle_safety_command(message)
        elif cmd_type == 'parameter_change':
            self.handle_parameter_change(message)
        else:
            self.get_logger().warn(f'Unknown HRI command type: {cmd_type}')

    def handle_movement_command(self, message):
        """
        Handle movement commands from Unity UI
        """
        cmd = message.get('command', 'stop')
        linear_vel = message.get('linear_velocity', 0.0)
        angular_vel = message.get('angular_velocity', 0.0)

        twist_msg = Twist()

        if cmd == 'move_forward':
            twist_msg.linear.x = linear_vel * self.speed_multiplier
        elif cmd == 'move_backward':
            twist_msg.linear.x = -linear_vel * self.speed_multiplier
        elif cmd == 'turn_left':
            twist_msg.angular.z = angular_vel * self.speed_multiplier
        elif cmd == 'turn_right':
            twist_msg.angular.z = -angular_vel * self.speed_multiplier
        elif cmd == 'move_up':
            twist_msg.linear.z = linear_vel * self.speed_multiplier
        elif cmd == 'move_down':
            twist_msg.linear.z = -linear_vel * self.speed_multiplier
        elif cmd == 'stop':
            twist_msg.linear.x = 0.0
            twist_msg.linear.y = 0.0
            twist_msg.linear.z = 0.0
            twist_msg.angular.x = 0.0
            twist_msg.angular.y = 0.0
            twist_msg.angular.z = 0.0
        else:
            self.get_logger().warn(f'Unknown movement command: {cmd}')
            return

        # Publish the movement command
        self.cmd_vel_publisher.publish(twist_msg)
        self.get_logger().info(f'Movement command: {cmd}, linear: {twist_msg.linear.x}, angular: {twist_msg.angular.z}')

    def handle_behavior_command(self, message):
        """
        Handle behavior commands from Unity UI
        """
        behavior = message.get('behavior', '')
        params = message.get('parameters', {})

        if behavior == 'go_home':
            self.go_home()
        elif behavior == 'patrol_area':
            self.patrol_area(params)
        elif behavior == 'follow_person':
            self.follow_person(params)
        elif behavior == 'dock_charger':
            self.dock_charger()
        elif behavior == 'inspect_object':
            self.inspect_object(params)
        else:
            self.get_logger().warn(f'Unknown behavior: {behavior}')
            return

        # Publish behavior command
        cmd_msg = String()
        cmd_msg.data = behavior
        self.robot_command_publisher.publish(cmd_msg)

    def handle_safety_command(self, message):
        """
        Handle safety-related commands from Unity UI
        """
        safety_cmd = message.get('command', '')
        params = message.get('parameters', {})

        if safety_cmd == 'emergency_stop':
            self.activate_emergency_stop()
        elif safety_cmd == 'release_emergency':
            self.release_emergency_stop()
        elif safety_cmd == 'enable_autonomous':
            self.enable_autonomous_mode()
        elif safety_cmd == 'disable_autonomous':
            self.disable_autonomous_mode()
        elif safety_cmd == 'request_manual_control':
            self.request_manual_control()
        else:
            self.get_logger().warn(f'Unknown safety command: {safety_cmd}')
            return

        # Update robot mode based on command
        if safety_cmd in ['emergency_stop', 'release_emergency']:
            self.update_robot_mode('emergency' if safety_cmd == 'emergency_stop' else 'idle')
        elif safety_cmd in ['enable_autonomous', 'disable_autonomous']:
            self.is_autonomous = (safety_cmd == 'enable_autonomous')
            self.update_robot_mode('autonomous' if self.is_autonomous else 'manual')

    def handle_parameter_change(self, message):
        """
        Handle parameter changes from Unity UI
        """
        param_name = message.get('parameter', '')
        param_value = message.get('value', 0.0)

        if param_name == 'speed_multiplier':
            self.speed_multiplier = max(0.1, min(2.0, param_value))  # Clamp between 0.1 and 2.0
            self.get_logger().info(f'Speed multiplier changed to: {self.speed_multiplier}')
        elif param_name == 'safety_radius':
            self.get_logger().info(f'Safety radius changed to: {param_value}')
        elif param_name == 'detection_threshold':
            self.get_logger().info(f'Detection threshold changed to: {param_value}')
        else:
            self.get_logger().warn(f'Unknown parameter: {param_name}')

    def go_home(self):
        """
        Send robot to home position
        """
        cmd_msg = String()
        cmd_msg.data = 'GO_HOME'
        self.robot_command_publisher.publish(cmd_msg)
        self.get_logger().info('Sending GO_HOME command')

    def patrol_area(self, params):
        """
        Start area patrol behavior
        """
        cmd_msg = String()
        cmd_msg.data = f'PATROL_AREA:{json.dumps(params)}'
        self.robot_command_publisher.publish(cmd_msg)
        self.get_logger().info(f'Starting patrol with params: {params}')

    def follow_person(self, params):
        """
        Start person following behavior
        """
        cmd_msg = String()
        cmd_msg.data = f'FOLLOW_PERSON:{json.dumps(params)}'
        self.robot_command_publisher.publish(cmd_msg)
        self.get_logger().info(f'Starting person follow with params: {params}')

    def dock_charger(self):
        """
        Start docking procedure
        """
        cmd_msg = String()
        cmd_msg.data = 'DOCK_CHARGER'
        self.robot_command_publisher.publish(cmd_msg)
        self.get_logger().info('Sending DOCK_CHARGER command')

    def inspect_object(self, params):
        """
        Start object inspection behavior
        """
        cmd_msg = String()
        cmd_msg.data = f'INSPECT_OBJECT:{json.dumps(params)}'
        self.robot_command_publisher.publish(cmd_msg)
        self.get_logger().info(f'Starting object inspection with params: {params}')

    def activate_emergency_stop(self):
        """
        Activate emergency stop
        """
        stop_msg = Bool()
        stop_msg.data = True
        self.emergency_stop_publisher.publish(stop_msg)
        self.get_logger().info('Emergency stop activated')

    def release_emergency_stop(self):
        """
        Release emergency stop
        """
        stop_msg = Bool()
        stop_msg.data = False
        self.emergency_stop_publisher.publish(stop_msg)
        self.get_logger().info('Emergency stop released')

    def enable_autonomous_mode(self):
        """
        Enable autonomous mode
        """
        self.is_autonomous = True
        self.update_robot_mode('autonomous')
        self.get_logger().info('Autonomous mode enabled')

    def disable_autonomous_mode(self):
        """
        Disable autonomous mode
        """
        self.is_autonomous = False
        self.update_robot_mode('manual')
        self.get_logger().info('Autonomous mode disabled')

    def request_manual_control(self):
        """
        Request manual control mode
        """
        self.update_robot_mode('manual')
        self.get_logger().info('Manual control requested')

    def update_robot_mode(self, new_mode):
        """
        Update robot operating mode
        """
        self.robot_mode = new_mode

        # Send mode update to Unity if connected
        if self.connected:
            mode_update = {
                'type': 'robot_mode_update',
                'mode': new_mode,
                'timestamp': self.get_clock().now().seconds_nanoseconds()
            }
            self.send_to_unity(mode_update)

    def robot_state_callback(self, msg):
        """
        Handle robot state updates
        """
        self.get_logger().info(f'Robot state updated: {msg.data}')

    def send_to_unity(self, data):
        """
        Send data to Unity
        """
        if not self.connected:
            return

        try:
            # Serialize data to JSON
            json_data = json.dumps(data).encode('utf-8')

            # Send length first, then data
            length = struct.pack('!I', len(json_data))
            self.socket.send(length)
            self.socket.send(json_data)
        except Exception as e:
            self.get_logger().error(f'Error sending data to Unity: {e}')
            self.connected = False

    def publish_status(self):
        """
        Periodically publish status to Unity
        """
        if self.connected:
            status_data = {
                'type': 'hri_status',
                'connected': self.connected,
                'robot_mode': self.robot_mode,
                'is_autonomous': self.is_autonomous,
                'speed_multiplier': self.speed_multiplier,
                'timestamp': self.get_clock().now().seconds_nanoseconds()
            }
            self.send_to_unity(status_data)


def main(args=None):
    rclpy.init(args=args)
    hri_node = HRIControlNode()

    try:
        rclpy.spin(hri_node)
    except KeyboardInterrupt:
        hri_node.get_logger().info('Shutting down HRI control node...')
    finally:
        hri_node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()