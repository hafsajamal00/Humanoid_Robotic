---
sidebar_position: 7
---

# Sensor Simulation

## Overview

Simulating realistic sensors is a critical component of digital twin systems for humanoid robotics. In this chapter, we'll explore how to create accurate sensor simulations for LiDAR, IMU, cameras, and other sensors that robots use to perceive their environment. We'll cover the principles of sensor modeling, ROS 2 message standards, and how to integrate sensor data with Unity visualization.

## Learning Outcomes

After completing this chapter, you will be able to:

- Implement realistic sensor simulations following ROS 2 message standards
- Create LiDAR, IMU, and camera sensor models with appropriate noise and characteristics
- Integrate sensor simulation with Gazebo physics and Unity visualization
- Process and visualize sensor data streams in real-time
- Understand sensor fusion concepts for perception systems
- Validate sensor simulation against real-world sensor characteristics

## Chapter Objectives

- Understand the fundamentals of sensor modeling in simulation
- Implement various sensor types using Gazebo plugins
- Create ROS 2 compliant sensor message publishers
- Visualize sensor data in Unity environments
- Process sensor data streams for perception algorithms
- Optimize sensor simulation for real-time performance

## Introduction to Sensor Simulation

### Why Simulate Sensors?

In digital twin applications for robotics, sensor simulation serves several critical purposes:

1. **Development and Testing**: Test perception algorithms without physical hardware
2. **Algorithm Validation**: Validate robot behaviors in diverse scenarios
3. **Training**: Train perception and navigation systems in safe environments
4. **Debugging**: Isolate and troubleshoot sensor-related issues
5. **Cost Reduction**: Minimize dependence on expensive physical sensors

### Types of Sensors in Robotics

Common sensors in humanoid robotics include:

- **LiDAR**: Light Detection and Ranging for 3D mapping and obstacle detection
- **Cameras**: Visual information for object recognition and navigation
- **IMU**: Inertial Measurement Unit for orientation and acceleration
- **Force/Torque**: Joint forces and contact detection
- **GPS**: Global positioning (for outdoor robots)
- **Encoders**: Joint position and velocity feedback

## LiDAR Simulation

### LiDAR Physics and Characteristics

LiDAR sensors emit laser pulses and measure the time it takes for reflections to return, calculating distances. Key characteristics include:

- **Range**: Maximum and minimum detection distances
- **Resolution**: Angular resolution of the scanning pattern
- **Accuracy**: Precision of distance measurements
- **Field of View**: Angular coverage of the sensor
- **Update Rate**: Frequency of scan publications

### Implementing LiDAR Simulation in Gazebo

Gazebo provides plugins for LiDAR simulation:

```xml
<!-- Example LiDAR sensor configuration in URDF/SDF -->
<gazebo reference="lidar_link">
  <sensor name="lidar_sensor" type="ray">
    <always_on>true</always_on>
    <update_rate>10</update_rate>
    <ray>
      <scan>
        <horizontal>
          <samples>360</samples>
          <resolution>1</resolution>
          <min_angle>-3.14159</min_angle>  <!-- -π radians -->
          <max_angle>3.14159</max_angle>   <!-- π radians -->
        </horizontal>
      </scan>
      <range>
        <min>0.1</min>
        <max>30.0</max>
        <resolution>0.01</resolution>
      </range>
    </ray>
    <plugin name="lidar_controller" filename="libgazebo_ros_ray_sensor.so">
      <ros>
        <namespace>/lidar</namespace>
        <remapping>~/out:=scan</remapping>
      </ros>
      <output_type>sensor_msgs/LaserScan</output_type>
      <frame_name>lidar_link</frame_name>
    </plugin>
  </sensor>
</gazebo>
```

### LiDAR Simulation in Python

