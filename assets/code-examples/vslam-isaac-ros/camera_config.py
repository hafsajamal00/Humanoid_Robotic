#!/usr/bin/env python3
"""
Isaac ROS Camera Configuration
This script configures stereo cameras for use with Isaac ROS VSLAM pipeline.
"""

import numpy as np
import yaml
import json
from typing import Dict, List, Tuple


class IsaacROSCameraConfig:
    """
    Class to handle Isaac ROS camera configuration for VSLAM
    """
    def __init__(self, config_name: str = "default_stereo_config"):
        self.config_name = config_name
        self.left_camera = CameraParameters("left_camera")
        self.right_camera = CameraParameters("right_camera")
        
        # Stereo parameters
        self.baseline = 0.15  # meters (15cm between cameras)
        self.rectified_roi = None  # Region of interest after rectification
        
    def configure_for_humanoid(self):
        """
        Configure cameras for humanoid robot setup (typically head-mounted)
        """
        # Head-mounted stereo camera configuration
        self.baseline = 0.12  # Humanoid eye distance approximation
        
        # Left camera positioned on the left side of the head
        self.left_camera.set_position([0.05, 0.07, 0.05])  # x, y, z in robot frame
        self.left_camera.set_orientation([0.0, 0.0, 0.0, 1.0])  # quaternion [x, y, z, w]
        
        # Right camera positioned on the right side of the head
        self.right_camera.set_position([0.05, -0.07, 0.05])  # x, y, z in robot frame
        self.right_camera.set_orientation([0.0, 0.0, 0.0, 1.0])  # quaternion [x, y, z, w]
        
        # Common parameters for both cameras
        resolution = (640, 480)
        fov = 60  # degrees
        
        self.left_camera.set_intrinsics(resolution, fov)
        self.right_camera.set_intrinsics(resolution, fov)
        
        # Set appropriate distortion parameters (these would come from real calibration)
        self.left_camera.set_distortion([0.1, -0.2, 0.005, 0.005, 0.0])  # k1, k2, p1, p2, k3
        self.right_camera.set_distortion([0.1, -0.2, 0.005, 0.005, 0.0])
        
        print("Configured stereo cameras for humanoid robot head-mount.")

    def configure_for_navigation(self):
        """
        Configure cameras for navigation-specific tasks
        """
        # Forward-looking stereo configuration for navigation
        self.baseline = 0.20  # Wider baseline for better depth at distance
        
        # Position cameras to look forward
        self.left_camera.set_position([0.1, 0.1, 0.0])  # Slightly forward and to the right
        self.left_camera.set_orientation([0.0, 0.0, 0.1, 0.995])  # Looking forward with slight convergence
        
        self.right_camera.set_position([0.1, -0.1, 0.0])  # Slightly forward and to the left
        self.right_camera.set_orientation([0.0, 0.0, -0.1, 0.995])  # Looking forward with slight convergence
        
        # Higher resolution for navigation tasks
        resolution = (1280, 960)  # Higher resolution for detailed scene understanding
        fov = 75  # Wider FOV for navigation awareness
        
        self.left_camera.set_intrinsics(resolution, fov)
        self.right_camera.set_intrinsics(resolution, fov)
        
        self.left_camera.set_distortion([0.05, -0.1, 0.001, -0.001, 0.0])
        self.right_camera.set_distortion([0.05, -0.1, 0.001, -0.001, 0.0])
        
        print("Configured stereo cameras for navigation tasks.")

    def get_ros_parameters(self) -> Dict:
        """
        Get parameters formatted for ROS launch files
        """
        params = {
            "camera_name": self.config_name,
            "left_camera": self.left_camera.get_ros_params(),
            "right_camera": self.right_camera.get_ros_params(),
            "stereo_baseline": self.baseline,
            "rectification_model": "plumb_bob"  # Standard rectification model
        }
        return params

    def get_calibration_data(self) -> Dict:
        """
        Get calibration data in format expected by Isaac ROS
        """
        calib_data = {
            "header": {
                "frame_id": self.config_name
            },
            "camera_name": self.config_name,
            "image_width": self.left_camera.resolution[0],
            "image_height": self.left_camera.resolution[1],
            "distortion_model": "plumb_bob",
            "D": self.left_camera.distortion,  # Distortion coefficients
            "K": self.left_camera.intrinsic_matrix.flatten().tolist(),  # Intrinsic matrix
            "R": np.eye(3).flatten().tolist(),  # Rectification matrix (identity for now)
            "P": self.left_camera.projection_matrix.flatten().tolist(),  # Projection matrix
        }
        
        # Stereo calibration data
        stereo_calib = {
            "left": calib_data,
            "right": {
                "header": {"frame_id": f"{self.config_name}_right"},
                "camera_name": f"{self.config_name}_right",
                "image_width": self.right_camera.resolution[0],
                "image_height": self.right_camera.resolution[1],
                "distortion_model": "plumb_bob",
                "D": self.right_camera.distortion,
                "K": self.right_camera.intrinsic_matrix.flatten().tolist(),
                "R": np.eye(3).flatten().tolist(),
                "P": self.right_camera.projection_matrix.flatten().tolist(),
            },
            "baseline": self.baseline,
            "rotation": [1, 0, 0, 0, 1, 0, 0, 0, 1],  # Identity rotation for parallel cameras
            "translation": [-self.baseline, 0, 0]  # Baseline distance in X direction
        }
        
        return stereo_calib

    def save_config_files(self, output_dir: str = "."):
        """
        Save configuration files for Isaac ROS
        """
        import os
        
        # Create output directory if it doesn't exist
        os.makedirs(output_dir, exist_ok=True)
        
        # Save ROS parameters as YAML
        params = self.get_ros_parameters()
        with open(f"{output_dir}/camera_params.yaml", "w") as f:
            yaml.dump(params, f, default_flow_style=False)
        
        # Save calibration data
        calib_data = self.get_calibration_data()
        with open(f"{output_dir}/stereo_calibration.json", "w") as f:
            json.dump(calib_data, f, indent=2)
        
        # Save as sensor_msgs/CameraInfo format (ROS standard)
        left_info = self.left_camera.get_camera_info()
        right_info = self.right_camera.get_camera_info()
        
        with open(f"{output_dir}/left_camera_info.json", "w") as f:
            json.dump(left_info, f, indent=2)
        
        with open(f"{output_dir}/right_camera_info.json", "w") as f:
            json.dump(right_info, f, indent=2)
        
        print(f"Saved camera configuration files to {output_dir}/")

    def validate_config(self) -> List[str]:
        """
        Validate the camera configuration
        """
        errors = []
        
        # Check baseline is reasonable
        if self.baseline <= 0 or self.baseline > 1.0:
            errors.append(f"Baseline {self.baseline}m seems unreasonable (should be 0.01-1.0m)")
        
        # Check that both cameras have the same resolution
        if self.left_camera.resolution != self.right_camera.resolution:
            errors.append("Left and right cameras should have the same resolution for stereo")
        
        # Check that both cameras have valid intrinsics
        if not self.left_camera.is_valid():
            errors.append("Left camera configuration is invalid")
        
        if not self.right_camera.is_valid():
            errors.append("Right camera configuration is invalid")
        
        # Check that FOV is reasonable
        if self.left_camera.fov <= 0 or self.left_camera.fov > 180:
            errors.append(f"Left camera FOV {self.left_camera.fov} is invalid")
        
        if self.right_camera.fov <= 0 or self.right_camera.fov > 180:
            errors.append(f"Right camera FOV {self.right_camera.fov} is invalid")
        
        return errors


