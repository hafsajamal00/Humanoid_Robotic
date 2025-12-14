# Quickstart: Vision-Language-Action (VLA) for ROS 2 Robotics

This quickstart guide will help you set up and run the Vision-Language-Action (VLA) module quickly to see voice-controlled robotic systems in action using ROS 2, OpenAI Whisper for speech recognition, and LLM-based cognitive planning in simulation.

## Prerequisites

- ROS 2 Humble Hawksbill installed and configured
- Gazebo Harmonic installed
- Python 3.8 or higher
- OpenAI API key (for LLM functionality)
- Microphone for voice input

## Installation

1. Clone or navigate to your humanoid robotics repository:
   ```bash
   cd ~/your-ros2-workspace/src
   # If you don't have the repository yet, clone it
   # git clone <repository-url>
   ```

2. Navigate to the VLA module directory:
   ```bash
   cd vla_module
   ```

3. Install Python dependencies:
   ```bash
   pip3 install openai pyaudio SpeechRecognition
   # Or using pip if that's your Python package manager
   pip install openai pyaudio SpeechRecognition
   ```

4. Build the ROS 2 package:
   ```bash
   cd ~/your-ros2-workspace
   colcon build --packages-select vla_module
   source install/setup.bash
   ```

## Setting Up Your OpenAI API Key

1. Get an API key from [OpenAI](https://platform.openai.com/api-keys)
2. Set the environment variable:
   ```bash
   export OPENAI_API_KEY='your-api-key-here'
   ```
   Or add it to your `~/.bashrc` file to make it persistent:
   ```bash
   echo "export OPENAI_API_KEY='your-api-key-here'" >> ~/.bashrc
   source ~/.bashrc
   ```

## Running the Basic VLA Pipeline

### Option 1: Using the Launch File

1. Start the complete VLA system:
   ```bash
   ros2 launch vla_module vla_system.launch.py
   ```

2. In a new terminal, start Gazebo with the simple navigation environment:
   ```bash
   # First source your ROS 2 setup
   source ~/your-ros2-workspace/install/setup.bash
   # Then start Gazebo
   gazebo --verbose $(ros2 pkg prefix vla_module)/share/vla_module/environments/simple_navigation.sdf
   ```

3. Speak a command like "Go to the red box" into your microphone

4. You should see the robot move in the simulation environment

### Option 2: Running Nodes Individually

1. Start each component in separate terminals:

   Terminal 1:
   ```bash
   source ~/your-ros2-workspace/install/setup.bash
   ros2 run vla_module voice_input_node
   ```

   Terminal 2:
   ```bash
   source ~/your-ros2-workspace/install/setup.bash
   ros2 run vla_module whisper_service
   ```

   Terminal 3:
   ```bash
   source ~/your-ros2-workspace/install/setup.bash
   ros2 run vla_module cognitive_planner
   ```

   Terminal 4:
   ```bash
   source ~/your-ros2-workspace/install/setup.bash
   ros2 run vla_module navigation_action
   ```

   Terminal 5:
   ```bash
   source ~/your-ros2-workspace/install/setup.bash
   ros2 run vla_module vla_pipeline
   ```

## Basic Example: Navigate to Object

1. Make sure all required nodes are running (either via launch file or individual nodes)
2. Start Gazebo with the appropriate environment
3. Speak a command like "Navigate to the red box" into your microphone
4. Observe the robot in simulation processing your command:
   - Voice command is captured by the voice input node
   - Speech is converted to text by the Whisper service
   - Text is processed by the cognitive planner to generate navigation plan
   - Navigation action executes in the simulation environment

## Configuration Options

You can modify behavior through configuration files:

- Voice recognition sensitivity: `src/vla_module/config/vla_config.yaml`
- LLM parameters: Set via environment or modify in planning nodes
- Simulation parameters: Modify SDF files in assets/simulation-configs/

## Common Commands to Try

- "Go to the red box" - navigates to coordinates (-2, -2)
- "Move to the blue cylinder" - navigates to coordinates (3, 3)
- "Navigate to position (1, 1)" - navigates to specific coordinates

## Troubleshooting

- If voice input isn't detected: Check microphone permissions and input levels in your OS settings
- If commands aren't understood: Ensure quiet environment for better speech recognition, speak clearly and at moderate pace
- If robot doesn't move: Verify Gazebo simulation is running and ROS 2 nodes are communicating (use `ros2 topic list` and `ros2 node list` to check)
- If you get OpenAI API errors: Verify your API key is correct and has sufficient quota
- If nodes don't start: Make sure to source your ROS 2 workspace setup file

## Next Steps

- Explore the complete documentation in `docs/module-4/`
- Try different voice commands for navigation
- Read about the cognitive planning process in the LLM chapter
- Attempt the capstone project to integrate all components
- Experiment with custom simulation environments