```python
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Point
import math
import numpy as np

class LidarSimulator(Node):
    def __init__(self):
        super().__init__('lidar_simulator')

        # Publisher for LiDAR data
        self.lidar_publisher = self.create_publisher(
            LaserScan,
            '/scan',
            10
        )

        # Parameters for LiDAR simulation
        self.angle_min = -math.pi  # -180 degrees
        self.angle_max = math.pi   # 180 degrees
        self.angle_increment = math.pi / 180  # 1 degree increments
        self.scan_time = 0.1  # 10 Hz
        self.range_min = 0.1
        self.range_max = 30.0

        # Timer for LiDAR publishing
        self.lidar_timer = self.create_timer(0.1, self.publish_lidar_scan)

        self.get_logger().info('LiDAR simulator initialized')

    def create_lidar_scan(self):
        """
        Create a simulated LiDAR scan based on environment
        """
        num_beams = int((self.angle_max - self.angle_min) / self.angle_increment)

        # Create sample ranges (in a real implementation, these would come from Gazebo simulation)
        ranges = []

        for i in range(num_beams):
            angle = self.angle_min + i * self.angle_increment

            # Simulate a circular obstacle at (5, 0) with radius 1
            obstacle_distance = math.sqrt((5 - math.cos(angle))**2 + (0 - math.sin(angle))**2)

            # Add some noise to make it more realistic
            noise = np.random.normal(0, 0.02)  # 2cm standard deviation
            range_value = min(obstacle_distance + noise, self.range_max)

            # Ensure range is within valid bounds
            if range_value < self.range_min:
                range_value = float('inf')  # Indicate invalid measurement
            elif range_value > self.range_max:
                range_value = float('inf')  # Indicate max range reached

            ranges.append(range_value)

        return ranges

    def publish_lidar_scan(self):
        """
        Publish simulated LiDAR scan
        """
        scan_msg = LaserScan()

        # Set header
        scan_msg.header.stamp = self.get_clock().now().to_msg()
        scan_msg.header.frame_id = 'lidar_link'

        # Set scan parameters
        scan_msg.angle_min = self.angle_min
        scan_msg.angle_max = self.angle_max
        scan_msg.angle_increment = self.angle_increment
        scan_msg.time_increment = 0.0
        scan_msg.scan_time = self.scan_time
        scan_msg.range_min = self.range_min
        scan_msg.range_max = self.range_max

        # Create and set ranges
        scan_msg.ranges = self.create_lidar_scan()

        # Publish the scan
        self.lidar_publisher.publish(scan_msg)

        self.get_logger().info(f'Published LiDAR scan with {len(scan_msg.ranges)} beams')


def main(args=None):
    rclpy.init(args=args)
    lidar_sim = LidarSimulator()

    try:
        rclpy.spin(lidar_sim)
    except KeyboardInterrupt:
        pass
    finally:
        lidar_sim.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
```

## IMU Simulation

### IMU Physics and Characteristics

An Inertial Measurement Unit (IMU) combines accelerometers, gyroscopes, and sometimes magnetometers to provide:

- **Orientation**: Roll, pitch, and yaw angles
- **Angular Velocity**: Rate of rotation around axes
- **Linear Acceleration**: Acceleration along axes
- **Magnetic Field**: Direction of magnetic north (when magnetometer is present)

### Implementing IMU Simulation

