#!/usr/bin/env python3

"""
Humanoid Robot Spawning Example

This example demonstrates how to spawn humanoid robot models into the Gazebo simulation.
"""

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