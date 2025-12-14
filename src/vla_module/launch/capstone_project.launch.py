import launch
from launch import LaunchDescription
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
import os


def generate_launch_description():
    return LaunchDescription([
        # Voice input node
        Node(
            package='vla_module',
            executable='voice_input_node',
            name='voice_input_node',
            output='screen'
        ),
        
        # Whisper service node
        Node(
            package='vla_module',
            executable='whisper_service',
            name='whisper_service',
            output='screen'
        ),
        
        # Voice command processor
        Node(
            package='vla_module',
            executable='voice_command_processor',
            name='voice_command_processor',
            output='screen'
        ),
        
        # Cognitive planner
        Node(
            package='vla_module',
            executable='cognitive_planner',
            name='cognitive_planner',
            output='screen'
        ),
        
        # Action sequence generator
        Node(
            package='vla_module',
            executable='action_sequence_generator',
            name='action_sequence_generator',
            output='screen'
        ),
        
        # Action sequence executor
        Node(
            package='vla_module',
            executable='action_sequence_executor',
            name='action_sequence_executor',
            output='screen'
        ),
        
        # Navigation planner
        Node(
            package='vla_module',
            executable='navigation_planner',
            name='navigation_planner',
            output='screen'
        ),
        
        # Navigation action server
        Node(
            package='vla_module',
            executable='navigation_action',
            name='navigation_action',
            output='screen'
        ),
        
        # Object detection
        Node(
            package='vla_module',
            executable='object_detection',
            name='object_detection',
            output='screen'
        ),
        
        # Sensor integration
        Node(
            package='vla_module',
            executable='sensor_integration',
            name='sensor_integration',
            output='screen'
        ),
        
        # Feedback service
        Node(
            package='vla_module',
            executable='feedback_service',
            name='feedback_service',
            output='screen'
        ),
        
        # Main VLA orchestrator
        Node(
            package='vla_module',
            executable='vla_orchestrator',
            name='vla_orchestrator',
            output='screen'
        ),
    ])