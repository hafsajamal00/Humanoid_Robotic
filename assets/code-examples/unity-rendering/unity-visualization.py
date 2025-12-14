#!/usr/bin/env python3

"""
Unity Visualization Example

This example demonstrates how to create a bridge between ROS 2 and Unity for visualization purposes.
"""

import rclpy
from rclpy.node import Node
from std_msgs.msg import String, Float32, Bool
from sensor_msgs.msg import JointState, LaserScan, Imu
from geometry_msgs.msg import Twist, Pose
from builtin_interfaces.msg import Time
import socket
import threading
import json
import struct
import math


class UnityVisualizationBridge(Node):
    def __init__(self):
        super().__init__('unity_visualization_bridge')

        # ROS publishers for Unity visualization
        self.unity_status_publisher = self.create_publisher(
            String,
            'unity/status',
            10
        )

        # ROS subscribers for robot data
        self.joint_state_subscriber = self.create_subscription(
            JointState,
            '/joint_states',
            self.joint_state_callback,
            10
        )

        self.laser_subscriber = self.create_subscription(
            LaserScan,
            '/scan',
            self.laser_callback,
            10
        )

        self.imu_subscriber = self.create_subscription(
            Imu,
            '/imu/data',
            self.imu_callback,
            10
        )

        self.odom_subscriber = self.create_subscription(
            Pose,
            '/robot_pose',
            self.pose_callback,
            10
        )

        # Unity connection parameters
        self.unity_ip = '127.0.0.1'
        self.unity_port = 5005
        self.socket = None
        self.connected = False

        # Robot state variables
        self.current_joint_states = {}
        self.current_laser_data = None
        self.current_imu_data = None
        self.current_pose = None

        # Start Unity connection thread
        self.connection_thread = threading.Thread(target=self.connect_to_unity, daemon=True)
        self.connection_thread.start()

        # Timer for periodic status updates
        self.status_timer = self.create_timer(1.0, self.publish_status)

        self.get_logger().info('Unity visualization bridge initialized')

    def connect_to_unity(self):
        """
        Establish connection to Unity
        """
        while rclpy.ok():
            try:
                self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                self.socket.connect((self.unity_ip, self.unity_port))
                self.connected = True
                self.get_logger().info(f'Connected to Unity at {self.unity_ip}:{self.unity_port}')

                # Send initial connection message
                self.send_to_unity({
                    'type': 'connection_established',
                    'timestamp': self.get_clock().now().seconds_nanoseconds()
                })

                # Start listening for Unity messages
                self.listen_to_unity()

            except ConnectionRefusedError:
                self.get_logger().warn(f'Could not connect to Unity at {self.unity_ip}:{self.unity_port}')
                self.connected = False

            except Exception as e:
                self.get_logger().error(f'Connection error: {e}')
                self.connected = False

            # Retry connection every 5 seconds
            self.get_logger().info('Retrying Unity connection in 5 seconds...')
            import time
            time.sleep(5)

    def listen_to_unity(self):
        """
        Listen for messages from Unity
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

                # Process message based on type
                self.process_unity_message(message)

            except Exception as e:
                self.get_logger().error(f'Error receiving message from Unity: {e}')
                self.connected = False
                break

    def process_unity_message(self, message):
        """
        Process incoming messages from Unity
        """
        msg_type = message.get('type', '')

        if msg_type == 'request_robot_state':
            # Send current robot state to Unity
            self.send_robot_state_to_unity()
        elif msg_type == 'visualization_command':
            # Process visualization commands from Unity
            self.handle_visualization_command(message)
        else:
            self.get_logger().warn(f'Unknown message type from Unity: {msg_type}')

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

    def joint_state_callback(self, msg):
        """
        Handle joint state updates and send to Unity
        """
        # Update internal joint state
        for i, name in enumerate(msg.name):
            if i < len(msg.position):
                self.current_joint_states[name] = {
                    'position': msg.position[i],
                    'velocity': msg.velocity[i] if i < len(msg.velocity) else 0.0,
                    'effort': msg.effort[i] if i < len(msg.effort) else 0.0
                }

        # Send joint states to Unity if connected
        if self.connected:
            joint_data = {
                'type': 'joint_states',
                'timestamp': self.get_clock().now().seconds_nanoseconds(),
                'states': self.current_joint_states
            }
            self.send_to_unity(joint_data)

    def laser_callback(self, msg):
        """
        Handle laser scan updates and send to Unity
        """
        self.current_laser_data = {
            'ranges': [r if r != float('inf') else 10.0 for r in msg.ranges],
            'angle_min': msg.angle_min,
            'angle_max': msg.angle_max,
            'angle_increment': msg.angle_increment,
            'time_increment': msg.time_increment,
            'scan_time': msg.scan_time,
            'range_min': msg.range_min,
            'range_max': msg.range_max
        }

        # Send laser data to Unity if connected
        if self.connected:
            laser_data = {
                'type': 'laser_scan',
                'timestamp': self.get_clock().now().seconds_nanoseconds(),
                'data': self.current_laser_data
            }
            self.send_to_unity(laser_data)

    def imu_callback(self, msg):
        """
        Handle IMU updates and send to Unity
        """
        self.current_imu_data = {
            'orientation': {
                'x': msg.orientation.x,
                'y': msg.orientation.y,
                'z': msg.orientation.z,
                'w': msg.orientation.w
            },
            'angular_velocity': {
                'x': msg.angular_velocity.x,
                'y': msg.angular_velocity.y,
                'z': msg.angular_velocity.z
            },
            'linear_acceleration': {
                'x': msg.linear_acceleration.x,
                'y': msg.linear_acceleration.y,
                'z': msg.linear_acceleration.z
            }
        }

        # Send IMU data to Unity if connected
        if self.connected:
            imu_data = {
                'type': 'imu_data',
                'timestamp': self.get_clock().now().seconds_nanoseconds(),
                'data': self.current_imu_data
            }
            self.send_to_unity(imu_data)

    def pose_callback(self, msg):
        """
        Handle pose updates and send to Unity
        """
        self.current_pose = {
            'position': {
                'x': msg.position.x,
                'y': msg.position.y,
                'z': msg.position.z
            },
            'orientation': {
                'x': msg.orientation.x,
                'y': msg.orientation.y,
                'z': msg.orientation.z,
                'w': msg.orientation.w
            }
        }

        # Send pose data to Unity if connected
        if self.connected:
            pose_data = {
                'type': 'robot_pose',
                'timestamp': self.get_clock().now().seconds_nanoseconds(),
                'data': self.current_pose
            }
            self.send_to_unity(pose_data)

    def send_robot_state_to_unity(self):
        """
        Send complete robot state to Unity
        """
        if not self.connected:
            return

        robot_state = {
            'type': 'full_robot_state',
            'timestamp': self.get_clock().now().seconds_nanoseconds(),
            'joint_states': self.current_joint_states,
            'laser_data': self.current_laser_data,
            'imu_data': self.current_imu_data,
            'pose': self.current_pose
        }

        self.send_to_unity(robot_state)

    def handle_visualization_command(self, message):
        """
        Handle visualization commands from Unity
        """
        command = message.get('command', '')
        params = message.get('params', {})

        if command == 'change_robot_color':
            color = params.get('color', [1.0, 1.0, 1.0, 1.0])
            self.get_logger().info(f'Changing robot color to: {color}')
        elif command == 'highlight_joint':
            joint_name = params.get('joint_name', '')
            self.get_logger().info(f'Highlighting joint: {joint_name}')
        elif command == 'toggle_grid':
            visible = params.get('visible', True)
            self.get_logger().info(f'Setting grid visibility: {visible}')
        else:
            self.get_logger().warn(f'Unknown visualization command: {command}')

    def publish_status(self):
        """
        Periodically publish status to ROS
        """
        status_msg = String()
        status_msg.data = f'Unity connected: {self.connected}, Joint states: {len(self.current_joint_states)}'
        self.unity_status_publisher.publish(status_msg)


def main(args=None):
    rclpy.init(args=args)
    unity_bridge = UnityVisualizationBridge()

    try:
        rclpy.spin(unity_bridge)
    except KeyboardInterrupt:
        unity_bridge.get_logger().info('Shutting down Unity visualization bridge...')
    finally:
        unity_bridge.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()