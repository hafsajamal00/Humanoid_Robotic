---
sidebar_position: 7
---

# Unity-ROS Integration

## Overview

Connecting Unity to ROS 2 enables powerful visualization and interaction capabilities for digital twin applications. This chapter covers the technical details of establishing and maintaining communication between Unity and ROS 2, including the Unity Robotics Package setup, TCP connection management, and message serialization protocols.

## Learning Outcomes

After completing this chapter, you will be able to:

- Set up the Unity Robotics Package for ROS 2 communication
- Establish and manage TCP connections between Unity and ROS 2
- Serialize and deserialize ROS messages for Unity communication
- Implement robust error handling for network interruptions
- Optimize communication for real-time performance
- Troubleshoot common integration issues

## Chapter Objectives

- Configure Unity for ROS 2 communication using TCP/IP
- Implement message serialization protocols between Unity and ROS 2
- Create reliable connection management systems
- Optimize network performance for real-time robotics applications
- Implement error handling and recovery mechanisms

## Unity Robotics Package Setup

### Installation and Configuration

The Unity Robotics Package provides the foundation for ROS integration:

1. **Install Unity Robotics Package**:
   - Open Unity Package Manager (Window → Package Manager)
   - Install "ROS TCP Connector" from the Unity Robotics suite
   - Optionally install "Unity Simulation" for advanced features

2. **Verify Installation**:
   - Check that `Unity.Robotics.ROSTCPConnector` namespace is available
   - Verify sample scenes are accessible

### Basic Connection Setup

```csharp
using UnityEngine;
using Unity.Robotics.ROSTCPConnector;

public class UnityRosConnection : MonoBehaviour
{
    [SerializeField] private string rosIPAddress = "127.0.0.1";
    [SerializeField] private int rosPort = 10000;

    private ROSConnection rosConnection;

    void Start()
    {
        // Get or create ROS connection instance
        rosConnection = ROSConnection.GetOrCreateInstance();

        // Set ROS bridge address
        rosConnection.rosIPAddress = rosIPAddress;
        rosConnection.rosPort = rosPort;

        // Register publishers and subscribers
        rosConnection.RegisterPublisher<Unity.Robotics.ROSTCPConnector.MessageTypes.Std.MsgString>("chatter");
        rosConnection.Subscribe<Unity.Robotics.ROSTCPConnector.MessageTypes.Std.MsgString>("chatter", OnChatterMessage);

        Debug.Log($"Connected to ROS at {rosIPAddress}:{rosPort}");
    }

    void OnChatterMessage(Unity.Robotics.ROSTCPConnector.MessageTypes.Std.MsgString msg)
    {
        Debug.Log($"Received from ROS: {msg.data}");
    }
}
```

## TCP Communication Protocol

### Message Serialization

The Unity ROS TCP Connector serializes ROS messages into JSON format for transmission:

```csharp
using Newtonsoft.Json;

public class MessageSerializer
{
    public static string SerializeMessage<T>(T message)
    {
        // Serialize message to JSON string
        return JsonConvert.SerializeObject(message, Formatting.None);
    }

    public static T DeserializeMessage<T>(string jsonString)
    {
        // Deserialize JSON string to message object
        return JsonConvert.DeserializeObject<T>(jsonString);
    }
}
```

### Custom Message Types

For complex message types, you may need to define custom classes:

```csharp
using System;
using Unity.Robotics.ROSTCPConnector.MessageTypes;

namespace Unity.Robotics.ROSTCPConnector.MessageTypes
{
    [Serializable]
    public class CustomRobotState : Message
    {
        public const string k_RosMessageName = "custom_robot_msgs/RobotState";
        public override string RosMessageName => k_RosMessageName;

        public float[] joint_positions;
        public float[] joint_velocities;
        public float[] joint_efforts;
        public string[] joint_names;
        public float battery_level;
        public bool is_charging;

        public CustomRobotState()
        {
            joint_positions = new float[0];
            joint_velocities = new float[0];
            joint_efforts = new float[0];
            joint_names = new string[0];
            battery_level = 100.0f;
            is_charging = false;
        }
    }
}
```

## Connection Management

### Robust Connection Handling

Implement proper connection management to handle network interruptions:

