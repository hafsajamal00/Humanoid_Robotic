# Vision-Language-Action (VLA) Module for Robotics

This module implements a complete Vision-Language-Action (VLA) system that enables voice-controlled robotic systems using ROS 2, OpenAI Whisper for speech recognition, and LLM-based cognitive planning in simulation.

## Overview

The VLA module creates an educational framework for students to understand how artificial intelligence can be integrated with robotics to enable natural human-robot interaction through voice commands.

### Features
- Voice command processing using OpenAI Whisper
- LLM-based cognitive planning for action decomposition
- ROS 2 action execution in Gazebo simulation
- Sensor integration for environment awareness
- Complete pipeline from speech to action

## Architecture

```
User Voice Command
       ↓
[Voice Input Node] → [Whisper Service] → [Voice Command Processor]
       ↓
[Cognitive Planner] → [Action Sequence Generator] → [Action Sequence Executor]
       ↓
[Navigation Action] → [Simulation Environment] → [Feedback System]
```

## Prerequisites

- ROS 2 Humble Hawksbill
- Gazebo Harmonic
- Python 3.8+
- OpenAI API key
- Microphone for voice input

## Installation

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd <repository-name>
   ```

2. Install Python dependencies:
   ```bash
   pip install openai pyaudio SpeechRecognition
   ```

3. Build the ROS 2 package:
   ```bash
   cd ~/your-ros2-workspace
   colcon build --packages-select vla_module
   source install/setup.bash
   ```

## Usage

### Running the Complete System

1. Set your OpenAI API key:
   ```bash
   export OPENAI_API_KEY='your-api-key-here'
   ```

2. Launch the VLA system:
   ```bash
   ros2 launch vla_module vla_system.launch.py
   ```

3. Start Gazebo simulation:
   ```bash
   gazebo --verbose $(ros2 pkg prefix vla_module)/share/vla_module/environments/simple_navigation.sdf
   ```

### Running Individual Components

You can also run individual components for development:

```bash
# Voice input node
ros2 run vla_module voice_input_node

# Cognitive planner
ros2 run vla_module cognitive_planner

# Navigation action server
ros2 run vla_module navigation_action
```

## Components

### Core Nodes
- `voice_input_node`: Captures audio from microphone
- `whisper_service`: Transcribes speech to text
- `voice_command_processor`: Structures voice commands
- `cognitive_planner`: Uses LLM to plan actions
- `action_sequence_generator`: Creates action sequences
- `action_sequence_executor`: Executes action sequences
- `navigation_action`: Handles navigation tasks
- `vla_orchestrator`: Coordinates the complete pipeline

### Perception Nodes
- `object_detection`: Detects objects in camera images
- `sensor_integration`: Fuses data from multiple sensors

### Support Nodes
- `feedback_service`: Handles system feedback and error reporting

## Configuration

The system can be configured through YAML files in `src/vla_module/config/`:
- `vla_config.yaml`: General system configuration
- `capstone_config.yaml`: Configuration for the capstone project

## Examples

Try these voice commands in the simulation environment:
- "Go to the red box" (navigates to coordinates -2, -2)
- "Move to the blue cylinder" (navigates to coordinates 3, 3)
- "Navigate to position 1 1" (navigates to coordinates 1, 1)

## Documentation

Complete documentation is available in the Docusaurus site:
- `docs/module-4/` - Complete module documentation
- `docs/module-4/quickstart-vla.md` - Quick start guide
- `docs/module-4/capstone-project.md` - Capstone project guide

## Troubleshooting

- If voice recognition isn't working, check microphone permissions and levels
- If robot doesn't respond to commands, ensure all nodes are running and communicating
- For API errors, verify your OpenAI API key is correct and has sufficient quota
- Check ROS 2 logs for detailed error information

## Contributing

This module is designed as an educational resource. Contributions to improve the documentation, add more examples, or enhance the system capabilities are welcome.

## License

This project is licensed under the terms specified in the main repository.

## Authors

- Human-Robotic Team
- Educational Robotics Initiative

## Acknowledgments

- OpenAI for Whisper and GPT models
- ROS 2 community for the framework
- Gazebo team for the simulation environment