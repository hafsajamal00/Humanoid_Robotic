"""
Action Sequence Generator for VLA System

This component generates sequences of ROS 2 actions based on high-level
commands processed by the cognitive planner.
"""

import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from geometry_msgs.msg import PoseStamped
from typing import List, Dict, Any, Optional
import json


class ActionSequenceGenerator(Node):
    def __init__(self):
        super().__init__('action_sequence_generator')
        
        # Subscriber for high-level plans from cognitive planner
        self.plan_subscription = self.create_subscription(
            String,
            'high_level_plan',  # This would come from cognitive planner
            self.plan_callback,
            10
        )
        
        # Publisher for action sequences
        self.sequence_publisher = self.create_publisher(
            String,  # In a real system, this would be a custom message type
            'action_sequence',
            10
        )
        
        # Publisher for navigation goals (for the MVP)
        self.nav_goal_publisher = self.create_publisher(
            PoseStamped,
            'navigation_goal',
            10
        )
        
        self.get_logger().info("Action Sequence Generator initialized")

    def plan_callback(self, msg: String):
        """
        Callback function for high-level plans.
        
        Args:
            msg: Message containing the high-level plan
        """
        self.get_logger().info(f"Received high-level plan: {msg.data}")
        
        try:
            plan_data = json.loads(msg.data)
            
            # Generate action sequence based on the plan
            action_sequence = self.generate_action_sequence(plan_data)
            
            if action_sequence:
                # For now, we'll publish navigation goals directly
                # In a full implementation, we'd publish the complete sequence
                self.publish_navigation_goal(action_sequence)
                
                # Publish the full sequence (for future implementation)
                sequence_msg = String()
                sequence_msg.data = json.dumps(action_sequence)
                self.sequence_publisher.publish(sequence_msg)
                
                self.get_logger().info("Published action sequence")
            else:
                self.get_logger().error("Could not generate action sequence")
                
        except json.JSONDecodeError:
            self.get_logger().error(f"Could not decode plan JSON: {msg.data}")
        except Exception as e:
            self.get_logger().error(f"Error processing plan: {e}")

    def generate_action_sequence(self, plan_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Generate a sequence of actions based on the high-level plan.
        
        Args:
            plan_data: Dictionary containing the high-level plan
            
        Returns:
            Dictionary containing the action sequence or None if generation failed
        """
        action_type = plan_data.get('action_type', 'UNKNOWN')
        
        if action_type == 'NAVIGATE':
            # For navigation, create a simple action sequence
            sequence = {
                'actions': [
                    {
                        'type': 'navigation',
                        'target': plan_data.get('target', {}),
                        'parameters': plan_data.get('parameters', {})
                    }
                ]
            }
            return sequence
        elif action_type in ['DETECT', 'MANIPULATE']:
            # For detection/manipulation, we might have a more complex sequence
            # For MVP, we'll just navigate to the relevant location
            sequence = {
                'actions': [
                    {
                        'type': 'navigation',
                        'target': plan_data.get('target', {}),
                        'parameters': plan_data.get('parameters', {})
                    }
                ]
            }
            return sequence
        elif action_type == 'COMPOSITE':
            # Complex multi-step task
            # For MVP, just navigate to main target
            sequence = {
                'actions': [
                    {
                        'type': 'navigation',
                        'target': plan_data.get('target', {}),
                        'parameters': plan_data.get('parameters', {})
                    }
                ]
            }
            return sequence
        else:
            self.get_logger().warn(f"Unknown action type: {action_type}")
            return None

    def publish_navigation_goal(self, action_sequence: Dict[str, Any]):
        """
        Publish navigation goals from the action sequence.
        
        Args:
            action_sequence: Dictionary containing the action sequence
        """
        for action in action_sequence.get('actions', []):
            if action.get('type') == 'navigation':
                target = action.get('target', {})
                coords = target.get('coordinates')
                
                if coords and len(coords) >= 2:
                    x, y = coords[0], coords[1]
                    z = coords[2] if len(coords) > 2 else 0.0
                    
                    # Create a PoseStamped message with the target
                    target_pose = PoseStamped()
                    target_pose.header.frame_id = "map"
                    target_pose.header.stamp = self.get_clock().now().to_msg()
                    target_pose.pose.position.x = x
                    target_pose.pose.position.y = y
                    target_pose.pose.position.z = z
                    
                    # Set a simple orientation (facing forward)
                    target_pose.pose.orientation.w = 1.0
                    
                    # Publish the navigation goal
                    self.nav_goal_publisher.publish(target_pose)
                    self.get_logger().info(f"Published navigation goal: ({x}, {y}, {z})")


def main(args=None):
    rclpy.init(args=args)
    
    action_sequence_generator = ActionSequenceGenerator()
    
    try:
        rclpy.spin(action_sequence_generator)
    except KeyboardInterrupt:
        pass
    finally:
        action_sequence_generator.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()