```csharp
using UnityEngine;
using Unity.Robotics.ROSTCPConnector;
using System.Collections;

public class RobustConnectionManager : MonoBehaviour
{
    [SerializeField] private string rosIPAddress = "127.0.0.1";
    [SerializeField] private int rosPort = 10000;
    [SerializeField] private float reconnectInterval = 2.0f;

    private ROSConnection rosConnection;
    private bool isConnected = false;
    private Coroutine reconnectionRoutine;

    void Start()
    {
        InitializeConnection();
    }

    void InitializeConnection()
    {
        rosConnection = ROSConnection.GetOrCreateInstance();
        rosConnection.rosIPAddress = rosIPAddress;
        rosConnection.rosPort = rosPort;

        // Subscribe to connection events
        rosConnection.onConnectionStarted += OnConnectionStarted;
        rosConnection.onConnectionEnded += OnConnectionEnded;

        // Attempt to establish connection
        AttemptConnection();
    }

    void AttemptConnection()
    {
        StartCoroutine(ConnectionAttemptCoroutine());
    }

    IEnumerator ConnectionAttemptCoroutine()
    {
        yield return new WaitForSeconds(0.1f); // Brief delay before attempting connection

        // Register publishers/subscribers
        rosConnection.RegisterPublisher<Unity.Robotics.ROSTCPConnector.MessageTypes.Std.MsgString>("unity_status");

        Debug.Log($"Attempting to connect to ROS at {rosIPAddress}:{rosPort}");
    }

    void OnConnectionStarted()
    {
        isConnected = true;
        Debug.Log("Connected to ROS successfully");

        // Cancel reconnection attempts if they were happening
        if (reconnectionRoutine != null)
        {
            StopCoroutine(reconnectionRoutine);
            reconnectionRoutine = null;
        }

        // Send connection status message
        SendStatusMessage("Connected to Unity");
    }

    void OnConnectionEnded()
    {
        isConnected = false;
        Debug.LogWarning("Disconnected from ROS");

        // Start reconnection routine
        if (reconnectionRoutine == null)
        {
            reconnectionRoutine = StartCoroutine(ReconnectionRoutine());
        }
    }

    IEnumerator ReconnectionRoutine()
    {
        while (!isConnected)
        {
            Debug.Log("Attempting to reconnect to ROS...");
            InitializeConnection(); // This will trigger a new connection attempt

            yield return new WaitForSeconds(reconnectInterval);
        }

        reconnectionRoutine = null;
    }

    public void SendStatusMessage(string status)
    {
        if (isConnected)
        {
            var statusMsg = new Unity.Robotics.ROSTCPConnector.MessageTypes.Std.MsgString();
            statusMsg.data = status;

            rosConnection.Publish("unity_status", statusMsg);
        }
        else
        {
            Debug.LogWarning("Cannot send status message - not connected to ROS");
        }
    }

    void OnDestroy()
    {
        // Clean up connection
        if (rosConnection != null)
        {
            rosConnection.onConnectionStarted -= OnConnectionStarted;
            rosConnection.onConnectionEnded -= OnConnectionEnded;
        }
    }
}
```

## Message Mapping Between Unity and ROS

### Coordinate System Conversion

Unity uses a left-handed coordinate system while ROS uses a right-handed system:

```csharp
using UnityEngine;

public class CoordinateConverter
{
    /// <summary>
    /// Convert ROS coordinates (right-handed) to Unity coordinates (left-handed)
    /// </summary>
    public static Vector3 RosToUnity(Vector3 rosCoord)
    {
        // Flip Z-axis to convert from right-handed to left-handed
        return new Vector3(rosCoord.x, rosCoord.y, -rosCoord.z);
    }

    /// <summary>
    /// Convert Unity coordinates (left-handed) to ROS coordinates (right-handed)
    /// </summary>
    public static Vector3 UnityToRos(Vector3 unityCoord)
    {
        // Flip Z-axis to convert from left-handed to right-handed
        return new Vector3(unityCoord.x, unityCoord.y, -unityCoord.z);
    }

    /// <summary>
    /// Convert ROS orientation (quaternion) to Unity orientation
    /// </summary>
    public static Quaternion RosToUnity(Quaternion rosQuat)
    {
        // Convert quaternion from right-handed to left-handed
        return new Quaternion(rosQuat.x, rosQuat.y, -rosQuat.z, rosQuat.w);
    }

    /// <summary>
    /// Convert Unity orientation to ROS orientation
    /// </summary>
    public static Quaternion UnityToRos(Quaternion unityQuat)
    {
        // Convert quaternion from left-handed to right-handed
        return new Quaternion(unityQuat.x, unityQuat.y, -unityQuat.z, unityQuat.w);
    }
}
```

