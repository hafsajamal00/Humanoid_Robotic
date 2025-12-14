"""
Cognitive Planner Service for VLA System

This service uses LLMs to interpret natural language commands and generate
action sequences for the robot to execute.
"""

from openai import OpenAI
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from geometry_msgs.msg import PoseStamped
from typing import Optional, Dict, Any
import json


class CognitivePlanner(Node):
    def __init__(self, api_key: Optional[str] = None):
        super().__init__('cognitive_planner')
        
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
                    "No OpenAI API key found. Cognitive planner will not function properly."
                )
        
        # Publisher and subscriber
        self.command_subscription = self.create_subscription(
            String,
            'processed_command',
            self.command_callback,
            10
        )
        
        # Publishers for different action types
        self.nav_goal_publisher = self.create_publisher(
            PoseStamped,
            'navigation_goal',
            10
        )
        
        self.feedback_publisher = self.create_publisher(
            String,
            'planner_feedback',
            10
        )
        
        self.get_logger().info("Cognitive Planner initialized")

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
            
            # Plan actions based on the command
            action_plan = self.plan_actions(command_data)
            
            if action_plan:
                self.execute_plan(action_plan, command_data)
            else:
                self.get_logger().error("Could not generate action plan")
                
        except json.JSONDecodeError:
            self.get_logger().error(f"Could not decode command JSON: {msg.data}")
        except Exception as e:
            self.get_logger().error(f"Error processing command: {e}")

    def plan_actions(self, command_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Use LLM to generate an action plan based on the command.
        
        Args:
            command_data: Dictionary containing the processed command
            
        Returns:
            Dictionary containing the action plan or None if planning failed
        """
        if not self.client:
            self.get_logger().error("No OpenAI client available for cognitive planning")
            return None
        
        raw_text = command_data.get('raw_text', '')
        cleaned_text = command_data.get('cleaned_text', '')
        command_type = command_data.get('command_type', 'UNKNOWN')
        
        # Create a prompt for the LLM to generate an action plan
        prompt = f"""
        You are a cognitive planning AI for a robotics system. 
        Based on the user's natural language command, generate an appropriate action plan.
        
        The environment is a 10x10 space centered at (0,0), with boundaries from (-5,-5) to (5,5).
        Known objects in the environment:
        - red_box: (-2, -2)
        - blue_cylinder: (3, 3)
        
        User command: "{cleaned_text}"
        Command type: {command_type}
        
        Respond with a JSON object containing the action plan in the following format:
        {{
            "action_type": "NAVIGATE|DETECT|MANIPULATE|COMPOSITE",
            "target": {{
                "type": "object|coordinates|description",
                "name": "object_name|N/A",
                "coordinates": [x, y, z]  // Include if applicable
            }},
            "parameters": {{...}} // Additional parameters as needed
        }}
        
        For navigation commands, include specific coordinates in the target.
        For detection/manipulation, identify the object to interact with.
        """
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a cognitive planning AI. Respond with a JSON action plan."},
                    {"role": "user", "content": prompt}
                ],
                response_format={"type": "json_object"},
                max_tokens=200,
                temperature=0.1
            )
            
            # Extract the action plan from the response
            plan_str = response.choices[0].message.content.strip()
            
            # Parse the JSON response
            action_plan = json.loads(plan_str)
            return action_plan
                
        except Exception as e:
            self.get_logger().error(f"Error with LLM cognitive planning: {e}")
            return None

    def execute_plan(self, action_plan: Dict[str, Any], command_data: Dict[str, Any]):
        """
        Execute the generated action plan.
        
        Args:
            action_plan: Dictionary containing the action plan
            command_data: Original command data for context
        """
        action_type = action_plan.get('action_type', 'UNKNOWN')
        
        # Provide feedback about the plan
        feedback_msg = String()
        feedback_msg.data = f"Executing {action_type} command: {command_data.get('cleaned_text', 'N/A')}"
        self.feedback_publisher.publish(feedback_msg)
        
        if action_type == 'NAVIGATE':
            # Execute navigation plan
            self.execute_navigation_plan(action_plan)
        elif action_type in ['DETECT', 'MANIPULATE', 'COMPOSITE']:
            # For other action types, we might need different handlers
            # For now, we'll treat them as navigation to a relevant location
            self.get_logger().info(f"Processing {action_type} action: {action_plan}")
        else:
            self.get_logger().warn(f"Unknown action type: {action_type}")

    def execute_navigation_plan(self, action_plan: Dict[str, Any]):
        """
        Execute a navigation plan.
        
        Args:
            action_plan: Dictionary containing the navigation plan
        """
        target = action_plan.get('target', {})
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
        else:
            self.get_logger().error(f"Invalid coordinates in navigation plan: {coords}")


def main(args=None):
    rclpy.init(args=args)
    
    # Get API key from environment or parameter
    import os
    api_key = os.getenv('OPENAI_API_KEY')
    
    cognitive_planner = CognitivePlanner(api_key=api_key)
    
    try:
        rclpy.spin(cognitive_planner)
    except KeyboardInterrupt:
        pass
    finally:
        cognitive_planner.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()