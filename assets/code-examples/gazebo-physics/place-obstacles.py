#!/usr/bin/env python3

"""
Obstacle Placement Example

This example demonstrates how to programmatically place obstacles in the Gazebo environment.
"""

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
        cube_sdf = f'''<?xml version="1.0" ?>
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
</sdf>'''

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