## Performance Optimization

### Message Throttling

To maintain real-time performance, implement message throttling:

```csharp
using UnityEngine;
using System.Collections.Generic;

public class MessageThrottler : MonoBehaviour
{
    [System.Serializable]
    public class ThrottleSettings
    {
        public string topicName;
        [Tooltip("Maximum messages per second")]
        public float maxFrequency = 10.0f;
        public float interval => 1.0f / maxFrequency;
    }

    [SerializeField] private List<ThrottleSettings> throttleSettings = new List<ThrottleSettings>();
    private Dictionary<string, float> lastPublishTimes = new Dictionary<string, float>();

    public bool ShouldPublish(string topicName)
    {
        // Find throttle settings for this topic
        ThrottleSettings settings = throttleSettings.Find(s => s.topicName == topicName);

        if (settings == null)
        {
            // No throttling specified, allow publishing
            return true;
        }

        float currentTime = Time.time;
        float lastTime;

        if (!lastPublishTimes.TryGetValue(topicName, out lastTime))
        {
            // First time publishing to this topic
            lastPublishTimes[topicName] = currentTime;
            return true;
        }

        // Check if enough time has passed since last publication
        if (currentTime - lastTime >= settings.interval)
        {
            lastPublishTimes[topicName] = currentTime;
            return true;
        }

        return false;
    }

    public void PublishWithThrottle<T>(ROSConnection rosConnection, string topicName, T message)
    {
        if (ShouldPublish(topicName))
        {
            rosConnection.Publish(topicName, message);
        }
    }
}
```

### Data Compression

For large data sets like point clouds, implement compression:

```csharp
using System.IO;
using System.IO.Compression;

public class DataCompressor
{
    public static byte[] Compress(byte[] data)
    {
        using (var output = new MemoryStream())
        {
            using (var gzip = new GZipStream(output, CompressionMode.Compress))
            {
                gzip.Write(data, 0, data.Length);
            }
            return output.ToArray();
        }
    }

    public static byte[] Decompress(byte[] data)
    {
        using (var input = new MemoryStream(data))
        {
            using (var gzip = new GZipStream(input, CompressionMode.Decompress))
            {
                using (var output = new MemoryStream())
                {
                    gzip.CopyTo(output);
                    return output.ToArray();
                }
            }
        }
    }
}
```

## Integration Patterns

### Publisher-Subscriber Pattern

Implement proper publisher-subscriber patterns for clean architecture:

```csharp
using UnityEngine;
using System.Collections.Generic;

public class RobotStatePublisher : MonoBehaviour
{
    [SerializeField] private string robotName = "my_robot";
    [SerializeField] private float publishRate = 30.0f; // Hz

    private ROSConnection rosConnection;
    private float publishInterval;
    private float lastPublishTime;

    void Start()
    {
        rosConnection = ROSConnection.GetOrCreateInstance();
        publishInterval = 1.0f / publishRate;
        lastPublishTime = Time.time;

        // Register publisher
        rosConnection.RegisterPublisher<Unity.Robotics.ROSTCPConnector.MessageTypes.Sensor.JointStates>(
            $"{robotName}/joint_states"
        );
    }

    void Update()
    {
        if (Time.time - lastPublishTime >= publishInterval)
        {
            PublishRobotState();
            lastPublishTime = Time.time;
        }
    }

    void PublishRobotState()
    {
        var jointStates = CreateJointStateMessage();
        rosConnection.Publish($"{robotName}/joint_states", jointStates);
    }

    Unity.Robotics.ROSTCPConnector.MessageTypes.Sensor.JointStates CreateJointStateMessage()
    {
        // Create and populate joint state message
        var msg = new Unity.Robotics.ROSTCPConnector.MessageTypes.Sensor.JointStates();

        // In a real implementation, you'd populate this with actual joint data
        msg.name = new string[] { "joint1", "joint2", "joint3" };
        msg.position = new double[] { 0.0, 0.0, 0.0 };
        msg.velocity = new double[] { 0.0, 0.0, 0.0 };
        msg.effort = new double[] { 0.0, 0.0, 0.0 };

        return msg;
    }
}
```

