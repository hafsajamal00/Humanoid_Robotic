"""
Whisper Integration Service for VLA System

This service handles the integration with OpenAI Whisper for speech-to-text conversion.
"""

from openai import OpenAI
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
import tempfile
import os
from typing import Optional


class WhisperService(Node):
    def __init__(self, api_key: Optional[str] = None):
        super().__init__('whisper_service')
        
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
                    "No OpenAI API key found. Whisper service will not function properly."
                )
        
        # Publishers and subscribers
        self.transcription_publisher = self.create_publisher(
            String, 
            'transcribed_text', 
            10
        )
        
        self.audio_subscription = self.create_subscription(
            String,  # In a real system, this would be a custom audio message type
            'audio_data_path',
            self.audio_callback,
            10
        )
        
        self.get_logger().info("Whisper Service initialized")

    def transcribe_audio_file(self, file_path: str) -> Optional[str]:
        """
        Transcribe audio from a file using OpenAI Whisper.
        
        Args:
            file_path: Path to the audio file to transcribe
            
        Returns:
            Transcribed text or None if transcription failed
        """
        if not self.client:
            self.get_logger().error("Whisper service not initialized - no API key provided")
            return None
            
        try:
            with open(file_path, 'rb') as audio_file:
                transcript = self.client.audio.transcriptions.create(
                    model="whisper-1",
                    file=audio_file
                )
            return transcript.text
        except Exception as e:
            self.get_logger().error(f"Whisper transcription error: {e}")
            return None

    def transcribe_audio_data(self, audio_data) -> Optional[str]:
        """
        Transcribe raw audio data using OpenAI Whisper.
        
        Args:
            audio_data: Raw audio data to transcribe
            
        Returns:
            Transcribed text or None if transcription failed
        """
        if not self.client:
            self.get_logger().error("Whisper service not initialized - no API key provided")
            return None
            
        # Save audio data to a temporary file
        try:
            with tempfile.NamedTemporaryFile(delete=False, suffix='.wav') as temp_file:
                temp_filename = temp_file.name
                # Write audio data to temp file
                with open(temp_filename, 'wb') as f:
                    f.write(audio_data)
            
            # Transcribe using Whisper
            result = self.transcribe_audio_file(temp_filename)
            
            # Clean up temporary file
            os.unlink(temp_filename)
            
            return result
        except Exception as e:
            self.get_logger().error(f"Error processing audio data: {e}")
            return None

    def audio_callback(self, msg):
        """
        Callback function for audio data messages.
        
        Args:
            msg: Message containing path to audio file or audio data
        """
        self.get_logger().info(f"Received audio data message: {msg.data}")
        
        # For this implementation, we assume msg.data contains a file path
        # In a real implementation, this would handle the actual audio data
        transcribed_text = self.transcribe_audio_file(msg.data)
        
        if transcribed_text:
            # Publish the transcribed text
            text_msg = String()
            text_msg.data = transcribed_text
            self.transcription_publisher.publish(text_msg)
            self.get_logger().info(f"Published transcribed text: {transcribed_text}")
        else:
            self.get_logger().error("Failed to transcribe audio")


def main(args=None):
    rclpy.init(args=args)
    
    # Get API key from environment or parameter
    api_key = os.getenv('OPENAI_API_KEY')
    
    whisper_service = WhisperService(api_key=api_key)
    
    try:
        rclpy.spin(whisper_service)
    except KeyboardInterrupt:
        pass
    finally:
        whisper_service.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()