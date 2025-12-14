"""
Object Detection Integration for VLA System

This module handles object detection and recognition in the VLA system,
providing the vision component of Vision-Language-Action.
"""

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image, CameraInfo
from std_msgs.msg import String
from typing import List, Dict, Any, Optional
import cv2
from cv2 import aruco
import numpy as np
import json


class ObjectDetection(Node):
    def __init__(self):
        super().__init__('object_detection')
        
        # Publishers
        self.detection_publisher = self.create_publisher(
            String,  # In a real system, this would be a custom detection message
            'object_detections',
            10
        )
        
        # Subscribers
        self.image_subscription = self.create_subscription(
            Image,
            'camera/image_raw',
            self.image_callback,
            10
        )
        
        self.camera_info_subscription = self.create_subscription(
            CameraInfo,
            'camera/camera_info',
            self.camera_info_callback,
            10
        )
        
        # Internal state
        self.camera_matrix = None
        self.distortion_coeffs = None
        self.known_objects = {
            'red_box': {
                'color_range_lower': np.array([0, 50, 50]),
                'color_range_upper': np.array([10, 255, 255]),
                'default_position': [-2, -2, 0]
            },
            'blue_cylinder': {
                'color_range_lower': np.array([100, 50, 50]),
                'color_range_upper': np.array([130, 255, 255]),
                'default_position': [3, 3, 0]
            }
        }
        
        self.get_logger().info("Object Detection module initialized")

    def camera_info_callback(self, msg: CameraInfo):
        """Callback for camera calibration information."""
        if self.camera_matrix is None:
            self.camera_matrix = np.array(msg.k).reshape(3, 3)
            self.distortion_coeffs = np.array(msg.d)
            self.get_logger().info("Camera calibration parameters loaded")

    def image_callback(self, msg: Image):
        """Callback for camera images."""
        try:
            # Convert ROS Image message to OpenCV image
            # Note: This is a simplified conversion - in practice, you'd need 
            # to handle different encoding formats properly
            img = self.ros_image_to_cv2(msg)
            
            # Perform object detection
            detections = self.detect_objects(img)
            
            if detections:
                # Publish detections
                detections_msg = String()
                detections_msg.data = json.dumps(detections)
                self.detection_publisher.publish(detections_msg)
                
                self.get_logger().info(f"Published detections: {detections}")
            else:
                self.get_logger().info("No objects detected")
                
        except Exception as e:
            self.get_logger().error(f"Error processing image: {e}")

    def ros_image_to_cv2(self, msg: Image) -> np.ndarray:
        """
        Convert a ROS Image message to an OpenCV image.
        Note: This is a simplified implementation that assumes RGB8 encoding.
        A production implementation would handle various encodings properly.
        """
        # In a real implementation, you'd use cv_bridge
        # For this example, we'll create a dummy detection
        # since actual image conversion is complex without cv_bridge
        height, width = msg.height, msg.width
        
        # Since we can't properly convert without cv_bridge in this context,
        # we'll return a dummy image for demonstration
        return np.zeros((height, width, 3), dtype=np.uint8)

    def detect_objects(self, image: np.ndarray) -> List[Dict[str, Any]]:
        """
        Detect objects in the image using color-based detection.
        
        Args:
            image: Input image in BGR format
            
        Returns:
            List of detected objects with their properties
        """
        detections = []
        
        # Convert image to HSV for color detection
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
        
        for obj_name, obj_props in self.known_objects.items():
            # Create mask for the color range
            mask = cv2.inRange(hsv, obj_props['color_range_lower'], obj_props['color_range_upper'])
            
            # Find contours in the mask
            contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            # Process each contour
            for contour in contours:
                area = cv2.contourArea(contour)
                
                # Filter by area to avoid tiny detections
                if area > 500:  # Minimum area threshold
                    # Calculate the center of the bounding rectangle
                    x, y, w, h = cv2.boundingRect(contour)
                    center_x = x + w // 2
                    center_y = y + h // 2
                    
                    # Create detection result
                    detection = {
                        'object_name': obj_name,
                        'center': [float(center_x), float(center_y)],
                        'area': float(area),
                        'bbox': [float(x), float(y), float(w), float(h)],
                        'confidence': 0.9  # Placeholder confidence
                    }
                    
                    detections.append(detection)
        
        return detections

    def detect_specific_object(self, image: np.ndarray, object_name: str) -> Optional[Dict[str, Any]]:
        """
        Detect a specific object in the image.
        
        Args:
            image: Input image in BGR format
            object_name: Name of the object to detect
            
        Returns:
            Detection result if found, None otherwise
        """
        if object_name not in self.known_objects:
            self.get_logger().warn(f"Unknown object type: {object_name}")
            return None
        
        obj_props = self.known_objects[object_name]
        
        # Convert image to HSV for color detection
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
        
        # Create mask for the color range
        mask = cv2.inRange(hsv, obj_props['color_range_lower'], obj_props['color_range_upper'])
        
        # Find contours in the mask
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        # Find the largest contour (assuming it's the target object)
        if contours:
            largest_contour = max(contours, key=cv2.contourArea)
            area = cv2.contourArea(largest_contour)
            
            if area > 500:  # Minimum area threshold
                # Calculate the center of the bounding rectangle
                x, y, w, h = cv2.boundingRect(largest_contour)
                center_x = x + w // 2
                center_y = y + h // 2
                
                # Create detection result
                detection = {
                    'object_name': object_name,
                    'center': [float(center_x), float(center_y)],
                    'area': float(area),
                    'bbox': [float(x), float(y), float(w), float(h)],
                    'confidence': 0.95  # Higher confidence for specific detection
                }
                
                return detection
        
        return None


def main(args=None):
    rclpy.init(args=args)
    
    object_detection = ObjectDetection()
    
    try:
        rclpy.spin(object_detection)
    except KeyboardInterrupt:
        pass
    finally:
        object_detection.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()