```python
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Imu
from geometry_msgs.msg import Vector3
import math
import numpy as np

class ImuSimulator(Node):
    def __init__(self):
        super().__init__('imu_simulator')

        # Publisher for IMU data
        self.imu_publisher = self.create_publisher(
            Imu,
            '/imu/data',
            10
        )

        # IMU parameters
        self.roll = 0.0
        self.pitch = 0.0
        self.yaw = 0.0

        # Simulate motion
        self.time_offset = 0.0

        # Timer for IMU publishing
        self.imu_timer = self.create_timer(0.01, self.publish_imu_data)  # 100 Hz

        self.get_logger().info('IMU simulator initialized')

    def quaternion_from_euler(self, roll, pitch, yaw):
        """
        Convert Euler angles to quaternion
        """
        cy = math.cos(yaw * 0.5)
        sy = math.sin(yaw * 0.5)
        cp = math.cos(pitch * 0.5)
        sp = math.sin(pitch * 0.5)
        cr = math.cos(roll * 0.5)
        sr = math.sin(roll * 0.5)

        w = cr * cp * cy + sr * sp * sy
        x = sr * cp * cy - cr * sp * sy
        y = cr * sp * cy + sr * cp * sy
        z = cr * cp * sy - sr * sp * cy

        return w, x, y, z

    def publish_imu_data(self):
        """
        Publish simulated IMU data
        """
        imu_msg = Imu()

        # Set header
        imu_msg.header.stamp = self.get_clock().now().to_msg()
        imu_msg.header.frame_id = 'imu_link'

        # Simulate changing orientation (oscillating motion)
        self.time_offset += 0.01  # Increment based on timer rate

        # Create oscillating motion
        self.roll = 0.1 * math.sin(self.time_offset * 2)  # Small roll oscillation
        self.pitch = 0.05 * math.cos(self.time_offset * 1.5)  # Small pitch oscillation
        self.yaw += 0.01  # Slow yaw rotation

        # Add noise to measurements
        noise_scale = 0.001
        roll_noise = np.random.normal(0, noise_scale)
        pitch_noise = np.random.normal(0, noise_scale)
        yaw_noise = np.random.normal(0, noise_scale)

        noisy_roll = self.roll + roll_noise
        noisy_pitch = self.pitch + pitch_noise
        noisy_yaw = self.yaw + yaw_noise

        # Convert to quaternion
        w, x, y, z = self.quaternion_from_euler(noisy_roll, noisy_pitch, noisy_yaw)
        imu_msg.orientation.w = w
        imu_msg.orientation.x = x
        imu_msg.orientation.y = y
        imu_msg.orientation.z = z

        # Simulate angular velocity (derivative of orientation)
        imu_msg.angular_velocity.x = 0.2 * math.cos(self.time_offset * 2)  # Derivative of roll
        imu_msg.angular_velocity.y = -0.075 * math.sin(self.time_offset * 1.5)  # Derivative of pitch
        imu_msg.angular_velocity.z = 0.01  # Constant yaw rate

        # Add noise to angular velocity
        imu_msg.angular_velocity.x += np.random.normal(0, 0.001)
        imu_msg.angular_velocity.y += np.random.normal(0, 0.001)
        imu_msg.angular_velocity.z += np.random.normal(0, 0.001)

        # Simulate linear acceleration (due to gravity and motion)
        imu_msg.linear_acceleration.x = 9.81 * math.sin(self.pitch)  # Gravity effect
        imu_msg.linear_acceleration.y = -9.81 * math.sin(self.roll)  # Gravity effect
        imu_msg.linear_acceleration.z = 9.81 * math.cos(self.roll) * math.cos(self.pitch)  # Gravity effect

        # Add some motion acceleration
        imu_msg.linear_acceleration.x += 0.1 * math.cos(self.time_offset * 3)
        imu_msg.linear_acceleration.y += 0.1 * math.sin(self.time_offset * 3)
        imu_msg.linear_acceleration.z += 0.05 * math.sin(self.time_offset * 2)

        # Add noise to linear acceleration
        imu_msg.linear_acceleration.x += np.random.normal(0, 0.01)
        imu_msg.linear_acceleration.y += np.random.normal(0, 0.01)
        imu_msg.linear_acceleration.z += np.random.normal(0, 0.01)

        # Set covariance matrices (information about measurement uncertainty)
        # Orientation covariance (high uncertainty assumed for orientation)
        imu_msg.orientation_covariance = [0.01, 0.0, 0.0,
                                         0.0, 0.01, 0.0,
                                         0.0, 0.0, 0.01]

        # Angular velocity covariance
        imu_msg.angular_velocity_covariance = [0.001, 0.0, 0.0,
                                              0.0, 0.001, 0.0,
                                              0.0, 0.0, 0.001]

        # Linear acceleration covariance
        imu_msg.linear_acceleration_covariance = [0.01, 0.0, 0.0,
                                                0.0, 0.01, 0.0,
                                                0.0, 0.0, 0.01]

        # Publish the IMU data
        self.imu_publisher.publish(imu_msg)

        self.get_logger().info(f'Published IMU data: RPY=({self.roll:.3f}, {self.pitch:.3f}, {self.yaw:.3f})')


def main(args=None):
    rclpy.init(args=args)
    imu_sim = ImuSimulator()

    try:
        rclpy.spin(imu_sim)
    except KeyboardInterrupt:
        pass
    finally:
        imu_sim.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
```

