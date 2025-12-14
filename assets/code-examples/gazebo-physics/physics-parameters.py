#!/usr/bin/env python3

"""
Physics Parameters Configuration Example

This example demonstrates how to configure various physics parameters for humanoid robot simulation.
"""

import rclpy
from rclpy.node import Node
from gazebo_msgs.srv import SetPhysicsProperties, GetPhysicsProperties
from gazebo_msgs.msg import ODEPhysics
from geometry_msgs.msg import Vector3


class PhysicsParametersNode(Node):
    def __init__(self):
        super().__init__('physics_parameters_node')

        # Create service clients
        self.set_physics_client = self.create_client(
            SetPhysicsProperties,
            '/set_physics_properties'
        )

        self.get_physics_client = self.create_client(
            GetPhysicsProperties,
            '/get_physics_properties'
        )

        # Wait for services to be available
        while not self.set_physics_client.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('Waiting for set_physics_properties service...')

        while not self.get_physics_client.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('Waiting for get_physics_properties service...')

        self.get_logger().info('Physics parameters node initialized')

    def get_current_physics_properties(self):
        """
        Get current physics properties from Gazebo
        """
        request = GetPhysicsProperties.Request()
        future = self.get_physics_client.call_async(request)

        # Wait for response
        while not future.done():
            rclpy.spin_once(self, timeout_sec=0.1)

        response = future.result()
        if response.success:
            self.get_logger().info('Successfully retrieved physics properties')
            self.get_logger().info(f'Gravity: ({response.gravity.x}, {response.gravity.y}, {response.gravity.z})')
            self.get_logger().info(f'ODE: ERP={response.ode_config.erp}, CFM={response.ode_config.cfm}')
        else:
            self.get_logger().error(f'Failed to get physics properties: {response.status_message}')

        return response

    def set_custom_physics_properties(self, gravity_z=-9.81, erp=0.2, cfm=0.0):
        """
        Set custom physics properties for humanoid simulation
        """
        request = SetPhysicsProperties.Request()

        # Set gravity (adjust z component as needed)
        request.gravity = Vector3()
        request.gravity.x = 0.0
        request.gravity.y = 0.0
        request.gravity.z = gravity_z

        # Configure ODE physics engine with custom parameters
        request.ode_config = ODEPhysics()
        request.ode_config.auto_disable_bodies = False
        request.ode_config.sor_pgs_precon_iters = 0
        request.ode_config.sor_pgs_iters = 50
        request.ode_config.sor_pgs_w = 1.3
        request.ode_config.contact_surface_layer = 0.001
        request.ode_config.contact_max_correcting_vel = 100.0
        request.ode_config.cfm = cfm  # Constraint Force Mixing parameter
        request.ode_config.erp = erp  # Error Reduction Parameter
        request.ode_config.max_contacts = 20

        # Call the service
        future = self.set_physics_client.call_async(request)

        # Wait for response
        while not future.done():
            rclpy.spin_once(self, timeout_sec=0.1)

        response = future.result()
        if response.success:
            self.get_logger().info('Successfully set custom physics properties')
            self.get_logger().info(f'New gravity: (0, 0, {gravity_z})')
            self.get_logger().info(f'ERP: {erp}, CFM: {cfm}')
        else:
            self.get_logger().error(f'Failed to set physics properties: {response.status_message}')

        return response.success

    def configure_for_humanoid_simulation(self):
        """
        Configure physics parameters optimized for humanoid robot simulation
        """
        self.get_logger().info('Configuring physics for humanoid simulation...')

        # Set Earth-like gravity
        success = self.set_custom_physics_properties(
            gravity_z=-9.81,
            erp=0.2,  # Good balance between stability and responsiveness
            cfm=0.0   # Default constraint force mixing
        )

        if success:
            self.get_logger().info('Humanoid simulation physics configuration completed')
        else:
            self.get_logger().error('Failed to configure physics for humanoid simulation')

        return success


def main(args=None):
    rclpy.init(args=args)
    physics_node = PhysicsParametersNode()

    # Get current physics properties
    physics_node.get_current_physics_properties()

    # Configure for humanoid simulation
    success = physics_node.configure_for_humanoid_simulation()

    if success:
        physics_node.get_logger().info('Physics parameters configuration completed successfully')
    else:
        physics_node.get_logger().error('Physics parameters configuration failed')

    # Keep node alive briefly to allow for any remaining callbacks
    try:
        rclpy.spin_once(physics_node, timeout_sec=1)
    except KeyboardInterrupt:
        pass
    finally:
        physics_node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()