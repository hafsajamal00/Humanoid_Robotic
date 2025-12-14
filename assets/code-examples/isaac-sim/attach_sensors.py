#!/usr/bin/env python3
"""
Sensor Attachment Configuration for Isaac Sim
This script demonstrates how to configure and attach sensors to a humanoid robot in Isaac Sim.
"""

class SensorConfig:
    """
    Base class for sensor configuration
    """
    def __init__(self, name, sensor_type):
        self.name = name
        self.type = sensor_type
        self.position = [0.0, 0.0, 0.0]  # x, y, z
        self.orientation = [0.0, 0.0, 0.0, 1.0]  # quaternion [x, y, z, w]
        self.parent_link = "base_link"
        self.enabled = True

    def get_config_dict(self):
        """
        Return sensor configuration as dictionary
        """
        return {
            'name': self.name,
            'type': self.type,
            'position': self.position,
            'orientation': self.orientation,
            'parent_link': self.parent_link,
            'enabled': self.enabled
        }

class CameraConfig(SensorConfig):
    """
    Camera sensor configuration
    """
    def __init__(self, name, parent_link="head"):
        super().__init__(name, "RGB_Camera")
        self.parent_link = parent_link
        self.position = [0.05, 0.0, 0.05]  # Position forward and slightly up from head
        self.resolution = {"width": 640, "height": 480}
        self.fov = 60  # Field of view in degrees
        self.focal_length = 24  # mm

    def get_config_dict(self):
        config = super().get_config_dict()
        config['resolution'] = self.resolution
        config['fov'] = self.fov
        config['focal_length'] = self.focal_length
        return config

class LiDARConfig(SensorConfig):
    """
    LiDAR sensor configuration
    """
    def __init__(self, name, parent_link="torso"):
        super().__init__(name, "LiDAR")
        self.parent_link = parent_link
        self.position = [0.0, 0.0, 0.2]  # Position on top of torso
        self.rotation_rate = 10  # Hz
        self.channels = 16
        self.points_per_second = 500000
        self.range = 25.0  # meters
        self.horizontal_fov = 360  # degrees
        self.vertical_fov = 30  # degrees

    def get_config_dict(self):
        config = super().get_config_dict()
        config['rotation_rate'] = self.rotation_rate
        config['channels'] = self.channels
        config['points_per_second'] = self.points_per_second
        config['range'] = self.range
        config['horizontal_fov'] = self.horizontal_fov
        config['vertical_fov'] = self.vertical_fov
        return config

class IMUConfig(SensorConfig):
    """
    IMU sensor configuration
    """
    def __init__(self, name, parent_link="torso"):
        super().__init__(name, "IMU")
        self.parent_link = parent_link
        self.position = [0.0, 0.0, 0.0]  # Center of torso (center of mass)
        self.linear_acceleration_noise = 0.01
        self.angular_velocity_noise = 0.001
        self.orientation_noise = 0.01

    def get_config_dict(self):
        config = super().get_config_dict()
        config['linear_acceleration_noise'] = self.linear_acceleration_noise
        config['angular_velocity_noise'] = self.angular_velocity_noise
        config['orientation_noise'] = self.orientation_noise
        return config

def create_humanoid_sensor_config():
    """
    Create a complete sensor configuration for a humanoid robot
    """
    print("Creating sensor configuration for humanoid robot...")
    
    # Create various sensors
    sensors = []
    
    # Head cameras (stereo vision)
    sensors.append(CameraConfig("left_camera", "head"))
    sensors.append(CameraConfig("right_camera", "head"))
    sensors[1].position = [-0.05, 0.0, 0.05]  # Position to the left of head center
    
    # Chest/upper body LiDAR
    sensors.append(LiDARConfig("main_lidar", "torso"))
    
    # IMU in torso for balance/pose estimation
    sensors.append(IMUConfig("imu_body", "torso"))
    
    # Additional sensors for research purposes
    sensors.append(CameraConfig("chest_camera", "torso"))
    sensors[4].position = [0.0, 0.1, 0.0]  # On front of torso
    
    print(f"Created {len(sensors)} sensors for humanoid robot:")
    for i, sensor in enumerate(sensors):
        print(f"  {i+1}. {sensor.type} '{sensor.name}' on '{sensor.parent_link}'")
    
    return sensors

def validate_sensor_config(sensors):
    """
    Validate the sensor configuration
    """
    errors = []
    warnings = []
    
    # Check for duplicate sensor names
    names = [s.name for s in sensors]
    if len(names) != len(set(names)):
        errors.append("Duplicate sensor names detected")
    
    # Check for sensors on non-existent links (in a real scenario, check against actual robot model)
    valid_links = ["base_link", "torso", "head", "left_upper_arm", "right_upper_arm", 
                   "left_upper_leg", "right_upper_leg"]
    
    for sensor in sensors:
        if sensor.parent_link not in valid_links:
            warnings.append(f"Sensor '{sensor.name}' attached to potentially invalid link '{sensor.parent_link}'")
    
    # Check camera parameters
    for sensor in sensors:
        if isinstance(sensor, CameraConfig):
            if sensor.resolution["width"] <= 0 or sensor.resolution["height"] <= 0:
                errors.append(f"Invalid resolution for camera '{sensor.name}'")
            if sensor.fov <= 0 or sensor.fov > 180:
                errors.append(f"Invalid FOV for camera '{sensor.name}'")
    
    # Check LiDAR parameters
    for sensor in sensors:
        if isinstance(sensor, LiDARConfig):
            if sensor.range <= 0:
                errors.append(f"Invalid range for LiDAR '{sensor.name}'")
            if sensor.channels <= 0:
                errors.append(f"Invalid channels for LiDAR '{sensor.name}'")
    
    if errors:
        print("Validation errors found:")
        for error in errors:
            print(f"  - {error}")
        return False
    
    if warnings:
        print("Validation warnings:")
        for warning in warnings:
            print(f"  - {warning}")
    
    print("Sensor configuration validated successfully!")
    return True

def print_sensor_setup_instructions(sensors):
    """
    Print instructions for setting up sensors in Isaac Sim
    """
    print("\nSensor Setup Instructions for Isaac Sim:")
    print("-" * 40)
    
    for sensor in sensors:
        print(f"\n{sensor.type} '{sensor.name}':")
        print(f"  - Attach to link: {sensor.parent_link}")
        print(f"  - Position: {sensor.position}")
        print(f"  - Orientation: {sensor.orientation}")
        
        if isinstance(sensor, CameraConfig):
            print(f"  - Resolution: {sensor.resolution['width']} x {sensor.resolution['height']}")
            print(f"  - FOV: {sensor.fov} degrees")
        elif isinstance(sensor, LiDARConfig):
            print(f"  - Range: {sensor.range} meters")
            print(f"  - Channels: {sensor.channels}")
            print(f"  - Points per second: {sensor.points_per_second}")
        elif isinstance(sensor, IMUConfig):
            print(f"  - Linear acceleration noise: ±{sensor.linear_acceleration_noise}")
            print(f"  - Angular velocity noise: ±{sensor.angular_velocity_noise}")

if __name__ == "__main__":
    print("Isaac Sim Sensor Attachment Configuration")
    print("=" * 45)
    
    # Create the sensor configuration
    sensors = create_humanoid_sensor_config()
    
    # Validate the configuration
    is_valid = validate_sensor_config(sensors)
    
    if is_valid:
        print_sensor_setup_instructions(sensors)
        print(f"\nSensor configuration is ready for Isaac Sim!")
        print(f"Total sensors configured: {len(sensors)}")
    else:
        print(f"\nSensor configuration has errors and needs to be fixed!")