## Camera Simulation

### Camera Models and Parameters

Camera sensors in simulation require consideration of:

- **Resolution**: Width and height of the image
- **Field of View**: Horizontal and vertical viewing angles
- **Projection Model**: Pinhole camera model parameters
- **Noise**: Image noise, distortion, and artifacts

### Implementing Camera Simulation

```python
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image, CameraInfo
from cv_bridge import CvBridge
import numpy as np
import cv2

class CameraSimulator(Node):
    def __init__(self):
        super().__init__('camera_simulator')

        # Publisher for camera image
        self.image_publisher = self.create_publisher(
            Image,
            '/camera/image_raw',
            10
        )

        # Publisher for camera info
        self.info_publisher = self.create_publisher(
            CameraInfo,
            '/camera/camera_info',
            10
        )

        # Camera parameters
        self.width = 640
        self.height = 480
        self.fps = 30

        # CV Bridge for converting between ROS and OpenCV formats
        self.cv_bridge = CvBridge()

        # Timer for camera publishing
        self.camera_timer = self.create_timer(1.0/self.fps, self.publish_camera_image)

        self.get_logger().info('Camera simulator initialized')

    def create_test_image(self):
        """
        Create a test image for camera simulation
        """
        # Create a blank image
        img = np.zeros((self.height, self.width, 3), dtype=np.uint8)

        # Add some test patterns
        # Draw a grid
        for i in range(0, self.width, 50):
            cv2.line(img, (i, 0), (i, self.height), (50, 50, 50), 1)
        for i in range(0, self.height, 50):
            cv2.line(img, (0, i), (self.width, i), (50, 50, 50), 1)

        # Draw some colored shapes
        cv2.rectangle(img, (100, 100), (200, 200), (255, 0, 0), -1)  # Blue square
        cv2.circle(img, (300, 150), 50, (0, 255, 0), -1)  # Green circle
        cv2.ellipse(img, (450, 150), (60, 40), 0, 0, 360, (0, 0, 255), -1)  # Red ellipse

        # Add some noise to make it more realistic
        noise = np.random.normal(0, 10, img.shape).astype(np.int16)
        img = np.clip(img.astype(np.int16) + noise, 0, 255).astype(np.uint8)

        return img

    def publish_camera_image(self):
        """
        Publish simulated camera image
        """
        # Create test image
        test_img = self.create_test_image()

        # Convert OpenCV image to ROS Image message
        img_msg = self.cv_bridge.cv2_to_imgmsg(test_img, encoding='bgr8')
        img_msg.header.stamp = self.get_clock().now().to_msg()
        img_msg.header.frame_id = 'camera_link'

        # Publish image
        self.image_publisher.publish(img_msg)

        # Create and publish camera info
        self.publish_camera_info()

        self.get_logger().info(f'Published camera image: {self.width}x{self.height}')

    def publish_camera_info(self):
        """
        Publish camera information
        """
        info_msg = CameraInfo()
        info_msg.header.stamp = self.get_clock().now().to_msg()
        info_msg.header.frame_id = 'camera_link'

        # Image dimensions
        info_msg.width = self.width
        info_msg.height = self.height

        # Camera intrinsic parameters (for a typical webcam)
        # These would be calibrated values in a real system
        fx = self.width / (2 * math.tan(math.radians(60) / 2))  # Approximate focal length
        fy = fx  # Square pixels
        cx = self.width / 2  # Principal point x
        cy = self.height / 2  # Principal point y

        info_msg.k = [fx, 0.0, cx,
                      0.0, fy, cy,
                      0.0, 0.0, 1.0]

        # Distortion coefficients (assuming no distortion for simplicity)
        info_msg.d = [0.0, 0.0, 0.0, 0.0, 0.0]

        # Rectification matrix (identity for monocular camera)
        info_msg.r = [1.0, 0.0, 0.0,
                      0.0, 1.0, 0.0,
                      0.0, 0.0, 1.0]

        # Projection matrix
        info_msg.p = [fx, 0.0, cx, 0.0,
                      0.0, fy, cy, 0.0,
                      0.0, 0.0, 1.0, 0.0]

        self.info_publisher.publish(info_msg)


def main(args=None):
    rclpy.init(args=args)
    camera_sim = CameraSimulator()

    try:
        rclpy.spin(camera_sim)
    except KeyboardInterrupt:
        pass
    finally:
        camera_sim.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
```

