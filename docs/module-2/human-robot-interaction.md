---
sidebar_position: 6
---

# Human-Robot Interaction

## Overview

Human-Robot Interaction (HRI) is a critical aspect of modern robotics, especially in applications involving humanoid robots. In this chapter, we'll explore how to create intuitive interfaces that allow humans to interact with robots effectively, both in simulation and in real-world applications. We'll focus on Unity-based interfaces that can visualize robot states and enable user control.

## Learning Outcomes

After completing this chapter, you will be able to:

- Design intuitive interfaces for robot control and monitoring
- Implement Unity-based HRI systems that connect to ROS 2
- Create visualization tools for robot state monitoring
- Develop user-friendly interfaces for commanding robot behaviors
- Implement safety features in HRI systems
- Integrate HRI interfaces with sensor data visualization

## Chapter Objectives

- Understand the principles of effective human-robot interaction
- Implement Unity interfaces for robot control
- Create real-time visualization of robot states
- Design safety-conscious interaction systems
- Integrate sensor data visualization into HRI interfaces
- Test HRI systems in simulation environments

## Principles of Human-Robot Interaction

### Intuitive Design

Effective HRI systems should be intuitive to users who may not be robotics experts. Key principles include:

1. **Predictability**: Robot behavior should be predictable based on user input
2. **Feedback**: Provide clear feedback about robot state and actions
3. **Simplicity**: Minimize cognitive load on the operator
4. **Consistency**: Maintain consistent interface paradigms
5. **Safety**: Always maintain safety as the primary concern

### Types of Human-Robot Interaction

Different interaction modalities include:

1. **Direct Control**: Manual control of robot movements
2. **Supervisory Control**: High-level command with autonomous execution
3. **Teaching**: Demonstrating desired behaviors to the robot
4. **Monitoring**: Observing robot state and performance
5. **Collaborative**: Shared control between human and robot

## Unity-Based HRI Interface Design

### Basic Interface Components

Unity's UI system provides the tools needed for effective HRI:

```csharp
using UnityEngine;
using UnityEngine.UI;
using Unity.Robotics.ROSTCPConnector;
using RosMessageTypes.Std;

public class HRIInterface : MonoBehaviour
{
    // UI Elements
    public Button emergencyStopButton;
    public Button homePositionButton;
    public Slider speedControl;
    public Toggle autonomousModeToggle;
    public Text robotStatusText;

    // ROS Connection
    private ROSConnection ros;

    // Robot state
    private bool isEmergencyStopped = false;
    private bool isAutonomousMode = false;

    void Start()
    {
        ros = ROSConnection.GetOrCreateInstance();

        // Initialize UI event handlers
        SetupUIEventHandlers();

        // Subscribe to robot status updates
        ros.Subscribe<RosMessageTypes.Std.Bool>(
            "robot/emergency_status",
            OnEmergencyStatusUpdate
        );

        ros.Subscribe<RosMessageTypes.Std.String>(
            "robot/current_behavior",
            OnBehaviorUpdate
        );
    }

    void SetupUIEventHandlers()
    {
        emergencyStopButton.onClick.AddListener(ToggleEmergencyStop);
        homePositionButton.onClick.AddListener(SendHomePositionCommand);
        speedControl.onValueChanged.AddListener(OnSpeedChanged);
        autonomousModeToggle.onValueChanged.AddListener(OnAutonomousModeChanged);
    }

    void ToggleEmergencyStop()
    {
        isEmergencyStopped = !isEmergencyStopped;

        // Send emergency stop command to robot
        var stopMsg = new RosMessageTypes.Std.Bool();
        stopMsg.data = isEmergencyStopped;

        ros.Publish("robot/emergency_stop", stopMsg);

        // Update UI
        emergencyStopButton.GetComponent<Image>().color =
            isEmergencyStopped ? Color.red : Color.white;
    }

    void SendHomePositionCommand()
    {
        if (isEmergencyStopped) return; // Don't allow movement when stopped

        // Send home position command
        var commandMsg = new RosMessageTypes.Std.String();
        commandMsg.data = "HOME_POSITION";

        ros.Publish("robot/command", commandMsg);
    }

    void OnSpeedChanged(float speedValue)
    {
        // Publish speed parameter to ROS
        var paramMsg = new RosMessageTypes.Std.Float32();
        paramMsg.data = speedValue;

        ros.Publish("robot/speed_param", paramMsg);
    }

    void OnAutonomousModeChanged(bool enabled)
    {
        isAutonomousMode = enabled;

        var modeMsg = new RosMessageTypes.Std.Bool();
        modeMsg.data = enabled;

        ros.Publish("robot/autonomous_mode", modeMsg);
    }

    void OnEmergencyStatusUpdate(RosMessageTypes.Std.Bool msg)
    {
        isEmergencyStopped = msg.data;

        // Update UI to reflect emergency status
        emergencyStopButton.GetComponent<Image>().color =
            isEmergencyStopped ? Color.red : Color.white;
    }

    void OnBehaviorUpdate(RosMessageTypes.Std.String msg)
    {
        robotStatusText.text = $"Current Behavior: {msg.data}";
    }
}
```

