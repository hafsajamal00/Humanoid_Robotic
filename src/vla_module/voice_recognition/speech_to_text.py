"""
Speech Recognition Module for VLA System

This module provides functionality to convert audio to text using various 
speech recognition services, including OpenAI Whisper.
"""

import speech_recognition as sr
from typing import Optional
import tempfile
import os
from openai import OpenAI
import rclpy


class SpeechToText:
    def __init__(self, api_key: Optional[str] = None):
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        
        # Initialize OpenAI client if API key is provided
        if api_key:
            self.client = OpenAI(api_key=api_key)
        else:
            # Use environment variable or default to Google's service
            import os
            api_key = os.getenv('OPENAI_API_KEY')
            if api_key:
                self.client = OpenAI(api_key=api_key)
            else:
                self.client = None
                rclpy.logging.get_logger('speech_to_text').warn(
                    "No OpenAI API key found. Using Google's free service instead (less accurate)."
                )

    def recognize_from_microphone(self) -> Optional[str]:
        """
        Capture and recognize speech from the default microphone.
        
        Returns:
            Recognized text or None if recognition failed
        """
        with self.microphone as source:
            print("Adjusting for ambient noise...")
            self.recognizer.adjust_for_ambient_noise(source)
            print("Listening...")
            audio = self.recognizer.listen(source)
        
        return self.recognize_audio(audio)

    def recognize_audio(self, audio_data) -> Optional[str]:
        """
        Recognize speech from provided audio data.
        
        Args:
            audio_data: Audio data captured from a source
            
        Returns:
            Recognized text or None if recognition failed
        """
        if self.client:
            # Use OpenAI Whisper API
            try:
                # Save audio to a temporary file
                with tempfile.NamedTemporaryFile(delete=False, suffix='.wav') as temp_file:
                    temp_filename = temp_file.name
                    # Write audio data to temp file
                    with open(temp_filename, 'wb') as f:
                        f.write(audio_data.get_wav_data())
                
                # Transcribe using Whisper
                with open(temp_filename, 'rb') as audio_file:
                    transcript = self.client.audio.transcriptions.create(
                        model="whisper-1",
                        file=audio_file
                    )
                
                # Clean up temporary file
                os.unlink(temp_filename)
                
                return transcript.text
            except Exception as e:
                rclpy.logging.get_logger('speech_to_text').error(f"Whisper API error: {e}")
                return None
        else:
            # Fallback to Google's service
            try:
                text = self.recognizer.recognize_google(audio_data)
                return text
            except sr.UnknownValueError:
                rclpy.logging.get_logger('speech_to_text').warn("Could not understand audio")
                return None
            except sr.RequestError as e:
                rclpy.logging.get_logger('speech_to_text').error(f"Google service error: {e}")
                return None

    def recognize_from_file(self, file_path: str) -> Optional[str]:
        """
        Recognize speech from an audio file.
        
        Args:
            file_path: Path to the audio file
            
        Returns:
            Recognized text or None if recognition failed
        """
        with sr.AudioFile(file_path) as source:
            audio_data = self.recognizer.record(source)
            return self.recognize_audio(audio_data)


def main():
    """Simple test function for the SpeechToText module"""
    import os
    
    # Get API key from environment variable
    api_key = os.getenv('OPENAI_API_KEY')
    
    # Create speech to text instance
    stt = SpeechToText(api_key=api_key)
    
    # Test with microphone if no API key is required for this test
    try:
        print("Testing speech recognition...")
        text = stt.recognize_from_microphone()
        if text:
            print(f"Recognized: {text}")
        else:
            print("Could not recognize speech")
    except Exception as e:
        print(f"Error during speech recognition test: {e}")


if __name__ == "__main__":
    main()