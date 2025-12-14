#!/usr/bin/env python3

"""
Voice Input Node for VLA System

This node captures audio from a microphone and publishes transcribed text
to be processed by the cognitive planning system.
"""

import rclpy
from rclpy.node import Node
import speech_recognition as sr
from std_msgs.msg import String
import threading
import time


class VoiceInputNode(Node):
    def __init__(self):
        super().__init__('voice_input_node')
        
        # Create publisher for voice commands
        self.voice_command_publisher = self.create_publisher(
            String, 
            'voice_command', 
            10
        )
        
        # Initialize speech recognizer
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        
        # Adjust for ambient noise
        with self.microphone as source:
            self.get_logger().info("Adjusting for ambient noise...")
            self.recognizer.adjust_for_ambient_noise(source)
        
        # Create a timer to periodically listen for voice commands
        self.timer = self.create_timer(0.1, self.listen_for_speech)
        
        self.get_logger().info("Voice Input Node initialized and listening...")

    def listen_for_speech(self):
        """Listen for speech and publish transcribed text"""
        try:
            with self.microphone as source:
                self.get_logger().info("Listening for speech...")
                # Listen for audio with timeout
                audio = self.recognizer.listen(source, timeout=1.0, phrase_time_limit=5.0)
                
            self.get_logger().info("Audio captured, processing...")
            
            # Attempt to recognize speech using Google's free API
            # In a real implementation, this would use Whisper
            text = self.recognizer.recognize_google(audio)
            
            # Publish the recognized text
            msg = String()
            msg.data = text
            self.voice_command_publisher.publish(msg)
            
            self.get_logger().info(f'Published voice command: "{text}"')
            
        except sr.WaitTimeoutError:
            # No speech detected within timeout, this is normal
            pass
        except sr.UnknownValueError:
            self.get_logger().warn("Could not understand audio")
        except sr.RequestError as e:
            self.get_logger().error(f"Error with speech recognition service: {e}")
        except Exception as e:
            self.get_logger().error(f"Unexpected error in voice input: {e}")


def main(args=None):
    rclpy.init(args=args)
    
    voice_input_node = VoiceInputNode()
    
    try:
        rclpy.spin(voice_input_node)
    except KeyboardInterrupt:
        pass
    finally:
        voice_input_node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()