#!/usr/bin/env python3
"""
Synthetic Data Generation Example for Isaac Sim
This script demonstrates how to generate synthetic training data using Isaac Sim.
"""

import os
import json
import numpy as np
from datetime import datetime
import time

class SyntheticDataGenerator:
    """
    Class to handle synthetic data generation in Isaac Sim
    """
    def __init__(self, output_dir="synthetic_data"):
        self.output_dir = output_dir
        self.dataset_info = {
            "name": "Isaac_Sim_Humanoid_Vision_Dataset",
            "version": "1.0.0",
            "description": "Synthetic dataset for humanoid robot perception training",
            "created": datetime.now().isoformat(),
            "sensor_types": ["camera", "lidar", "imu"],
            "scenarios": []
        }
        
        # Create output directory
        os.makedirs(self.output_dir, exist_ok=True)
        os.makedirs(f"{self.output_dir}/images", exist_ok=True)
        os.makedirs(f"{self.output_dir}/labels", exist_ok=True)
        os.makedirs(f"{self.output_dir}/metadata", exist_ok=True)
        
        print(f"Initialized synthetic data generator in: {self.output_dir}")

    def generate_camera_data(self, scenario_name, num_samples=100):
        """
        Generate synthetic camera data (RGB images with annotations)
        """
        print(f"Generating camera data for scenario: {scenario_name}")
        
        camera_data = []
        for i in range(num_samples):
            # Simulate image capture
            timestamp = time.time()
            
            # Create synthetic image metadata
            img_metadata = {
                "id": f"{scenario_name}_img_{i:04d}",
                "timestamp": timestamp,
                "scenario": scenario_name,
                "sensor": "rgb_camera",
                "image_path": f"images/{scenario_name}_img_{i:04d}.png",
                "width": 640,
                "height": 480,
                "camera_params": {
                    "fov": 60,
                    "focal_length": 24,
                    "position": [0.1, 0.0, 0.5],  # relative to robot
                    "orientation": [0.0, 0.0, 0.0, 1.0]  # quaternion
                }
            }
            
            # Simulate bounding box annotations
            annotations = []
            # Add some synthetic objects in the scene
            num_objects = np.random.randint(1, 5)
            for obj_idx in range(num_objects):
                obj_class = np.random.choice(["human", "obstacle", "furniture", "other_robot"])
                bbox = {
                    "class": obj_class,
                    "bbox": [  # [x_min, y_min, x_max, y_max] in pixels
                        np.random.randint(0, 400),
                        np.random.randint(0, 300),
                        np.random.randint(400, 640),
                        np.random.randint(300, 480)
                    ],
                    "confidence": np.random.uniform(0.8, 1.0)
                }
                annotations.append(bbox)
            
            img_metadata["annotations"] = annotations
            camera_data.append(img_metadata)
            
            # In a real implementation, this would capture actual images from Isaac Sim
            # For this example, we just simulate the file creation
            print(f"  Generated synthetic image: {img_metadata['image_path']}")
        
        # Save camera data metadata
        with open(f"{self.output_dir}/metadata/{scenario_name}_camera.json", "w") as f:
            json.dump(camera_data, f, indent=2)
        
        return camera_data

    def generate_lidar_data(self, scenario_name, num_samples=50):
        """
        Generate synthetic LiDAR data
        """
        print(f"Generating LiDAR data for scenario: {scenario_name}")
        
        lidar_data = []
        for i in range(num_samples):
            timestamp = time.time()
            
            # Create synthetic LiDAR metadata
            lidar_metadata = {
                "id": f"{scenario_name}_lidar_{i:04d}",
                "timestamp": timestamp,
                "scenario": scenario_name,
                "sensor": "lidar_16beam",
                "data_path": f"lidar/{scenario_name}_lidar_{i:04d}.pcd",
                "num_points": np.random.randint(10000, 50000),
                "range": 25.0,
                "position": [0.0, 0.0, 0.5],  # relative to robot
                "orientation": [0.0, 0.0, 0.0, 1.0]  # quaternion
            }
            
            # Generate synthetic point cloud data
            num_points = lidar_metadata["num_points"]
            points = []
            for _ in range(num_points):
                # Simulate points in a scene with objects
                if np.random.random() < 0.7:  # 70% chance it's part of an object
                    # Generate points around a random object center
                    center_x = np.random.uniform(-10, 10)
                    center_y = np.random.uniform(-10, 10)
                    center_z = np.random.uniform(0, 2)
                    
                    # Add some variation around the center
                    x = center_x + np.random.normal(0, 0.5)
                    y = center_y + np.random.normal(0, 0.5)
                    z = center_z + np.random.normal(0, 0.2)
                else:  # 30% chance it's environmental noise
                    x = np.random.uniform(-20, 20)
                    y = np.random.uniform(-20, 20)
                    z = np.random.uniform(0, 5)
                
                intensity = np.random.uniform(0.1, 1.0)
                points.append([x, y, z, intensity])
            
            lidar_metadata["points"] = points
            lidar_data.append(lidar_metadata)
            
            # In a real implementation, this would save actual PCD files
            # For this example, we just simulate the file creation
            print(f"  Generated synthetic LiDAR scan: {lidar_metadata['data_path']}")
        
        # Save LiDAR data metadata
        os.makedirs(f"{self.output_dir}/lidar", exist_ok=True)
        with open(f"{self.output_dir}/metadata/{scenario_name}_lidar.json", "w") as f:
            json.dump(lidar_data, f, indent=2)
        
        return lidar_data

    def generate_scenario(self, scenario_name, duration_minutes=5):
        """
        Generate a complete scenario with synchronized sensor data
        """
        print(f"Generating scenario: {scenario_name} (duration: {duration_minutes} minutes)")
        
        # Define scenario parameters
        scenario_info = {
            "name": scenario_name,
            "duration_minutes": duration_minutes,
            "description": f"Synthetic data for {scenario_name} scenario",
            "weather": np.random.choice(["sunny", "cloudy", "rainy"]),
            "lighting": np.random.choice(["bright", "dim", "variable"]),
            "complexity": np.random.choice(["low", "medium", "high"]),
            "created": datetime.now().isoformat()
        }
        
        # Generate different types of data for the scenario
        camera_count = int(duration_minutes * 10)  # ~10 camera frames per minute
        lidar_count = int(duration_minutes * 2)    # ~2 LiDAR scans per minute
        
        camera_data = self.generate_camera_data(scenario_name, camera_count)
        lidar_data = self.generate_lidar_data(scenario_name, lidar_count)
        
        # Add scenario to dataset info
        scenario_info["stats"] = {
            "camera_frames": len(camera_data),
            "lidar_scans": len(lidar_data)
        }
        self.dataset_info["scenarios"].append(scenario_info)
        
        print(f"Completed scenario: {scenario_name}")
        return scenario_info

    def finalize_dataset(self):
        """
        Finalize the dataset by saving dataset info and creating summary
        """
        # Save dataset information
        with open(f"{self.output_dir}/dataset_info.json", "w") as f:
            json.dump(self.dataset_info, f, indent=2)
        
        # Create a summary
        total_camera = sum(s["stats"]["camera_frames"] for s in self.dataset_info["scenarios"])
        total_lidar = sum(s["stats"]["lidar_scans"] for s in self.dataset_info["scenarios"])
        
        summary = {
            "dataset_name": self.dataset_info["name"],
            "total_scenarios": len(self.dataset_info["scenarios"]),
            "total_camera_frames": total_camera,
            "total_lidar_scans": total_lidar,
            "total_size_estimate_gb": round((total_camera * 0.002 + total_lidar * 0.1) / 1024**3, 2),  # rough estimate
            "created": self.dataset_info["created"]
        }
        
        with open(f"{self.output_dir}/summary.json", "w") as f:
            json.dump(summary, f, indent=2)
        
        print(f"\nDataset generation completed!")
        print(f"  - Total scenarios: {summary['total_scenarios']}")
        print(f"  - Total camera frames: {summary['total_camera_frames']}")
        print(f"  - Total LiDAR scans: {summary['total_lidar_scans']}")
        print(f"  - Estimated size: {summary['total_size_estimate_gb']} GB")
        print(f"  - Output directory: {self.output_dir}")

def run_synthetic_data_generation():
    """
    Run the complete synthetic data generation workflow
    """
    print("Starting Isaac Sim Synthetic Data Generation")
    print("=" * 50)
    
    # Initialize the generator
    generator = SyntheticDataGenerator("isaac_sim_synthetic_data")
    
    # Generate multiple scenarios
    scenarios = [
        ("indoor_office", 3),
        ("outdoor_park", 5),
        ("warehouse", 4),
        ("corridor", 2)
    ]
    
    for scenario_name, duration in scenarios:
        generator.generate_scenario(scenario_name, duration_minutes=duration)
        print()  # Empty line between scenarios
    
    # Finalize the dataset
    generator.finalize_dataset()
    
    print(f"\nSynthetic data generation workflow completed!")
    print("The generated data can be used to train perception models for humanoid robots.")
    print("Data is saved in the 'isaac_sim_synthetic_data' directory.")

if __name__ == "__main__":
    run_synthetic_data_generation()