## Sensor Data Processing and Visualization

### Processing Sensor Data Streams

Once sensor data is published, it needs to be processed for various applications:

```python
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan, Imu, Image
from geometry_msgs.msg import Point
from cv_bridge import CvBridge
import numpy as np
import math

class SensorProcessor(Node):
    def __init__(self):
        super().__init__('sensor_processor')

        # Subscribers for sensor data
        self.lidar_subscriber = self.create_subscription(
            LaserScan,
            '/scan',
            self.lidar_callback,
            10
        )

        self.imu_subscriber = self.create_subscription(
            Imu,
            '/imu/data',
            self.imu_callback,
            10
        )

        self.camera_subscriber = self.create_subscription(
            Image,
            '/camera/image_raw',
            self.camera_callback,
            10
        )

        # Publisher for processed data
        self.obstacle_publisher = self.create_publisher(
            Point,
            '/nearest_obstacle',
            10
        )

        # CV Bridge for image processing
        self.cv_bridge = CvBridge()

        self.get_logger().info('Sensor processor initialized')

    def lidar_callback(self, msg):
        """
        Process LiDAR data to detect nearest obstacles
        """
        # Find the nearest obstacle in the forward direction (+/- 30 degrees)
        forward_start_idx = int((2 * math.pi / 3) / msg.angle_increment)  # 120 deg
        forward_end_idx = int((4 * math.pi / 3) / msg.angle_increment)    # 240 deg

        if forward_start_idx < len(msg.ranges) and forward_end_idx < len(msg.ranges):
            forward_ranges = msg.ranges[forward_start_idx:forward_end_idx]

            # Filter out invalid measurements
            valid_ranges = [r for r in forward_ranges if r != float('inf') and not math.isnan(r)]

            if valid_ranges:
                min_range = min(valid_ranges)
                min_idx = forward_ranges.index(min(valid_ranges))

                # Calculate angle of nearest obstacle
                obstacle_angle = msg.angle_min + (forward_start_idx + min_idx) * msg.angle_increment

                # Create obstacle point in robot's frame
                obstacle_point = Point()
                obstacle_point.x = min_range * math.cos(obstacle_angle)
                obstacle_point.y = min_range * math.sin(obstacle_angle)
                obstacle_point.z = 0.0  # Assume obstacle is on ground plane

                # Publish nearest obstacle
                self.obstacle_publisher.publish(obstacle_point)

                self.get_logger().info(f'Nearest obstacle: {min_range:.2f}m at angle {math.degrees(obstacle_angle):.1f}°')

    def imu_callback(self, msg):
        """
        Process IMU data for orientation and stability
        """
        # Extract orientation from quaternion
        w, x, y, z = msg.orientation.w, msg.orientation.x, msg.orientation.y, msg.orientation.z

        # Convert to Euler angles
        sinr_cosp = 2 * (w * x + y * z)
        cosr_cosp = 1 - 2 * (x * x + y * y)
        roll = math.atan2(sinr_cosp, cosr_cosp)

        sinp = 2 * (w * y - z * x)
        pitch = math.asin(sinp)

        siny_cosp = 2 * (w * z + x * y)
        cosy_cosp = 1 - 2 * (y * y + z * z)
        yaw = math.atan2(siny_cosp, cosy_cosp)

        # Check for stability (roll and pitch near zero)
        stability_threshold = 0.2  # 0.2 radians ≈ 11 degrees
        is_stable = abs(roll) < stability_threshold and abs(pitch) < stability_threshold

        if not is_stable:
            self.get_logger().warn(f'Robot unstable! Roll: {math.degrees(roll):.1f}°, Pitch: {math.degrees(pitch):.1f}°')
        else:
            self.get_logger().info(f'Robot stable. Roll: {math.degrees(roll):.1f}°, Pitch: {math.degrees(pitch):.1f}°')

    def camera_callback(self, msg):
        """
        Process camera data for object detection
        """
        try:
            # Convert ROS Image to OpenCV format
            cv_image = self.cv_bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')

            # Simple color-based object detection (looking for red objects)
            hsv = cv2.cvtColor(cv_image, cv2.COLOR_BGR2HSV)

            # Define range for red color
            lower_red1 = np.array([0, 50, 50])
            upper_red1 = np.array([10, 255, 255])
            lower_red2 = np.array([170, 50, 50])
            upper_red2 = np.array([180, 255, 255])

            # Create masks for red color
            mask1 = cv2.inRange(hsv, lower_red1, upper_red1)
            mask2 = cv2.inRange(hsv, lower_red2, upper_red2)
            red_mask = mask1 + mask2

            # Find contours of red objects
            contours, _ = cv2.findContours(red_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

            # Process contours to find significant red objects
            for contour in contours:
                area = cv2.contourArea(contour)
                if area > 1000:  # Only consider objects larger than 1000 pixels
                    # Calculate center of the object
                    moments = cv2.moments(contour)
                    if moments['m00'] != 0:
                        cx = int(moments['m10'] / moments['m00'])
                        cy = int(moments['m01'] / moments['m00'])

                        self.get_logger().info(f'Red object detected at ({cx}, {cy}) with area {area}')

        except Exception as e:
            self.get_logger().error(f'Error processing camera image: {e}')


def main(args=None):
    rclpy.init(args=args)
    processor = SensorProcessor()

    try:
        rclpy.spin(processor)
    except KeyboardInterrupt:
        pass
    finally:
        processor.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
```

