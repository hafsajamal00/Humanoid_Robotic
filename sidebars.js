// @ts-check

/** @type {import('@docusaurus/plugin-content-docs').SidebarsConfig} */
const sidebars = {
  tutorialSidebar: [
    'sample-chapter',
    {
      type: 'category',
      label: 'Introduction',
      items: ['intro/index'],
      collapsed: false,
    },
    {
      type: 'category',
      label: 'Module 1: ROS 2 Fundamentals (Prerequisites)',
      items: [
        'module-1/index',
        'module-1/ros2-fundamentals',
        'module-1/nodes-and-topics',
        'module-1/rclpy-basics',
      ],
      collapsed: false,
    },
    {
      type: 'category',
      label: 'Module 2: The Digital Twin',
      items: [
        'module-2/index',
        'module-2/intro-gazebo-digital-twins',
        'module-2/physics-collisions',
        'module-2/environment-building',
        'module-2/unity-overview',
        'module-2/unity-ros-integration',
        'module-2/human-robot-interaction',
        'module-2/sensor-simulation',
      ],
      collapsed: false,
    },
    {
      type: 'category',
      label: 'Module 3: Humanoid Motion Control',
      items: [
        'module-3/index',
        'module-3/motion-control-basics',
        'module-3/ros2-control-joints',
        'module-3/balance-safety',
        'module-3/trajectory-planning',
        'module-3/rviz-visualization',
      ],
      collapsed: false,
    },
    {
      type: 'category',
      label: 'Module 4: Isaac ROS Humanoid Navigation',
      items: [
        'isaac-ros-humanoid-navigation/index',
        'isaac-ros-humanoid-navigation/chapter-1-nvidia-isaac-overview',
        'isaac-ros-humanoid-navigation/chapter-2-simulation-data-generation',
        'isaac-ros-humanoid-navigation/chapter-3-isaac-ros-vslam',
        'isaac-ros-humanoid-navigation/chapter-4-nav2-path-planning',
        'isaac-ros-humanoid-navigation/chapter-5-integration',
      ],
      collapsed: false,
    },
    {
      type: 'category',
      label: 'Module 5: Vision-Language-Action (VLA) for Robotics',
      items: [
        'module-4/index',
        'module-4/intro-vla-concepts',
        'module-4/speech-to-text-whisper',
        'module-4/llm-cognitive-planning',
        'module-4/ros2-action-sequences',
        'module-4/simulation-environment',
        'module-4/capstone-project',
        'module-4/quickstart-vla',
        'module-4/learning-outcomes',
        'module-4/exercises-quizzes',
      ],
      collapsed: false,
    },
  ],
};

module.exports = sidebars;