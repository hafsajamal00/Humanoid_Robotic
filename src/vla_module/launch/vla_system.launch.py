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
        
        # Main VLA pipeline
        Node(
            package='vla_module',
            executable='vla_pipeline',
            name='vla_pipeline',
            output='screen'
        ),
    ])