## Unity Sensor Visualization

### Visualizing Sensor Data in Unity

Unity can visualize sensor data in various ways:

```csharp
using UnityEngine;
using System.Collections.Generic;

public class SensorVisualizer : MonoBehaviour
{
    public GameObject lidarPointPrefab;  // Prefab for LiDAR points
    public Material lidarMaterial;       // Material for LiDAR visualization
    public GameObject obstacleIndicator; // Prefab for obstacle indicators
    public Camera mainCamera;            // Reference to main camera

    private List<GameObject> lidarPoints = new List<GameObject>();
    private List<GameObject> obstacleIndicators = new List<GameObject>();

    void Start()
    {
        if (mainCamera == null)
            mainCamera = Camera.main;
    }

    public void UpdateLidarVisualization(List<float> ranges, float angleMin, float angleIncrement)
    {
        // Clear previous LiDAR points
        foreach (GameObject point in lidarPoints)
        {
            if (point != null)
                DestroyImmediate(point);
        }
        lidarPoints.Clear();

        // Create new LiDAR points based on ranges
        for (int i = 0; i < ranges.Count; i++)
        {
            float angle = angleMin + i * angleIncrement;
            float range = ranges[i];

            // Only visualize points within range and not infinite
            if (range > 0 && range < 30.0f)
            {
                Vector3 pointPos = new Vector3(
                    range * Mathf.Cos(angle),
                    0.0f,  // Assume ground level
                    range * Mathf.Sin(angle)
                );

                // Transform from robot's local space to world space
                Vector3 worldPos = transform.TransformPoint(pointPos);

                GameObject point = Instantiate(lidarPointPrefab, worldPos, Quaternion.identity);
                point.GetComponent<Renderer>().material = lidarMaterial;

                lidarPoints.Add(point);
            }
        }
    }

    public void UpdateObstacleVisualization(Vector3 obstaclePosition)
    {
        // Clear previous obstacle indicators
        foreach (GameObject indicator in obstacleIndicators)
        {
            if (indicator != null)
                DestroyImmediate(indicator);
        }
        obstacleIndicators.Clear();

        // Create new obstacle indicator
        Vector3 worldPos = transform.TransformPoint(obstaclePosition);
        GameObject obstacle = Instantiate(obstacleIndicator, worldPos, Quaternion.identity);

        // Make it face the camera
        if (mainCamera != null)
        {
            obstacle.transform.LookAt(mainCamera.transform);
        }

        obstacleIndicators.Add(obstacle);
    }

    public void UpdateCameraVisualization(Texture2D cameraTexture, RenderTexture displayTexture)
    {
        // Blit the camera texture to the display texture
        if (cameraTexture != null && displayTexture != null)
        {
            RenderTexture.active = displayTexture;
            Graphics.Blit(cameraTexture, displayTexture);
            RenderTexture.active = null;
        }
    }
}
```

