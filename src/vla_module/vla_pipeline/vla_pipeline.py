#!/usr/bin/env python3

"""
Main VLA Pipeline Node

This node orchestrates the complete Vision-Language-Action pipeline,
coordinating between voice input, LLM processing, and action execution.
"""

import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from geometry_msgs.msg import PoseStamped
import json
from typing import Dict, Any, Optional


class VLAPipeline(Node):
    def __init__(self):
        super().__init__('vla_pipeline')
        
        # Publishers and subscribers
        self.voice_command_sub = self.create_subscription(
            String,
            'voice_command',
            self.voice_command_callback,
            10
        )
        
        self.transcribed_text_sub = self.create_subscription(
            String,
            'transcribed_text',
            self.transcribed_text_callback,
            10
        )
        
        self.processed_command_sub = self.create_subscription(
            String,
            'processed_command',
            self.processed_command_callback,
            10
        )
        
        self.navigation_goal_sub = self.create_subscription(
            PoseStamped,
            'navigation_goal',
            self.navigation_goal_callback,
            10
        )
        
        # Publishers for system status and feedback
        self.status_publisher = self.create_publisher(
            String,
            'system_status',
            10
        )
        
        self.feedback_publisher = self.create_publisher(
            String,
            'user_feedback',
            10
        )
        
        # Track pipeline state
        self.current_command: Optional[Dict[str, Any]] = None
        self.current_task: Optional[str] = None
        
        self.get_logger().info("VLA Pipeline initialized and ready")

    def voice_command_callback(self, msg: String):
        """Handle voice command from speech recognition"""
        self.get_logger().info(f"VLA Pipeline received voice command: {msg.data}")
        
        # Update system status
        status_msg = String()
        status_msg.data = f"Processing voice command: {msg.data}"
        self.status_publisher.publish(status_msg)

    def transcribed_text_callback(self, msg: String):
        """Handle transcribed text"""
        self.get_logger().info(f"VLA Pipeline received transcribed text: {msg.data}")
        
        # Update system status
        status_msg = String()
        status_msg.data = f"Transcribed: {msg.data}"
        self.status_publisher.publish(status_msg)

    def processed_command_callback(self, msg: String):
        """Handle processed command from voice command processor"""
        try:
            command_data = json.loads(msg.data)
            self.get_logger().info(f"VLA Pipeline received processed command: {command_data}")
            
            # Determine what action to take based on command type
            cmd_type = command_data.get('command_type', 'UNKNOWN')
            
            status_msg = String()
            status_msg.data = f"Processed {cmd_type} command: {command_data.get('cleaned_text', 'N/A')}"
            self.status_publisher.publish(status_msg)
            
            # Store the command for potential follow-up
            self.current_command = command_data
            
            # Provide feedback to user
            feedback_msg = String()
            feedback_msg.data = f"I understand you want me to {cmd_type.lower()}. Processing..."
            self.feedback_publisher.publish(feedback_msg)
            
        except json.JSONDecodeError:
            self.get_logger().error(f"Could not decode processed command: {msg.data}")

    def navigation_goal_callback(self, msg: PoseStamped):
        """Handle navigation goal from planner"""
        self.get_logger().info(
            f"VLA Pipeline received navigation goal: ({msg.pose.position.x}, {msg.pose.position.y})"
        )
        
        # Update system status
        status_msg = String()
        status_msg.data = f"Navigation goal set: ({msg.pose.position.x:.2f}, {msg.pose.position.y:.2f})"
        self.status_publisher.publish(status_msg)
        
        # Provide feedback to user
        feedback_msg = String()
        if self.current_command:
            feedback_msg.data = f"Executing navigation command: {self.current_command.get('cleaned_text', 'N/A')}"
        else:
            feedback_msg.data = f"Moving to position ({msg.pose.position.x:.2f}, {msg.pose.position.y:.2f})"
        self.feedback_publisher.publish(feedback_msg)
        
        # Set current task
        self.current_task = "NAVIGATION"

    def cleanup(self):
        """Clean up resources before shutdown"""
        self.get_logger().info("VLA Pipeline shutting down")


def main(args=None):
    rclpy.init(args=args)
    
    vla_pipeline = VLAPipeline()
    
    try:
        rclpy.spin(vla_pipeline)
    except KeyboardInterrupt:
        pass
    finally:
        vla_pipeline.cleanup()
        vla_pipeline.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()