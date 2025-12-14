from setuptools import setup
import os
from glob import glob

package_name = 'vla_module'

setup(
    name=package_name,
    version='0.0.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*launch.[pxy][yma]*')),
        (os.path.join('share', package_name, 'config'), glob('config/*')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='human-robotic',
    maintainer_email='human-robotic@todo.todo',
    description='Vision-Language-Action module for ROS 2',
    license='TODO: License declaration',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'voice_input_node = vla_module.vla_nodes.voice_input_node:main',
            'vla_pipeline_node = vla_module.vla_pipeline.vla_pipeline:main',
            'vla_orchestrator = vla_module.vla_pipeline.vla_orchestrator:main',
            'cognitive_planner = vla_module.planning.cognitive_planner:main',
            'navigation_planner = vla_module.planning.navigation_planner:main',
            'navigation_action = vla_module.navigation.navigation_action:main',
            'whisper_service = vla_module.voice_recognition.whisper_service:main',
            'action_sequence_generator = vla_module.planning.action_sequence_generator:main',
            'action_sequence_executor = vla_module.action_execution.action_sequence_executor:main',
            'object_detection = vla_module.perception.object_detection:main',
            'sensor_integration = vla_module.perception.sensor_integration:main',
            'feedback_service = vla_module.error_handling.feedback_service:main',
            'manipulation_action = vla_module.manipulation.manipulation_action:main',
        ],
    },
)