### Service Client Pattern

For request-response communication:

```csharp
using UnityEngine;
using System.Collections;
using Unity.Robotics.ROSTCPConnector.ROSGeometry;

public class RobotServiceClient : MonoBehaviour
{
    [SerializeField] private string serviceName = "/robot_move_to_pose";

    private ROSConnection rosConnection;

    void Start()
    {
        rosConnection = ROSConnection.GetOrCreateInstance();
    }

    public void MoveToPose(Vector3 position, Quaternion orientation)
    {
        // Create service request message
        var request = CreateMoveRequest(position, orientation);

        // Call the service
        StartCoroutine(CallMoveService(request));
    }

    IEnumerator CallMoveService(object request)
    {
        // In a real implementation, you'd call the ROS service
        // This is a placeholder showing the pattern
        yield return new WaitForSeconds(0.1f);

        Debug.Log("Service call completed");
    }

    object CreateMoveRequest(Vector3 position, Quaternion orientation)
    {
        // Create and populate service request
        // This would be specific to your service definition
        return new { };
    }
}
```

## Error Handling and Diagnostics

### Connection Diagnostics

Implement diagnostic tools to monitor connection health:

```csharp
using UnityEngine;
using System.Collections.Generic;

public class ConnectionDiagnostics : MonoBehaviour
{
    [SerializeField] private bool enableLogging = true;
    [SerializeField] private float diagnosticsInterval = 1.0f;

    private ROSConnection rosConnection;
    private float lastDiagnosticsTime;
    private List<float> messageRates = new List<float>();
    private int messageCount = 0;

    void Start()
    {
        rosConnection = ROSConnection.GetOrCreateInstance();
        lastDiagnosticsTime = Time.time;
    }

    void Update()
    {
        messageCount++; // Count messages received/sent

        if (Time.time - lastDiagnosticsTime >= diagnosticsInterval)
        {
            LogDiagnostics();
            lastDiagnosticsTime = Time.time;
        }
    }

    void LogDiagnostics()
    {
        float currentRate = messageCount / diagnosticsInterval;
        messageRates.Add(currentRate);

        // Keep only last 10 measurements
        if (messageRates.Count > 10)
        {
            messageRates.RemoveAt(0);
        }

        if (enableLogging)
        {
            float avgRate = 0;
            foreach (float rate in messageRates)
            {
                avgRate += rate;
            }
            avgRate /= messageRates.Count;

            Debug.Log($"Connection Diagnostics - " +
                     $"Current Rate: {currentRate:F1} msg/s, " +
                     $"Average Rate: {avgRate:F1} msg/s, " +
                     $"Message Count: {messageCount}");
        }

        messageCount = 0;
    }
}
```

## Troubleshooting Common Issues

### Connection Problems

1. **Firewall Issues**: Check that ROS bridge ports are open
2. **IP Address Mismatch**: Verify Unity and ROS nodes have correct IPs
3. **Port Conflicts**: Ensure ports are not used by other applications
4. **Network Latency**: High latency can cause timeouts

### Message Serialization Issues

1. **Type Mismatches**: Ensure message types match between Unity and ROS
2. **Missing Fields**: Verify all required fields are populated
3. **Serialization Format**: Confirm JSON format matches expectations

### Performance Issues

1. **High Message Rates**: Implement throttling for frequent updates
2. **Large Data Sets**: Use compression for bulk data transmission
3. **UI Thread Blocking**: Perform heavy operations on background threads

## Summary

In this chapter, we've covered:

1. Setting up the Unity Robotics Package for ROS 2 communication
2. Establishing and managing TCP connections
3. Implementing message serialization protocols
4. Creating robust connection management systems
5. Optimizing communication for real-time performance
6. Implementing error handling and diagnostic tools
7. Troubleshooting common integration issues

Unity-ROS integration enables powerful visualization and interaction capabilities for digital twin applications. By following the patterns and best practices outlined in this chapter, you can create reliable, high-performance connections between Unity and ROS 2 systems.

In the next chapter, we'll explore sensor simulation in detail, building on the integration concepts learned here to visualize sensor data in Unity environments.