## Sensor Fusion Concepts

### Combining Multiple Sensors

Sensor fusion combines data from multiple sensors to improve perception:

```python
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan, Imu, PointCloud2
from geometry_msgs.msg import PoseWithCovarianceStamped
from std_msgs.msg import Float64
import numpy as np
from scipy.spatial.transform import Rotation as R

class SensorFusionNode(Node):
    def __init__(self):
        super().__init__('sensor_fusion_node')

        # Subscribers for different sensors
        self.lidar_subscriber = self.create_subscription(
            LaserScan,
            '/scan',
            self.lidar_callback,
            10
        )

        self.imu_subscriber = self.create_subscription(
            Imu,
            '/imu/data',
            self.imu_callback,
            10
        )

        # Publisher for fused pose estimate
        self.pose_publisher = self.create_publisher(
            PoseWithCovarianceStamped,
            '/fused_pose',
            10
        )

        # State variables
        self.current_pose = np.array([0.0, 0.0, 0.0])  # x, y, theta
        self.current_velocity = np.array([0.0, 0.0, 0.0])  # vx, vy, omega
        self.pose_covariance = np.eye(3) * 0.1  # Initial uncertainty

        # Timer for prediction/update cycle
        self.fusion_timer = self.create_timer(0.05, self.fusion_cycle)  # 20 Hz

        self.get_logger().info('Sensor fusion node initialized')

    def lidar_callback(self, msg):
        """
        Process LiDAR data for position estimation
        """
        # In a real implementation, this would use LiDAR features for localization
        # For simulation, we'll just log that LiDAR data was received
        valid_ranges = [r for r in msg.ranges if r != float('inf') and not math.isnan(r)]
        if valid_ranges:
            avg_range = sum(valid_ranges) / len(valid_ranges)
            self.get_logger().info(f'LiDAR: {len(valid_ranges)} valid ranges, avg: {avg_range:.2f}m')

    def imu_callback(self, msg):
        """
        Process IMU data for orientation and acceleration
        """
        # Extract orientation from quaternion
        quat = [msg.orientation.x, msg.orientation.y, msg.orientation.z, msg.orientation.w]
        rot = R.from_quat(quat)
        euler = rot.as_euler('xyz')

        # Extract angular velocity
        ang_vel = np.array([
            msg.angular_velocity.x,
            msg.angular_velocity.y,
            msg.angular_velocity.z
        ])

        # Extract linear acceleration
        lin_acc = np.array([
            msg.linear_acceleration.x,
            msg.linear_acceleration.y,
            msg.linear_acceleration.z
        ])

        # Update pose estimate based on IMU data
        dt = 0.01  # Assuming 100 Hz IMU data
        self.current_pose[2] += ang_vel[2] * dt  # Update heading
        self.current_velocity[2] = ang_vel[2]  # Update angular velocity

        # Update uncertainty based on IMU measurements
        self.pose_covariance[2, 2] += 0.001  # Increase heading uncertainty

    def fusion_cycle(self):
        """
        Prediction and update cycle for sensor fusion
        """
        # Prediction step: predict state based on motion model
        dt = 0.05  # 20 Hz update rate
        self.predict_state(dt)

        # Publish fused estimate
        self.publish_fused_estimate()

    def predict_state(self, dt):
        """
        Predict state based on current velocity
        """
        # Simple motion model: x_new = x_old + v*dt
        self.current_pose[0] += self.current_velocity[0] * dt
        self.current_pose[1] += self.current_velocity[1] * dt
        # Heading is updated in IMU callback

        # Increase uncertainty over time
        self.pose_covariance += np.eye(3) * 0.001

    def publish_fused_estimate(self):
        """
        Publish the fused pose estimate
        """
        pose_msg = PoseWithCovarianceStamped()
        pose_msg.header.stamp = self.get_clock().now().to_msg()
        pose_msg.header.frame_id = 'map'

        # Set pose
        pose_msg.pose.pose.position.x = float(self.current_pose[0])
        pose_msg.pose.pose.position.y = float(self.current_pose[1])
        pose_msg.pose.pose.position.z = 0.0  # Assume 2D navigation

        # Convert heading to quaternion
        heading = self.current_pose[2]
        w = math.cos(heading / 2)
        z = math.sin(heading / 2)
        pose_msg.pose.pose.orientation.w = w
        pose_msg.pose.pose.orientation.x = 0.0
        pose_msg.pose.pose.orientation.y = 0.0
        pose_msg.pose.pose.orientation.z = z

        # Set covariance
        cov_matrix = self.pose_covariance.flatten()
        pose_msg.pose.covariance = [float(val) for val in cov_matrix]

        self.pose_publisher.publish(pose_msg)


def main(args=None):
    rclpy.init(args=args)
    fusion_node = SensorFusionNode()

    try:
        rclpy.spin(fusion_node)
    except KeyboardInterrupt:
        pass
    finally:
        fusion_node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
```