### Robot State Visualization

Effective HRI includes clear visualization of robot state:

```csharp
using UnityEngine;
using System.Collections.Generic;

public class RobotStateVisualizer : MonoBehaviour
{
    // Robot joint transforms
    public List<Transform> jointTransforms = new List<Transform>();
    public List<GameObject> jointHighlighters = new List<GameObject>();

    // Robot state data
    private Dictionary<string, float> jointPositions = new Dictionary<string, float>();
    private Vector3 robotPosition;
    private Quaternion robotOrientation;

    public void UpdateRobotState(
        Dictionary<string, float> positions,
        Vector3 position,
        Quaternion orientation)
    {
        jointPositions = positions;
        robotPosition = position;
        robotOrientation = orientation;

        // Update visualization
        UpdateJointVisuals();
        UpdateRobotPose();
    }

    void UpdateJointVisuals()
    {
        int index = 0;
        foreach (var jointPair in jointPositions)
        {
            if (index < jointTransforms.Count)
            {
                // Rotate joint based on position
                jointTransforms[index].Rotate(Vector3.right, jointPair.Value * Mathf.Rad2Deg);

                // Change highlight color based on joint stress
                float stressLevel = Mathf.Abs(jointPair.Value) / 1.57f; // Assuming 90 deg as max
                jointHighlighters[index].GetComponent<Renderer>().material.color =
                    Color.Lerp(Color.green, Color.red, stressLevel);
            }
            index++;
        }
    }

    void UpdateRobotPose()
    {
        transform.position = robotPosition;
        transform.rotation = robotOrientation;
    }

    // Visualize potential trajectories
    public void ShowTrajectory(List<Vector3> trajectoryPoints)
    {
        // Create visual indicators for the planned path
        foreach (Transform point in GetComponentsInChildren<Transform>())
        {
            if (point.CompareTag("TrajectoryPoint"))
            {
                DestroyImmediate(point.gameObject);
            }
        }

        for (int i = 0; i < trajectoryPoints.Count; i++)
        {
            GameObject point = GameObject.CreatePrimitive(PrimitiveType.Sphere);
            point.transform.SetParent(transform);
            point.transform.position = trajectoryPoints[i];
            point.transform.localScale = Vector3.one * 0.1f;
            point.tag = "TrajectoryPoint";

            // Color based on sequence
            float ratio = (float)i / trajectoryPoints.Count;
            point.GetComponent<Renderer>().material.color =
                Color.Lerp(Color.blue, Color.red, ratio);
        }
    }
}
```

## Sensor Data Integration in HRI

### Real-Time Sensor Visualization

Integrating sensor data into HRI interfaces provides crucial feedback:

```csharp
using UnityEngine;
using UnityEngine.UI;
using System.Collections.Generic;

public class SensorDataVisualizer : MonoBehaviour
{
    // UI Elements
    public Text distanceReadingsText;
    public Image lidarVisualization;
    public Text imuDataText;

    // Sensor data storage
    private List<float> lidarRanges = new List<float>();
    private Vector3 imuAngularVelocity;
    private Vector3 imuLinearAcceleration;
    private Vector3 imuOrientation;

    public void UpdateLidarData(List<float> ranges)
    {
        lidarRanges = ranges;

        // Update UI with distance readings
        string readings = "";
        for (int i = 0; i < Mathf.Min(ranges.Count, 10); i++) // Show first 10 readings
        {
            readings += $"Ray {i}: {ranges[i]:F2}m ";
        }
        distanceReadingsText.text = readings;

        // Update visualization (simplified)
        UpdateLidarVisualization();
    }

    public void UpdateIMUData(Vector3 orientation, Vector3 angularVel, Vector3 linearAccel)
    {
        imuOrientation = orientation;
        imuAngularVelocity = angularVel;
        imuLinearAcceleration = linearAccel;

        // Update UI text
        imuDataText.text =
            $"Orient: {orientation}\n" +
            $"Ang Vel: {angularVel}\n" +
            $"Lin Accel: {linearAccel}";
    }

    void UpdateLidarVisualization()
    {
        // Create a simple 2D visualization of lidar data
        // In a real implementation, this would draw rays or create a point cloud
        Texture2D texture = new Texture2D(256, 256);

        // Clear texture
        for (int x = 0; x < texture.width; x++)
        {
            for (int y = 0; y < texture.height; y++)
            {
                texture.SetPixel(x, y, Color.black);
            }
        }

        // Draw lidar points (simplified)
        int centerX = texture.width / 2;
        int centerY = texture.height / 2;

        for (int i = 0; i < lidarRanges.Count; i++)
        {
            float angle = (float)i / lidarRanges.Count * 2 * Mathf.PI;
            float distance = Mathf.Clamp(lidarRanges[i] * 10, 0, 100); // Scale for visualization

            int x = (int)(centerX + Mathf.Cos(angle) * distance);
            int y = (int)(centerY + Mathf.Sin(angle) * distance);

            if (x >= 0 && x < texture.width && y >= 0 && y < texture.height)
            {
                texture.SetPixel(x, y, Color.red);
            }
        }

        texture.Apply();
        lidarVisualization.material.mainTexture = texture;
    }
}
```

## Safety Systems in HRI

### Emergency Stop Integration

Safety is paramount in HRI systems:

```csharp
using UnityEngine;
using UnityEngine.UI;

public class SafetySystemUI : MonoBehaviour
{
    public Button emergencyStopButton;
    public Text safetyStatusText;
    public Slider proximityWarningSlider;
    public Color safeColor = Color.green;
    public Color warningColor = Color.yellow;
    public Color dangerColor = Color.red;

    private bool isEmergencyActive = false;
    private float lastKnownProximity = 10.0f; // Safe distance

    void Update()
    {
        // Update based on proximity sensor data
        UpdateSafetyIndicators();
    }

    public void UpdateProximityData(float distance)
    {
        lastKnownProximity = distance;

        // Update safety indicators
        UpdateSafetyIndicators();
    }

    void UpdateSafetyIndicators()
    {
        // Update proximity slider
        proximityWarningSlider.value = lastKnownProximity;

        // Change color based on proximity
        if (lastKnownProximity < 0.5f) // Less than 0.5m is dangerous
        {
            proximityWarningSlider.GetComponent<Image>().color = dangerColor;
            safetyStatusText.text = "DANGER: Too close!";
        }
        else if (lastKnownProximity < 2.0f) // Less than 2m is warning
        {
            proximityWarningSlider.GetComponent<Image>().color = warningColor;
            safetyStatusText.text = "WARNING: Approaching";
        }
        else // Safe distance
        {
            proximityWarningSlider.GetComponent<Image>().color = safeColor;
            safetyStatusText.text = "SAFE: Distance adequate";
        }
    }

    public void ActivateEmergencyStop()
    {
        if (!isEmergencyActive)
        {
            isEmergencyActive = true;

            // Send emergency stop command via ROS
            // Implementation would send message to robot
            Debug.Log("EMERGENCY STOP ACTIVATED!");

            // Update UI
            emergencyStopButton.GetComponent<Image>().color = dangerColor;
            safetyStatusText.text = "EMERGENCY STOP - SYSTEM HALTED";
        }
    }

    public void DeactivateEmergencyStop()
    {
        if (isEmergencyActive)
        {
            isEmergencyActive = false;

            // Send emergency stop release command via ROS
            Debug.Log("Emergency stop released");

            // Update UI
            emergencyStopButton.GetComponent<Image>().color = safeColor;
            safetyStatusText.text = "System operational";
        }
    }

    public void ToggleEmergencyStop()
    {
        if (isEmergencyActive)
        {
            DeactivateEmergencyStop();
        }
        else
        {
            ActivateEmergencyStop();
        }
    }
}
```