class CameraParameters:
    """
    Class to hold individual camera parameters
    """
    def __init__(self, name: str):
        self.name = name
        self.position = [0.0, 0.0, 0.0]  # x, y, z in meters
        self.orientation = [0.0, 0.0, 0.0, 1.0]  # quaternion [x, y, z, w]
        self.resolution = (640, 480)  # width, height
        self.fov = 60  # field of view in degrees
        self.intrinsic_matrix = np.eye(3, dtype=np.float32)  # 3x3 intrinsic matrix
        self.projection_matrix = np.zeros((3, 4), dtype=np.float32)  # 3x4 projection matrix
        self.distortion = [0.0, 0.0, 0.0, 0.0, 0.0]  # k1, k2, p1, p2, k3
        self.is_rectified = True

    def set_position(self, pos: List[float]):
        """Set position in robot coordinate frame"""
        if len(pos) != 3:
            raise ValueError("Position must be a list of 3 values [x, y, z]")
        self.position = pos

    def set_orientation(self, quat: List[float]):
        """Set orientation as quaternion [x, y, z, w]"""
        if len(quat) != 4:
            raise ValueError("Orientation must be a list of 4 values [x, y, z, w]")
        # Normalize the quaternion
        norm = np.linalg.norm(quat)
        self.orientation = [x/norm for x in quat]

    def set_intrinsics(self, resolution: Tuple[int, int], fov: float):
        """Set camera intrinsics based on resolution and field of view"""
        self.resolution = resolution
        self.fov = fov
        
        width, height = resolution
        f = width / (2 * np.tan(np.radians(fov) / 2))  # focal length in pixels
        
        # Set up the intrinsic matrix
        self.intrinsic_matrix[0, 0] = f  # fx
        self.intrinsic_matrix[1, 1] = f  # fy
        self.intrinsic_matrix[0, 2] = width / 2   # cx
        self.intrinsic_matrix[1, 2] = height / 2  # cy
        self.intrinsic_matrix[2, 2] = 1.0
        
        # Set up the projection matrix
        self.projection_matrix[0, 0] = f  # fx
        self.projection_matrix[1, 1] = f  # fy
        self.projection_matrix[0, 2] = width / 2   # cx
        self.projection_matrix[1, 2] = height / 2  # cy
        self.projection_matrix[2, 2] = 1.0
        self.projection_matrix[2, 3] = 0.0

    def set_distortion(self, coeffs: List[float]):
        """Set distortion coefficients [k1, k2, p1, p2, k3]"""
        if len(coeffs) != 5:
            raise ValueError("Distortion coefficients must be a list of 5 values [k1, k2, p1, p2, k3]")
        self.distortion = coeffs

    def get_ros_params(self) -> Dict:
        """Get parameters in ROS-compatible format"""
        return {
            "name": self.name,
            "position": self.position,
            "orientation": self.orientation,
            "resolution": self.resolution,
            "fov": self.fov,
            "intrinsics": self.intrinsic_matrix.flatten().tolist(),
            "distortion_coeffs": self.distortion,
            "is_rectified": self.is_rectified
        }

    def is_valid(self) -> bool:
        """Check if camera parameters are valid"""
        return (self.resolution[0] > 0 and self.resolution[1] > 0 and 
                self.fov > 0 and self.fov <= 180 and
                self.intrinsic_matrix[0, 0] > 0 and self.intrinsic_matrix[1, 1] > 0)

    def get_camera_info(self) -> Dict:
        """Get camera info in sensor_msgs/CameraInfo format"""
        return {
            "header": {"frame_id": self.name},
            "height": self.resolution[1],
            "width": self.resolution[0],
            "distortion_model": "plumb_bob",
            "D": self.distortion,
            "K": self.intrinsic_matrix.flatten().tolist(),
            "R": np.eye(3).flatten().tolist(),
            "P": self.projection_matrix.flatten().tolist(),
            "binning_x": 0,
            "binning_y": 0,
            "roi": {
                "x_offset": 0, "y_offset": 0, 
                "height": self.resolution[1], 
                "width": self.resolution[0], 
                "do_rectify": False
            }
        }