## Performance Optimization

### Optimizing Sensor Simulation

To maintain real-time performance with multiple sensors:

1. **Throttling**: Reduce update rates for less critical sensors
2. **Level of Detail**: Adjust simulation quality based on importance
3. **Culling**: Only simulate sensors that are actively used
4. **Parallel Processing**: Use multithreading for independent sensor processing

## Troubleshooting Common Issues

### Sensor Simulation Problems

1. **Timing Issues**: Ensure sensors publish at correct rates
2. **Coordinate Frames**: Verify all sensors use correct coordinate frames
3. **Noise Parameters**: Tune noise levels to match real sensors
4. **Update Rates**: Balance realism with performance requirements
5. **Memory Usage**: Monitor memory consumption of high-resolution sensors

## Summary

In this chapter, we've covered:

1. The fundamentals of sensor simulation for robotics applications
2. How to implement LiDAR, IMU, and camera sensors in simulation
3. Techniques for processing and fusing sensor data
4. Methods for visualizing sensor data in Unity
5. Performance optimization strategies for sensor simulation
6. Troubleshooting common sensor simulation issues

Sensor simulation is a critical component of digital twin systems, enabling safe and cost-effective development of perception and navigation algorithms. By understanding these concepts and implementing proper sensor models, you can create realistic digital twins that accurately represent the behavior of physical robots.

In the next chapter, we'll explore how to tie all these concepts together and validate our complete digital twin system.