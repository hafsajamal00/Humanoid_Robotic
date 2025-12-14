"""
Voice Command Processor for VLA System

This component processes transcribed voice commands and prepares them 
for the cognitive planning system.
"""

import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from typing import Dict, Any


class VoiceCommandProcessor(Node):
    def __init__(self):
        super().__init__('voice_command_processor')
        
        # Subscribe to transcribed text
        self.transcription_subscription = self.create_subscription(
            String,
            'transcribed_text',
            self.transcription_callback,
            10
        )
        
        # Publish processed commands to the cognitive planner
        self.command_publisher = self.create_publisher(
            String,
            'processed_command',
            10
        )
        
        self.get_logger().info("Voice Command Processor initialized")

    def transcription_callback(self, msg: String):
        """
        Callback function for handling transcribed text.
        
        Args:
            msg: Message containing the transcribed text
        """
        self.get_logger().info(f"Received transcribed text: {msg.data}")
        
        # Process the transcribed text
        processed_command = self.process_command(msg.data)
        
        if processed_command:
            # Publish the processed command
            command_msg = String()
            command_msg.data = processed_command
            self.command_publisher.publish(command_msg)
            self.get_logger().info(f"Published processed command: {processed_command}")
        else:
            self.get_logger().warn("Command could not be processed")

    def process_command(self, raw_text: str) -> str:
        """
        Process raw transcribed text into a structured command.
        
        Args:
            raw_text: Raw transcribed text from speech recognition
            
        Returns:
            Structured command ready for cognitive planning
        """
        # Clean up the text
        cleaned_text = self.clean_text(raw_text)
        
        # Identify command type based on keywords
        command_type = self.identify_command_type(cleaned_text)
        
        # Structure the command
        structured_command = {
            'raw_text': raw_text,
            'cleaned_text': cleaned_text,
            'command_type': command_type,
            'timestamp': self.get_clock().now().nanoseconds
        }
        
        # Return as JSON string (in a real system, use proper message types)
        import json
        return json.dumps(structured_command)

    def clean_text(self, text: str) -> str:
        """
        Clean and normalize the transcribed text.
        
        Args:
            text: Raw transcribed text
            
        Returns:
            Cleaned text
        """
        # Convert to lowercase
        cleaned = text.lower().strip()
        
        # Remove extra whitespace
        cleaned = ' '.join(cleaned.split())
        
        # Remove common filler words that might be in the transcription
        filler_words = ['um', 'uh', 'like', 'you know', 'so']
        for filler in filler_words:
            cleaned = cleaned.replace(filler, '')
        
        # Clean up any double spaces that might result
        cleaned = ' '.join(cleaned.split())
        
        return cleaned

    def identify_command_type(self, text: str) -> str:
        """
        Identify the type of command based on keywords.
        
        Args:
            text: Cleaned text to analyze
            
        Returns:
            Command type (NAVIGATE, DETECT, MANIPULATE, etc.)
        """
        text_lower = text.lower()
        
        # Navigation commands
        navigate_keywords = [
            'go to', 'move to', 'navigate to', 'go', 'move', 'navigate', 
            'walk to', 'drive to', 'travel to', 'get to', 'reach'
        ]
        
        # Detection commands
        detect_keywords = [
            'find', 'look for', 'detect', 'see', 'locate', 'spot', 
            'search for', 'identify', 'recognize'
        ]
        
        # Manipulation commands
        manipulate_keywords = [
            'pick up', 'grab', 'take', 'move', 'place', 'put', 
            'lift', 'hold', 'release', 'push', 'pull'
        ]
        
        # Check command type based on keywords
        for keyword in navigate_keywords:
            if keyword in text_lower:
                return 'NAVIGATE'
                
        for keyword in detect_keywords:
            if keyword in text_lower:
                return 'DETECT'
                
        for keyword in manipulate_keywords:
            if keyword in text_lower:
                return 'MANIPULATE'
        
        # Default to composite if multiple concepts detected
        # or if it's complex
        return 'COMPOSITE'


def main(args=None):
    rclpy.init(args=args)
    
    voice_command_processor = VoiceCommandProcessor()
    
    try:
        rclpy.spin(voice_command_processor)
    except KeyboardInterrupt:
        pass
    finally:
        voice_command_processor.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()