"""
Error Handling and Feedback Service for VLA System

This service manages error conditions and provides feedback to users
in the Vision-Language-Action system.
"""

import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from typing import Dict, Any, List
import json
import time


class FeedbackService(Node):
    def __init__(self):
        super().__init__('feedback_service')
        
        # Subscribers for various system events
        self.error_subscriber = self.create_subscription(
            String,
            'system_errors',
            self.error_callback,
            10
        )
        
        self.status_subscriber = self.create_subscription(
            String,
            'system_status',
            self.status_callback,
            10
        )
        
        self.action_status_subscriber = self.create_subscription(
            String,
            'action_status',
            self.action_status_callback,
            10
        )
        
        self.user_feedback_subscriber = self.create_subscription(
            String,
            'user_feedback',
            self.user_feedback_callback,
            10
        )
        
        # Publisher for user-facing feedback
        self.user_feedback_publisher = self.create_publisher(
            String,
            'user_feedback_output',
            10
        )
        
        # Publisher for system notifications
        self.notification_publisher = self.create_publisher(
            String,
            'system_notifications',
            10
        )
        
        # Internal state for error tracking
        self.error_log: List[Dict[str, Any]] = []
        self.status_history: List[Dict[str, Any]] = []
        self.last_feedback_time = 0
        self.feedback_cooldown = 1.0  # seconds between feedback messages
        
        self.get_logger().info("Feedback Service initialized")

    def error_callback(self, msg: String):
        """Handle system error messages."""
        self.get_logger().warn(f"System error: {msg.data}")
        
        # Log the error with timestamp
        error_entry = {
            'timestamp': self.get_clock().now().nanoseconds / 1e9,
            'message': msg.data,
            'type': 'error'
        }
        self.error_log.append(error_entry)
        
        # Provide user feedback about the error
        feedback_msg = String()
        feedback_msg.data = self.format_error_message(msg.data)
        self.user_feedback_publisher.publish(feedback_msg)
        
        # Publish notification
        notification_msg = String()
        notification_msg.data = f"ALERT: {msg.data}"
        self.notification_publisher.publish(notification_msg)
        
        # Limit the size of error log
        if len(self.error_log) > 100:
            self.error_log = self.error_log[-50:]  # Keep last 50 entries

    def status_callback(self, msg: String):
        """Handle system status messages."""
        self.get_logger().info(f"System status: {msg.data}")
        
        # Log the status with timestamp
        status_entry = {
            'timestamp': self.get_clock().now().nanoseconds / 1e9,
            'message': msg.data,
            'type': 'status'
        }
        self.status_history.append(status_entry)
        
        # Limit the size of status history
        if len(self.status_history) > 100:
            self.status_history = self.status_history[-50:]  # Keep last 50 entries

    def action_status_callback(self, msg: String):
        """Handle action status messages."""
        self.get_logger().info(f"Action status: {msg.data}")
        
        # Log the action status with timestamp
        action_status_entry = {
            'timestamp': self.get_clock().now().nanoseconds / 1e9,
            'message': msg.data,
            'type': 'action_status'
        }
        self.status_history.append(action_status_entry)
        
        # Provide feedback to user if appropriate
        current_time = time.time()
        if current_time - self.last_feedback_time > self.feedback_cooldown:
            feedback_msg = String()
            feedback_msg.data = self.format_action_status(msg.data)
            self.user_feedback_publisher.publish(feedback_msg)
            self.last_feedback_time = current_time

    def user_feedback_callback(self, msg: String):
        """Handle user feedback messages from the system."""
        self.get_logger().info(f"Internal feedback: {msg.data}")
        
        # Simply forward to the user output
        self.user_feedback_publisher.publish(msg)

    def format_error_message(self, error_msg: str) -> str:
        """Format an error message for user consumption."""
        # Extract the meaningful part of the error message
        if "ERROR:" in error_msg:
            # Extract everything after ERROR:
            parts = error_msg.split("ERROR:")
            if len(parts) > 1:
                error_detail = parts[1].strip()
                # Simplify the message for user
                if "could not" in error_detail.lower():
                    return "I couldn't complete that action. Please try again."
                elif "timeout" in error_detail.lower():
                    return "The action took too long. I'll try a different approach."
                else:
                    return f"I encountered an issue: {error_detail}"
        return f"An error occurred: {error_msg}"

    def format_action_status(self, status_msg: str) -> str:
        """Format an action status message for user consumption."""
        # Extract the meaningful part and provide user-friendly feedback
        if "completed" in status_msg.lower():
            return "Task completed successfully!"
        elif "executing" in status_msg.lower():
            return "Working on your request..."
        elif "failed" in status_msg.lower():
            return "I couldn't complete that task."
        else:
            # Try to extract useful information
            if "navigation goal" in status_msg.lower():
                return "Moving to destination..."
            return f"Status: {status_msg}"

    def get_error_summary(self) -> Dict[str, Any]:
        """Get a summary of recent errors."""
        recent_errors = [
            error for error in self.error_log 
            if self.get_clock().now().nanoseconds / 1e9 - error['timestamp'] < 60  # Last minute
        ]
        
        return {
            'total_errors': len(self.error_log),
            'recent_errors': len(recent_errors),
            'last_error': self.error_log[-1] if self.error_log else None
        }

    def clear_error_log(self):
        """Clear the error log."""
        self.error_log.clear()
        self.get_logger().info("Error log cleared")


def main(args=None):
    rclpy.init(args=args)
    
    feedback_service = FeedbackService()
    
    try:
        rclpy.spin(feedback_service)
    except KeyboardInterrupt:
        pass
    finally:
        feedback_service.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()