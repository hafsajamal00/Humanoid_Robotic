#!/usr/bin/env python3

"""
ROS TCP Connector Example

This example demonstrates a complete ROS TCP connector that bridges communication
between ROS 2 and Unity, handling both sending and receiving of messages.
"""

import rclpy
from rclpy.node import Node
from std_msgs.msg import String, Bool, Float32, UInt8
from geometry_msgs.msg import Twist, Pose, Point
from sensor_msgs.msg import JointState, LaserScan, Imu, Image
from nav_msgs.msg import Odometry
from builtin_interfaces.msg import Time
import socket
import threading
import json
import struct
import asyncio
import time
from typing import Dict, Any


class RosTcpConnectorNode(Node):
    def __init__(self):
        super().__init__('ros_tcp_connector')

        # Unity connection parameters
        self.unity_ip = '127.0.0.1'
        self.unity_port = 10000
        self.socket = None
        self.connected = False
        self.client_socket = None

        # ROS publishers
        self.cmd_vel_publisher = self.create_publisher(
            Twist,
            '/cmd_vel',
            10
        )

        self.joint_command_publisher = self.create_publisher(
            JointState,
            '/joint_commands',
            10
        )

        self.emergency_stop_publisher = self.create_publisher(
            Bool,
            '/emergency_stop',
            10
        )

        self.behavior_command_publisher = self.create_publisher(
            String,
            '/behavior_command',
            10
        )

        # ROS subscribers
        self.joint_state_subscriber = self.create_subscription(
            JointState,
            '/joint_states',
            self.joint_state_callback,
            10
        )

        self.laser_scan_subscriber = self.create_subscription(
            LaserScan,
            '/scan',
            self.laser_scan_callback,
            10
        )

        self.imu_subscriber = self.create_subscription(
            Imu,
            '/imu/data',
            self.imu_callback,
            10
        )

        self.odom_subscriber = self.create_subscription(
            Odometry,
            '/odom',
            self.odom_callback,
            10
        )

        # Robot state variables
        self.joint_states = {}
        self.laser_data = {}
        self.imu_data = {}
        self.odom_data = {}

        # Start TCP server
        self.tcp_server_thread = threading.Thread(target=self.start_tcp_server, daemon=True)
        self.tcp_server_thread.start()

        # Timer for periodic updates
        self.update_timer = self.create_timer(0.1, self.periodic_updates)

        self.get_logger().info('ROS TCP Connector initialized and waiting for Unity connection')

    def start_tcp_server(self):
        """
        Start TCP server to accept connections from Unity
        """
        try:
            server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            server_socket.bind((self.unity_ip, self.unity_port))
            server_socket.listen(1)

            self.get_logger().info(f'TCP Server listening on {self.unity_ip}:{self.unity_port}')

            while rclpy.ok():
                try:
                    # Accept connection from Unity
                    self.client_socket, address = server_socket.accept()
                    self.connected = True
                    self.get_logger().info(f'Unity connected from {address}')

                    # Start handling messages from Unity
                    self.handle_client_messages()

                except Exception as e:
                    self.get_logger().error(f'Error accepting connection: {e}')
                    self.connected = False

        except Exception as e:
            self.get_logger().error(f'TCP Server error: {e}')

    def handle_client_messages(self):
        """
        Handle incoming messages from Unity client
        """
        while self.connected and rclpy.ok():
            try:
                # Receive message length
                length_data = self.client_socket.recv(4)
                if not length_data:
                    break

                message_length = struct.unpack('!I', length_data)[0]

                # Receive message data
                message_data = self.client_socket.recv(message_length)
                if not message_data:
                    break

                # Parse JSON message
                message = json.loads(message_data.decode('utf-8'))

                # Process the message
                self.process_unity_message(message)

            except Exception as e:
                self.get_logger().error(f'Error handling client message: {e}')
                self.connected = False
                break

    def process_unity_message(self, message: Dict[str, Any]):
        """
        Process incoming messages from Unity
        """
        msg_type = message.get('type', '')

        if msg_type == 'robot_command':
            self.handle_robot_command(message)
        elif msg_type == 'joint_command':
            self.handle_joint_command(message)
        elif msg_type == 'emergency_stop':
            self.handle_emergency_stop(message)
        elif msg_type == 'behavior_request':
            self.handle_behavior_request(message)
        elif msg_type == 'subscribe_to_topic':
            self.handle_subscribe_request(message)
        elif msg_type == 'unsubscribe_from_topic':
            self.handle_unsubscribe_request(message)
        else:
            self.get_logger().warn(f'Unknown message type from Unity: {msg_type}')

    def handle_robot_command(self, message: Dict[str, Any]):
        """
        Handle robot movement commands from Unity
        """
        cmd_type = message.get('command', '')

        if cmd_type == 'move':
            linear_x = message.get('linear_x', 0.0)
            linear_y = message.get('linear_y', 0.0)
            linear_z = message.get('linear_z', 0.0)
            angular_x = message.get('angular_x', 0.0)
            angular_y = message.get('angular_y', 0.0)
            angular_z = message.get('angular_z', 0.0)

            twist_msg = Twist()
            twist_msg.linear.x = linear_x
            twist_msg.linear.y = linear_y
            twist_msg.linear.z = linear_z
            twist_msg.angular.x = angular_x
            twist_msg.angular.y = angular_y
            twist_msg.angular.z = angular_z

            self.cmd_vel_publisher.publish(twist_msg)
            self.get_logger().info(f'Published movement command: {twist_msg}')

    def handle_joint_command(self, message: Dict[str, Any]):
        """
        Handle joint commands from Unity
        """
        joint_names = message.get('joint_names', [])
        positions = message.get('positions', [])
        velocities = message.get('velocities', [])
        efforts = message.get('efforts', [])

        if len(joint_names) != len(positions):
            self.get_logger().error('Mismatch between joint names and positions')
            return

        joint_state_msg = JointState()
        joint_state_msg.name = joint_names
        joint_state_msg.position = [float(p) for p in positions]

        if len(velocities) == len(positions):
            joint_state_msg.velocity = [float(v) for v in velocities]
        if len(efforts) == len(positions):
            joint_state_msg.effort = [float(e) for e in efforts]

        # Add timestamp
        joint_state_msg.header.stamp = self.get_clock().now().to_msg()

        self.joint_command_publisher.publish(joint_state_msg)
        self.get_logger().info(f'Published joint command for {len(joint_names)} joints')

    def handle_emergency_stop(self, message: Dict[str, Any]):
        """
        Handle emergency stop from Unity
        """
        activate = message.get('activate', False)

        stop_msg = Bool()
        stop_msg.data = activate
        self.emergency_stop_publisher.publish(stop_msg)

        status = "ACTIVATED" if activate else "DEACTIVATED"
        self.get_logger().info(f'Emergency stop {status}')

    def handle_behavior_request(self, message: Dict[str, Any]):
        """
        Handle behavior requests from Unity
        """
        behavior = message.get('behavior', '')
        params = message.get('params', {})

        cmd_msg = String()
        cmd_msg.data = f'{behavior}:{json.dumps(params)}'
        self.behavior_command_publisher.publish(cmd_msg)

        self.get_logger().info(f'Behavior request: {behavior} with params: {params}')

    def handle_subscribe_request(self, message: Dict[str, Any]):
        """
        Handle subscription requests from Unity
        """
        topic = message.get('topic', '')
        self.get_logger().info(f'Unity requested subscription to: {topic}')
        # In a real implementation, you'd register to forward this topic's data to Unity

    def handle_unsubscribe_request(self, message: Dict[str, Any]):
        """
        Handle unsubscribe requests from Unity
        """
        topic = message.get('topic', '')
        self.get_logger().info(f'Unity requested unsubscription from: {topic}')

    def joint_state_callback(self, msg: JointState):
        """
        Handle joint state updates from ROS
        """
        # Update internal state
        for i, name in enumerate(msg.name):
            if i < len(msg.position):
                self.joint_states[name] = {
                    'position': msg.position[i],
                    'velocity': msg.velocity[i] if i < len(msg.velocity) else 0.0,
                    'effort': msg.effort[i] if i < len(msg.effort) else 0.0
                }

        # Send to Unity if connected
        if self.connected:
            joint_data = {
                'type': 'joint_states',
                'timestamp': self.get_clock().now().seconds_nanoseconds(),
                'data': self.joint_states
            }
            self.send_to_unity(joint_data)

    def laser_scan_callback(self, msg: LaserScan):
        """
        Handle laser scan updates from ROS
        """
        # Convert to dictionary format
        self.laser_data = {
            'ranges': [r if r != float('inf') else 10.0 for r in msg.ranges],
            'intensities': list(msg.intensities),
            'angle_min': msg.angle_min,
            'angle_max': msg.angle_max,
            'angle_increment': msg.angle_increment,
            'time_increment': msg.time_increment,
            'scan_time': msg.scan_time,
            'range_min': msg.range_min,
            'range_max': msg.range_max
        }

        # Send to Unity if connected
        if self.connected:
            laser_data = {
                'type': 'laser_scan',
                'timestamp': self.get_clock().now().seconds_nanoseconds(),
                'data': self.laser_data
            }
            self.send_to_unity(laser_data)

    def imu_callback(self, msg: Imu):
        """
        Handle IMU updates from ROS
        """
        self.imu_data = {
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

        # Send to Unity if connected
        if self.connected:
            imu_data = {
                'type': 'imu_data',
                'timestamp': self.get_clock().now().seconds_nanoseconds(),
                'data': self.imu_data
            }
            self.send_to_unity(imu_data)

    def odom_callback(self, msg: Odometry):
        """
        Handle odometry updates from ROS
        """
        self.odom_data = {
            'pose': {
                'position': {
                    'x': msg.pose.pose.position.x,
                    'y': msg.pose.pose.position.y,
                    'z': msg.pose.pose.position.z
                },
                'orientation': {
                    'x': msg.pose.pose.orientation.x,
                    'y': msg.pose.pose.orientation.y,
                    'z': msg.pose.pose.orientation.z,
                    'w': msg.pose.pose.orientation.w
                }
            },
            'twist': {
                'linear': {
                    'x': msg.twist.twist.linear.x,
                    'y': msg.twist.twist.linear.y,
                    'z': msg.twist.twist.linear.z
                },
                'angular': {
                    'x': msg.twist.twist.angular.x,
                    'y': msg.twist.twist.angular.y,
                    'z': msg.twist.twist.angular.z
                }
            }
        }

        # Send to Unity if connected
        if self.connected:
            odom_data = {
                'type': 'odometry_data',
                'timestamp': self.get_clock().now().seconds_nanoseconds(),
                'data': self.odom_data
            }
            self.send_to_unity(odom_data)

    def send_to_unity(self, data: Dict[str, Any]):
        """
        Send data to Unity client
        """
        if not self.connected or not self.client_socket:
            return

        try:
            # Serialize data to JSON
            json_data = json.dumps(data).encode('utf-8')

            # Send length first, then data
            length = struct.pack('!I', len(json_data))
            self.client_socket.send(length)
            self.client_socket.send(json_data)

        except Exception as e:
            self.get_logger().error(f'Error sending data to Unity: {e}')
            self.connected = False
            # Close the socket to allow reconnection
            try:
                self.client_socket.close()
            except:
                pass
            self.client_socket = None

    def periodic_updates(self):
        """
        Periodic updates to Unity
        """
        if self.connected:
            # Send connection heartbeat
            heartbeat_data = {
                'type': 'heartbeat',
                'timestamp': self.get_clock().now().seconds_nanoseconds(),
                'connected': True
            }
            self.send_to_unity(heartbeat_data)


def main(args=None):
    rclpy.init(args=args)
    tcp_connector = RosTcpConnectorNode()

    try:
        rclpy.spin(tcp_connector)
    except KeyboardInterrupt:
        tcp_connector.get_logger().info('Shutting down ROS TCP Connector...')
    finally:
        tcp_connector.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()