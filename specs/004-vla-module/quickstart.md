# Quickstart: Vision-Language-Action (VLA) for ROS 2 Robotics

**Feature**: [004-vla-module](../spec.md) | **Date**: Friday, December 12, 2025
**Status**: Complete | **Created**: `/sp.plan` workflow Phase 1

## Overview

This quickstart guide will help you set up and run the Vision-Language-Action (VLA) module, which enables voice-controlled robotic systems using ROS 2, OpenAI Whisper for speech recognition, and LLM-based cognitive planning in simulation.

## Prerequisites

- ROS 2 Humble Hawksbill installed and configured
- Gazebo Harmonic/Harmonic installed
- Python 3.8 or higher
- OpenAI API key (for LLM functionality)
- Microphone for voice input (for testing)

## Installation

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd <repository-name>
   ```

2. Navigate to the VLA module directory:
   ```bash
   cd docs/module-4
   ```

3. Install Python dependencies:
   ```bash
   pip install rclpy openai pyaudio speechRecognition
   ```

## Setting Up the Environment

1. Source your ROS 2 installation:
   ```bash
   source /opt/ros/humble/setup.bash
   ```

2. Set your OpenAI API key as an environment variable:
   ```bash
   export OPENAI_API_KEY='your-api-key-here'
   ```

## Running the Basic VLA Pipeline

1. Start the Gazebo simulation:
   ```bash
   ros2 launch vla_module simulation.launch.py
   ```

2. In a new terminal, run the VLA pipeline:
   ```bash
   ros2 run vla_module vla_pipeline_node
   ```

3. In another terminal, run the voice input node:
   ```bash
   ros2 run vla_module voice_input_node
   ```

## Basic Example: Navigate to Object

1. Make sure the simulation and VLA nodes are running
2. Speak a command like "Navigate to the red box" into your microphone
3. Observe the robot in simulation processing your command:
   - Voice command is captured
   - Speech is converted to text using Whisper
   - Text is processed by the LLM to generate navigation plan
   - Robot executes navigation in simulation

## Configuration Options

- Adjust speech recognition sensitivity in `config/voice_params.yaml`
- Modify LLM parameters in `config/llm_params.yaml`
- Change simulation settings in `config/simulation_params.yaml`

## Troubleshooting

- If voice input isn't detected: Check microphone permissions and input levels
- If commands aren't understood: Ensure quiet environment for better speech recognition
- If robot doesn't move: Verify Gazebo simulation is running and ROS 2 nodes are communicating

## Next Steps

- Explore the 3-5 chapters in the module documentation
- Try different voice commands for navigation, detection, and manipulation
- Experiment with complex multi-step commands
- Complete the capstone project combining all VLA components