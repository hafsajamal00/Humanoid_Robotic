#!/usr/bin/env python3

"""
Comprehensive VLA Pipeline Orchestrator

This node orchestrates the complete Vision-Language-Action pipeline,
coordinating all components for seamless voice-controlled robot operation.
"""

import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from geometry_msgs.msg import PoseStamped
from typing import Dict, Any, Optional
import json


class VLAPipelineOrchestrator(Node):
    def __init__(self):
        super().__init__('vla_pipeline_orchestrator')
        
        # All pipeline subscribers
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
        
        self.object_detections_sub = self.create_subscription(
            String,
            'object_detections',
            self.object_detections_callback,
            10
        )
        
        self.system_status_sub = self.create_subscription(
            String,
            'system_status',
            self.system_status_callback,
            10
        )
        
        # Publishers for coordination
        self.command_publisher = self.create_publisher(
            String,
            'orchestrated_commands',
            10
        )
        
        self.feedback_publisher = self.create_publisher(
            String,
            'user_feedback',
            10
        )
        
        self.status_publisher = self.create_publisher(
            String,
            'orchestrator_status',
            10
        )
        
        # Internal state tracking
        self.pipeline_state = {
            'current_command': None,
            'command_stage': 'idle',  # idle, receiving, processing, executing, completed
            'last_status': 'System initialized',
            'execution_history': []
        }
        
        # Timer for periodic status updates
        self.status_timer = self.create_timer(5.0, self.publish_periodic_status)
        
        self.get_logger().info("VLA Pipeline Orchestrator initialized and ready")

    def voice_command_callback(self, msg: String):
        """Handle voice command - beginning of the pipeline"""
        self.get_logger().info(f"Orchestrator received voice command: {msg.data}")
        
        self.pipeline_state['current_command'] = msg.data
        self.pipeline_state['command_stage'] = 'receiving'
        self.pipeline_state['last_status'] = f"Received voice command: {msg.data}"
        
        # Publish orchestrator status
        self.publish_status("Processing voice command")
        
        # Provide feedback to user
        feedback_msg = String()
        feedback_msg.data = f"Heard command: {msg.data}. Processing..."
        self.feedback_publisher.publish(feedback_msg)

    def transcribed_text_callback(self, msg: String):
        """Handle transcribed text from Whisper service"""
        self.get_logger().info(f"Orchestrator received transcribed text: {msg.data}")
        
        self.pipeline_state['command_stage'] = 'processing'
        self.pipeline_state['last_status'] = f"Transcribed: {msg.data}"
        
        # Update orchestrator status
        self.publish_status(f"Transcribed command: {msg.data}")

    def processed_command_callback(self, msg: String):
        """Handle processed command from voice command processor"""
        try:
            command_data = json.loads(msg.data)
            self.get_logger().info(f"Orchestrator received processed command: {command_data}")
            
            self.pipeline_state['command_stage'] = 'executing'
            self.pipeline_state['last_status'] = f"Processing {command_data.get('command_type', 'UNKNOWN')} command"
            
            # Update orchestrator status
            status = f"Executing {command_data.get('command_type', 'UNKNOWN')} command: {command_data.get('cleaned_text', 'N/A')}"
            self.publish_status(status)
            
            # Provide feedback to user
            feedback_msg = String()
            feedback_msg.data = f"Understood. Executing: {command_data.get('cleaned_text', 'N/A')}"
            self.feedback_publisher.publish(feedback_msg)
            
        except json.JSONDecodeError:
            self.get_logger().error(f"Could not decode processed command: {msg.data}")

    def navigation_goal_callback(self, msg: PoseStamped):
        """Handle navigation goal from planner"""
        self.get_logger().info(
            f"Orchestrator received navigation goal: ({msg.pose.position.x}, {msg.pose.position.y})"
        )
        
        self.pipeline_state['last_status'] = f"Navigation goal set: ({msg.pose.position.x:.2f}, {msg.pose.position.y:.2f})"
        
        # Update orchestrator status
        self.publish_status(f"Moving to position ({msg.pose.position.x:.2f}, {msg.pose.position.y:.2f})")
        
        # Provide feedback to user if available
        if self.pipeline_state['current_command']:
            feedback_msg = String()
            feedback_msg.data = f"Moving to target from command: {self.pipeline_state['current_command']}"
            self.feedback_publisher.publish(feedback_msg)

    def object_detections_callback(self, msg: String):
        """Handle object detections from perception system"""
        try:
            detections = json.loads(msg.data)
            self.get_logger().info(f"Orchestrator received {len(detections)} object detections")
            
            if detections:
                object_names = [det.get('object_name', 'unknown') for det in detections]
                self.pipeline_state['last_status'] = f"Detected objects: {', '.join(object_names)}"
                
                # Update orchestrator status
                self.publish_status(f"Detected objects: {', '.join(object_names)}")
                
                # Provide feedback about detections
                feedback_msg = String()
                feedback_msg.data = f"Detected: {', '.join(set(object_names))}"
                self.feedback_publisher.publish(feedback_msg)
            
        except json.JSONDecodeError:
            self.get_logger().error(f"Could not decode detections: {msg.data}")

    def system_status_callback(self, msg: String):
        """Handle system status updates from other components"""
        self.get_logger().info(f"Orchestrator received system status: {msg.data}")
        
        # Update the orchestrator's view of system status
        self.pipeline_state['last_status'] = msg.data
        
        # If we detect completion of a task, advance the stage
        if 'completed' in msg.data.lower() or 'success' in msg.data.lower():
            self.pipeline_state['command_stage'] = 'completed'
            self.pipeline_state['execution_history'].append({
                'command': self.pipeline_state['current_command'],
                'result': msg.data,
                'timestamp': self.get_clock().now().nanoseconds
            })
            self.pipeline_state['current_command'] = None

    def publish_status(self, status_msg: str):
        """Publish orchestrator status"""
        status_string = String()
        status_string.data = f"[Orchestrator] {status_msg}"
        self.status_publisher.publish(status_string)

    def publish_periodic_status(self):
        """Publish periodic status updates"""
        status_msg = f"Stage: {self.pipeline_state['command_stage']}, Last: {self.pipeline_state['last_status']}"
        self.publish_status(status_msg)

    def get_pipeline_state(self) -> Dict[str, Any]:
        """Get current pipeline state"""
        return self.pipeline_state.copy()

    def reset_pipeline(self):
        """Reset pipeline state for next command"""
        self.pipeline_state = {
            'current_command': None,
            'command_stage': 'idle',
            'last_status': 'System ready for next command',
            'execution_history': self.pipeline_state['execution_history']  # Keep history
        }
        self.publish_status("Ready for next command")


def main(args=None):
    rclpy.init(args=args)
    
    vla_orchestrator = VLAPipelineOrchestrator()
    
    try:
        rclpy.spin(vla_orchestrator)
    except KeyboardInterrupt:
        pass
    finally:
        vla_orchestrator.get_logger().info("VLA Pipeline Orchestrator shutting down")
        vla_orchestrator.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()