def create_humanoid_camera_config():
    """
    Create a complete camera configuration optimized for humanoid robot
    """
    print("Creating Isaac ROS camera configuration for humanoid robot...")
    
    # Create configuration
    config = IsaacROSCameraConfig("humanoid_stereo_cameras")
    
    # Configure for humanoid
    config.configure_for_humanoid()
    
    # Validate configuration
    errors = config.validate_config()
    if errors:
        print("Configuration errors found:")
        for error in errors:
            print(f"  - {error}")
        return None
    else:
        print("Camera configuration is valid!")
    
    # Create output directory and save files
    import os
    output_dir = "isaac_ros_stereo_config"
    os.makedirs(output_dir, exist_ok=True)
    config.save_config_files(output_dir)
    
    # Print summary
    print("\nCamera Configuration Summary:")
    print(f"  Configuration name: {config.config_name}")
    print(f"  Baseline: {config.baseline}m")
    print(f"  Left camera: {config.left_camera.resolution[0]}x{config.left_camera.resolution[1]} @ {config.left_camera.fov}° FOV")
    print(f"  Right camera: {config.right_camera.resolution[0]}x{config.right_camera.resolution[1]} @ {config.right_camera.fov}° FOV")
    
    return config


if __name__ == "__main__":
    print("Isaac ROS Camera Configuration Tool")
    print("=" * 40)
    
    # Create and configure the camera system
    camera_config = create_humanoid_camera_config()
    
    if camera_config:
        print("\nIsaac ROS camera configuration completed successfully!")
        print("Configuration files saved to 'isaac_ros_stereo_config/' directory.")
        print("These files can be used to configure Isaac ROS VSLAM pipeline.")
    else:
        print("\nFailed to create valid camera configuration!")