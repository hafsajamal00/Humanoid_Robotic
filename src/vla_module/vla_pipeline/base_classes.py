"""
Base classes for VLA Pipeline Components

This module defines base classes that can be extended by various
components in the VLA pipeline for consistent interfaces and shared functionality.
"""

import rclpy
from rclpy.node import Node
from abc import ABC, abstractmethod
from std_msgs.msg import String
from typing import Any, Dict, Optional


class BaseVLAComponent(Node, ABC):
    """
    Abstract base class for all VLA pipeline components.
    
    Provides common functionality and standardized interfaces for
    all nodes in the VLA system.
    """
    
    def __init__(self, node_name: str, **kwargs):
        super().__init__(node_name, **kwargs)
        
        # Common publisher for system status
        self.status_publisher = self.create_publisher(
            String,
            'system_status',
            10
        )
        
        # Common publisher for error messages
        self.error_publisher = self.create_publisher(
            String,
            'system_errors',
            10
        )
        
        self.get_logger().info(f"Initialized {node_name} component")
    
    def publish_status(self, message: str):
        """Publish a status message to the system status topic."""
        status_msg = String()
        status_msg.data = f"[{self.get_name()}] {message}"
        self.status_publisher.publish(status_msg)
    
    def publish_error(self, message: str):
        """Publish an error message to the system errors topic."""
        error_msg = String()
        error_msg.data = f"[{self.get_name()}] ERROR: {message}"
        self.error_publisher.publish(error_msg)
    
    @abstractmethod
    def setup_component(self):
        """Setup specific to the component. Must be implemented by subclasses."""
        pass


class BaseVLAProcessor(BaseVLAComponent, ABC):
    """
    Base class for processing components in the VLA pipeline.
    
    Provides common functionality for components that process data
    flowing through the pipeline.
    """
    
    def __init__(self, node_name: str, input_topic: str, output_topic: str, **kwargs):
        super().__init__(node_name, **kwargs)
        
        self.input_topic = input_topic
        self.output_topic = output_topic
        
        # Common publisher for processed output
        self.output_publisher = self.create_publisher(
            String,  # In real implementation, would use appropriate message type
            output_topic,
            10
        )
        
        self.get_logger().info(
            f"Initialized {node_name} processor with input: {input_topic}, output: {output_topic}"
        )
    
    @abstractmethod
    def process_data(self, data: Any) -> Optional[Any]:
        """
        Process input data and return processed output.
        
        Args:
            data: Input data to process
            
        Returns:
            Processed data or None if processing failed
        """
        pass


class BaseVLAActionExecutor(BaseVLAComponent, ABC):
    """
    Base class for action execution components in the VLA pipeline.
    
    Provides common functionality for components that execute actions
    in the simulation environment.
    """
    
    def __init__(self, node_name: str, **kwargs):
        super().__init__(node_name, **kwargs)
        
        # Publisher for action status
        self.action_status_publisher = self.create_publisher(
            String,
            'action_status',
            10
        )
    
    def publish_action_status(self, message: str):
        """Publish an action status message."""
        status_msg = String()
        status_msg.data = f"[{self.get_name()}] {message}"
        self.action_status_publisher.publish(status_msg)
    
    @abstractmethod
    def execute_action(self, action_params: Dict[str, Any]) -> bool:
        """
        Execute an action with the given parameters.
        
        Args:
            action_params: Dictionary of parameters for the action
            
        Returns:
            True if action completed successfully, False otherwise
        """
        pass


# Example implementation of a concrete processor
class ExampleVoiceCommandProcessor(BaseVLAProcessor):
    """
    Example implementation of a voice command processor
    showing how to extend the base class.
    """
    
    def __init__(self):
        super().__init__(
            node_name='example_voice_command_processor',
            input_topic='transcribed_text',
            output_topic='processed_command'
        )
        
        # Create subscription to input topic
        self.subscription = self.create_subscription(
            String,
            self.input_topic,
            self.input_callback,
            10
        )
        
        self.setup_component()
    
    def setup_component(self):
        """Implementation of abstract method."""
        self.get_logger().info("Example voice command processor setup complete")
    
    def input_callback(self, msg: String):
        """Callback for input messages."""
        self.get_logger().info(f"Received input: {msg.data}")
        
        # Process the data
        result = self.process_data(msg.data)
        
        if result:
            # Publish the result
            output_msg = String()
            output_msg.data = result
            self.output_publisher.publish(output_msg)
            self.get_logger().info(f"Published processed output: {result}")
    
    def process_data(self, data: str) -> Optional[str]:
        """Implementation of abstract method."""
        try:
            # Simple example of processing: convert to uppercase and add prefix
            processed = f"PROCESSED: {data.upper()}"
            return processed
        except Exception as e:
            self.publish_error(f"Error processing data: {e}")
            return None


def main(args=None):
    """Example main function showing how to use the base classes."""
    rclpy.init(args=args)
    
    # Create an instance of the example processor
    processor = ExampleVoiceCommandProcessor()
    
    try:
        rclpy.spin(processor)
    except KeyboardInterrupt:
        pass
    finally:
        processor.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()