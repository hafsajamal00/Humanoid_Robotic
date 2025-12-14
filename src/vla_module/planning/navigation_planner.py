"""
LLM-Based Navigation Planner for VLA System

This component uses a Large Language Model to interpret natural language
commands and generate navigation plans for the robot.
"""

from openai import OpenAI
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from geometry_msgs.msg import PoseStamped
from typing import Optional, Dict, Any
import json


class NavigationPlanner(Node):
    def __init__(self, api_key: Optional[str] = None):
        super().__init__('navigation_planner')
        
        # Initialize OpenAI client
        if api_key:
            self.client = OpenAI(api_key=api_key)
        else:
            # Try to get API key from environment
            import os
            api_key = os.getenv('OPENAI_API_KEY')
            if api_key:
                self.client = OpenAI(api_key=api_key)
            else:
                self.client = None
                self.get_logger().error(
                    "No OpenAI API key found. Navigation planner will not function properly."
                )
        
        # Subscribe to processed commands
        self.command_subscription = self.create_subscription(
            String,
            'processed_command',
            self.command_callback,
            10
        )
        
        # Publisher for navigation goals
        self.goal_publisher = self.create_publisher(
            PoseStamped,
            'navigation_goal',
            10
        )
        
        self.get_logger().info("Navigation Planner initialized")

    def command_callback(self, msg: String):
        """
        Callback function for processed commands.
        
        Args:
            msg: Message containing the processed command JSON
        """
        self.get_logger().info(f"Received processed command: {msg.data}")
        
        try:
            # Parse the command JSON
            command_data = json.loads(msg.data)
            
            # Check if this is a navigation command
            if command_data.get('command_type') == 'NAVIGATE':
                # Plan navigation based on the command
                navigation_goal = self.plan_navigation(command_data)
                
                if navigation_goal:
                    # Publish the navigation goal
                    self.goal_publisher.publish(navigation_goal)
                    self.get_logger().info(f"Published navigation goal: {navigation_goal.pose.position}")
                else:
                    self.get_logger().error("Could not generate navigation plan")
            else:
                self.get_logger().info(f"Command is not a navigation command: {command_data.get('command_type')}")
                
        except json.JSONDecodeError:
            self.get_logger().error(f"Could not decode command JSON: {msg.data}")
        except Exception as e:
            self.get_logger().error(f"Error processing command: {e}")

    def plan_navigation(self, command_data: Dict[str, Any]) -> Optional[PoseStamped]:
        """
        Use LLM to interpret the command and generate a navigation plan.
        
        Args:
            command_data: Dictionary containing the processed command
            
        Returns:
            PoseStamped with the target position or None if planning failed
        """
        if not self.client:
            self.get_logger().error("No OpenAI client available for navigation planning")
            return None
        
        raw_text = command_data.get('raw_text', '')
        cleaned_text = command_data.get('cleaned_text', '')
        
        # Create a prompt for the LLM to interpret the navigation command
        prompt = f"""
        You are a navigation planning AI for a robotics system. 
        Based on the user's natural language command, determine the target coordinates in the environment.
        
        The environment is a 10x10 space centered at (0,0), with boundaries from (-5,-5) to (5,5).
        
        The user said: "{cleaned_text}"
        
        Identify target coordinates (x, y) in this space. If the command refers to an object in the environment, 
        use the known object positions:
        - red_box: (-2, -2)
        - blue_cylinder: (3, 3)
        
        Respond with only the coordinates in the format: "x,y"
        For example: "3.0,2.5"
        """
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a navigation planning AI. Respond with coordinates only in the format 'x,y'."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=20,
                temperature=0.1
            )
            
            # Extract the coordinates from the response
            coordinates_str = response.choices[0].message.content.strip()
            
            # Parse the coordinates
            coords = coordinates_str.split(',')
            if len(coords) == 2:
                x = float(coords[0].strip())
                y = float(coords[1].strip())
                
                # Create a PoseStamped message with the target
                target_pose = PoseStamped()
                target_pose.header.frame_id = "map"
                target_pose.header.stamp = self.get_clock().now().to_msg()
                target_pose.pose.position.x = x
                target_pose.pose.position.y = y
                target_pose.pose.position.z = 0.0  # Ground level
                
                # Set a simple orientation (facing forward)
                target_pose.pose.orientation.w = 1.0
                
                return target_pose
            else:
                self.get_logger().error(f"Could not parse coordinates from: {coordinates_str}")
                return None
                
        except Exception as e:
            self.get_logger().error(f"Error with LLM navigation planning: {e}")
            return None


def main(args=None):
    rclpy.init(args=args)
    
    # Get API key from environment or parameter
    import os
    api_key = os.getenv('OPENAI_API_KEY')
    
    navigation_planner = NavigationPlanner(api_key=api_key)
    
    try:
        rclpy.spin(navigation_planner)
    except KeyboardInterrupt:
        pass
    finally:
        navigation_planner.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()