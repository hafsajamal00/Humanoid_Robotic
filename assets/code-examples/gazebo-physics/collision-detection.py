#!/usr/bin/env python3

"""
Collision Detection Example

This example demonstrates how to monitor and handle collisions in Gazebo for humanoid robots.
"""

import rclpy
from rclpy.node import Node
from gazebo_msgs.msg import ContactsState
from std_msgs.msg import Bool


class CollisionDetectionNode(Node):
    def __init__(self):
        super().__init__('collision_detection_node')

        # Subscribe to collision contacts
        self.contacts_subscriber = self.create_subscription(
            ContactsState,
            '/gazebo/collision_contacts',  # This topic may vary depending on your setup
            self.contacts_callback,
            10
        )

        # Publisher for collision status
        self.collision_publisher = self.create_publisher(
            Bool,
            '/collision_detected',
            10
        )

        # Variables to track collision state
        self.collision_detected = False
        self.collision_count = 0

        self.get_logger().info('Collision detection node initialized')

    def contacts_callback(self, msg):
        """
        Process collision contacts from Gazebo
        """
        # Check if there are any contacts
        if len(msg.states) > 0:
            # Collision detected
            self.collision_detected = True
            self.collision_count += 1

            # Log collision details
            for state in msg.states:
                self.get_logger().info(
                    f'Collision detected between {state.collision1_name} and {state.collision2_name}'
                )

                # Log contact points
                for contact in state.contact_positions:
                    self.get_logger().info(
                        f'Contact at: ({contact.x:.3f}, {contact.y:.3f}, {contact.z:.3f})'
                    )
        else:
            # No collisions
            self.collision_detected = False

        # Publish collision status
        collision_msg = Bool()
        collision_msg.data = self.collision_detected
        self.collision_publisher.publish(collision_msg)

        # Log summary
        if self.collision_detected:
            self.get_logger().info(f'Total collisions detected: {self.collision_count}')

    def get_collision_status(self):
        """
        Get the current collision status
        """
        return self.collision_detected


def main(args=None):
    rclpy.init(args=args)
    collision_node = CollisionDetectionNode()

    try:
        # Run for a certain period or until interrupted
        # In a real application, you would typically use this in a control loop
        rclpy.spin(collision_node)
    except KeyboardInterrupt:
        collision_node.get_logger().info('Collision detection node shutting down...')
    finally:
        collision_node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()