## Unity-ROS Bridge Implementation

### ROS TCP Connection Handler

A robust connection handler is essential for HRI:

```python
#!/usr/bin/env python3

"""
Unity-ROS Bridge Example

This example demonstrates how to create a bridge between Unity and ROS 2 for HRI.
"""

import rclpy
from rclpy.node import Node
from std_msgs.msg import Bool, String, Float32, UInt8
from sensor_msgs.msg import LaserScan, Imu
from geometry_msgs.msg import Twist, Pose
from builtin_interfaces.msg import Time
import socket
import threading
import json
import struct

class UnityBridgeNode(Node):
    def __init__(self):
        super().__init__('unity_bridge_node')

        # ROS publishers for Unity commands
        self.cmd_vel_publisher = self.create_publisher(
            Twist,
            'cmd_vel',
            10
        )

        self.emergency_stop_publisher = self.create_publisher(
            Bool,
            'emergency_stop',
            10
        )

        # ROS subscribers for robot data
        self.laser_subscriber = self.create_subscription(
            LaserScan,
            '/scan',
            self.laser_callback,
            10
        )

        self.imu_subscriber = self.create_subscription(
            Imu,
            '/imu/data',
            self.imu_callback,
            10
        )

        self.odom_subscriber = self.create_subscription(
            Pose,
            '/robot_pose',
            self.pose_callback,
            10
        )

        # Unity connection parameters
        self.unity_ip = '127.0.0.1'
        self.unity_port = 5005
        self.socket = None
        self.connected = False

        # Start Unity connection thread
        self.connection_thread = threading.Thread(target=self.connect_to_unity, daemon=True)
        self.connection_thread.start()

        self.get_logger().info('Unity bridge node initialized')

    def connect_to_unity(self):
        """
        Establish connection to Unity
        """
        while rclpy.ok():
            try:
                self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                self.socket.connect((self.unity_ip, self.unity_port))
                self.connected = True
                self.get_logger().info(f'Connected to Unity at {self.unity_ip}:{self.unity_port}')

                # Start listening for Unity messages
                self.listen_to_unity()

            except ConnectionRefusedError:
                self.get_logger().warn(f'Could not connect to Unity at {self.unity_ip}:{self.unity_port}')
                self.connected = False

            except Exception as e:
                self.get_logger().error(f'Connection error: {e}')
                self.connected = False

            # Retry connection every 5 seconds
            self.get_logger().info('Retrying Unity connection in 5 seconds...')
            import time
            time.sleep(5)

    def listen_to_unity(self):
        """
        Listen for messages from Unity and convert to ROS messages
        """
        while self.connected and rclpy.ok():
            try:
                # Receive message length
                length_data = self.socket.recv(4)
                if not length_data:
                    break

                message_length = struct.unpack('!I', length_data)[0]

                # Receive message data
                message_data = self.socket.recv(message_length)
                if not message_data:
                    break

                # Parse JSON message
                message = json.loads(message_data.decode('utf-8'))

                # Process message based on type
                self.process_unity_message(message)

            except Exception as e:
                self.get_logger().error(f'Error receiving message from Unity: {e}')
                self.connected = False
                break

    def process_unity_message(self, message):
        """
        Process incoming messages from Unity
        """
        msg_type = message.get('type', '')

        if msg_type == 'robot_command':
            # Process robot command from Unity
            self.handle_robot_command(message)
        elif msg_type == 'emergency_stop':
            # Process emergency stop from Unity
            self.handle_emergency_stop(message)
        elif msg_type == 'set_speed':
            # Process speed setting from Unity
            self.handle_set_speed(message)
        else:
            self.get_logger().warn(f'Unknown message type from Unity: {msg_type}')

    def handle_robot_command(self, message):
        """
        Handle robot movement commands from Unity
        """
        cmd_msg = Twist()
        cmd_msg.linear.x = message.get('linear_x', 0.0)
        cmd_msg.linear.y = message.get('linear_y', 0.0)
        cmd_msg.linear.z = message.get('linear_z', 0.0)
        cmd_msg.angular.x = message.get('angular_x', 0.0)
        cmd_msg.angular.y = message.get('angular_y', 0.0)
        cmd_msg.angular.z = message.get('angular_z', 0.0)

        self.cmd_vel_publisher.publish(cmd_msg)
        self.get_logger().info(f'Sent command to robot: {cmd_msg}')

    def handle_emergency_stop(self, message):
        """
        Handle emergency stop commands from Unity
        """
        stop_msg = Bool()
        stop_msg.data = message.get('activated', False)

        self.emergency_stop_publisher.publish(stop_msg)
        self.get_logger().info(f'Emergency stop: {stop_msg.data}')

    def handle_set_speed(self, message):
        """
        Handle speed parameter changes from Unity
        """
        speed_value = message.get('speed', 0.0)
        # In a real system, this would publish to a parameter server
        self.get_logger().info(f'Speed set to: {speed_value}')

    def laser_callback(self, msg):
        """
        Send laser scan data to Unity
        """
        if self.connected:
            try:
                laser_data = {
                    'type': 'laser_scan',
                    'ranges': [r if r != float('inf') else 10.0 for r in msg.ranges],
                    'angle_min': msg.angle_min,
                    'angle_max': msg.angle_max,
                    'angle_increment': msg.angle_increment,
                    'time_increment': msg.time_increment,
                    'scan_time': msg.scan_time,
                    'range_min': msg.range_min,
                    'range_max': msg.range_max
                }

                self.send_to_unity(laser_data)
            except Exception as e:
                self.get_logger().error(f'Error sending laser data to Unity: {e}')

    def imu_callback(self, msg):
        """
        Send IMU data to Unity
        """
        if self.connected:
            try:
                imu_data = {
                    'type': 'imu',
                    'orientation': {
                        'x': msg.orientation.x,
                        'y': msg.orientation.y,
                        'z': msg.orientation.z,
                        'w': msg.orientation.w
                    },
                    'angular_velocity': {
                        'x': msg.angular_velocity.x,
                        'y': msg.angular_velocity.y,
                        'z': msg.angular_velocity.z
                    },
                    'linear_acceleration': {
                        'x': msg.linear_acceleration.x,
                        'y': msg.linear_acceleration.y,
                        'z': msg.linear_acceleration.z
                    }
                }

                self.send_to_unity(imu_data)
            except Exception as e:
                self.get_logger().error(f'Error sending IMU data to Unity: {e}')

    def pose_callback(self, msg):
        """
        Send robot pose data to Unity
        """
        if self.connected:
            try:
                pose_data = {
                    'type': 'robot_pose',
                    'position': {
                        'x': msg.position.x,
                        'y': msg.position.y,
                        'z': msg.position.z
                    },
                    'orientation': {
                        'x': msg.orientation.x,
                        'y': msg.orientation.y,
                        'z': msg.orientation.z,
                        'w': msg.orientation.w
                    }
                }

                self.send_to_unity(pose_data)
            except Exception as e:
                self.get_logger().error(f'Error sending pose data to Unity: {e}')

    def send_to_unity(self, data):
        """
        Send data to Unity
        """
        try:
            # Serialize data to JSON
            json_data = json.dumps(data).encode('utf-8')

            # Send length first, then data
            length = struct.pack('!I', len(json_data))
            self.socket.send(length)
            self.socket.send(json_data)
        except Exception as e:
            self.get_logger().error(f'Error sending data to Unity: {e}')
            self.connected = False


def main(args=None):
    rclpy.init(args=args)
    unity_bridge = UnityBridgeNode()

    try:
        rclpy.spin(unity_bridge)
    except KeyboardInterrupt:
        unity_bridge.get_logger().info('Shutting down Unity bridge node...')
    finally:
        unity_bridge.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()