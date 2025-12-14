#!/usr/bin/env python3

"""
Basic Gazebo Setup Example for ROS 2

This example demonstrates how to connect to Gazebo and configure basic physics parameters using ROS 2.
"""

import rclpy
from rclpy.node import Node
from gazebo_msgs.srv import SetPhysicsProperties
from gazebo_msgs.msg import ODEPhysics
from geometry_msgs.msg import Vector3


class GazeboSetupNode(Node):
    def __init__(self):
        super().__init__('gazebo_setup_node')

        # Create service client to set physics properties
        self.physics_client = self.create_client(
            SetPhysicsProperties,
            '/set_physics_properties'
        )

        while not self.physics_client.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('Waiting for physics properties service...')

        self.get_logger().info('Gazebo setup node initialized')

    def configure_physics(self):
        """
        Configure basic physics properties for humanoid simulation
        """
        request = SetPhysicsProperties.Request()

        # Set gravity (Earth-like)
        request.gravity = Vector3()
        request.gravity.x = 0.0
        request.gravity.y = 0.0
        request.gravity.z = -9.81

        # Configure ODE physics engine parameters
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

        # Call the service
        future = self.physics_client.call_async(request)

        # Wait for response
        while not future.done():
            rclpy.spin_once(self, timeout_sec=0.1)

        response = future.result()
        if response.success:
            self.get_logger().info('Successfully configured Gazebo physics properties')
        else:
            self.get_logger().error(f'Failed to configure physics: {response.status_message}')

        return response.success


def main(args=None):
    rclpy.init(args=args)
    gazebo_setup = GazeboSetupNode()

    # Configure physics properties
    success = gazebo_setup.configure_physics()

    if success:
        gazebo_setup.get_logger().info('Gazebo setup completed successfully')
    else:
        gazebo_setup.get_logger().error('Gazebo setup failed')

    # Keep node alive briefly to allow for any remaining callbacks
    try:
        rclpy.spin_once(gazebo_setup, timeout_sec=1)
    except KeyboardInterrupt:
        pass
    finally:
        gazebo_setup.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()