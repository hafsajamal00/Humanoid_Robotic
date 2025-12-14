#!/usr/bin/env python3
"""
Environment Configuration for Isaac Sim
This script demonstrates how to configure lighting and environmental settings in Isaac Sim.
"""

class EnvironmentConfig:
    """
    Class to handle environment configuration for Isaac Sim
    """
    def __init__(self):
        self.scene_name = "default_stage"
        self.gravity = -9.81  # m/s^2
        self.time_of_day = "noon"  # Can be "dawn", "noon", "dusk", "night"
        
        # Lighting configuration
        self.lighting = {
            "distant_light": {
                "enabled": True,
                "color": [0.9, 0.9, 0.9],  # RGB (0-1)
                "intensity": 500.0,
                "direction": [-0.5, -1.0, -0.8]  # Direction vector
            },
            "dome_light": {
                "enabled": True,
                "color": [0.9, 0.85, 0.8],  # Warm color for ambient
                "intensity": 0.5,
                "texture": "None"  # Can reference HDRI texture
            },
            "additional_lights": []  # Dynamic lights can be added
        }
        
        # Environment settings
        self.environment = {
            "sky": {
                "sky_type": "dome",  # "dome" or "simple"
                "ground_color": [0.2, 0.2, 0.2],  # Dark gray ground
                "horizon_color": [0.7, 0.8, 1.0],  # Light blue horizon
                "zenith_color": [0.2, 0.3, 0.5]   # Darker blue zenith
            },
            "ground_plane": {
                "size": [20.0, 20.0],  # meters
                "material": {
                    "static_friction": 0.5,
                    "dynamic_friction": 0.5,
                    "restitution": 0.0
                }
            },
            "fog": {
                "enabled": False,
                "distance": 50.0,  # meters
                "color": [0.8, 0.8, 0.8]
            }
        }
        
        # Weather settings
        self.weather = {
            "precipitation": "none",  # "none", "rain", "snow"
            "fog_density": 0.0,  # 0.0 to 1.0
            "wind_speed": 0.0,   # m/s
            "wind_direction": [1.0, 0.0, 0.0]  # Direction vector
        }

    def set_time_of_day(self, time_str):
        """
        Set the time of day, which affects lighting configuration
        """
        time_config = {
            "dawn": {
                "distant_light": {"color": [1.0, 0.7, 0.4], "intensity": 300.0},
                "dome_light": {"color": [0.8, 0.6, 0.5], "intensity": 0.7}
            },
            "noon": {
                "distant_light": {"color": [0.9, 0.9, 0.9], "intensity": 500.0},
                "dome_light": {"color": [0.9, 0.85, 0.8], "intensity": 0.5}
            },
            "dusk": {
                "distant_light": {"color": [1.0, 0.5, 0.2], "intensity": 200.0},
                "dome_light": {"color": [0.8, 0.5, 0.4], "intensity": 0.8}
            },
            "night": {
                "distant_light": {"color": [0.2, 0.2, 0.4], "intensity": 20.0},
                "dome_light": {"color": [0.1, 0.1, 0.2], "intensity": 0.1}
            }
        }
        
        if time_str in time_config:
            self.time_of_day = time_str
            config = time_config[time_str]
            
            # Update lighting based on time of day
            for light_type, light_params in config.items():
                for param, value in light_params.items():
                    self.lighting[light_type][param] = value
            
            print(f"Environment configured for {time_str} (lighting adjusted)")
        else:
            print(f"Unknown time of day: {time_str}. Use dawn, noon, dusk, or night.")

    def add_dynamic_light(self, light_type, position, intensity=100, color=[1.0, 1.0, 1.0]):
        """
        Add a dynamic light to the environment
        """
        light = {
            "type": light_type,  # "Sphere", "Disk", "Rect", etc.
            "position": position,
            "intensity": intensity,
            "color": color,
            "enabled": True
        }
        
        self.lighting["additional_lights"].append(light)
        print(f"Added {light_type} light at {position} with intensity {intensity}")

    def configure_for_scenario(self, scenario_type):
        """
        Predefined configurations for different scenarios
        """
        scenario_configs = {
            "indoor_office": {
                "gravity": -9.81,
                "lighting": {
                    "distant_light": {"enabled": False},  # No sun in indoor
                    "dome_light": {"enabled": False},     # No dome light
                    "additional_lights": [
                        {"type": "Sphere", "position": [0, 0, 3], "intensity": 200, "color": [0.9, 0.9, 0.8]},
                        {"type": "Sphere", "position": [5, 5, 3], "intensity": 150, "color": [0.9, 0.9, 0.8]},
                        {"type": "Sphere", "position": [-5, -5, 3], "intensity": 150, "color": [0.9, 0.9, 0.8]}
                    ]
                },
                "environment": {
                    "sky": {"sky_type": "simple", "ground_color": [0.3, 0.3, 0.3]},
                    "ground_plane": {"size": [20, 20], "material": {"static_friction": 0.6, "dynamic_friction": 0.6}}
                }
            },
            "outdoor_park": {
                "gravity": -9.81,
                "time_of_day": "noon",
                "lighting": {
                    "distant_light": {"enabled": True, "intensity": 500, "color": [0.9, 0.9, 0.9]},
                    "dome_light": {"enabled": True, "intensity": 0.5, "color": [0.7, 0.8, 1.0]},
                    "additional_lights": []
                },
                "environment": {
                    "sky": {
                        "sky_type": "dome", 
                        "ground_color": [0.2, 0.4, 0.2],  # Green for grass
                        "horizon_color": [0.7, 0.8, 1.0], 
                        "zenith_color": [0.2, 0.4, 0.7]
                    },
                    "ground_plane": {"size": [50, 50], "material": {"static_friction": 0.5, "dynamic_friction": 0.5}}
                },
                "weather": {"fog_density": 0.1}
            },
            "warehouse": {
                "gravity": -9.81,
                "lighting": {
                    "distant_light": {"enabled": False},
                    "dome_light": {"enabled": False},
                    "additional_lights": [
                        {"type": "Rect", "position": [0, 0, 5], "intensity": 300, "color": [0.9, 0.9, 0.9]},
                        {"type": "Rect", "position": [10, 0, 5], "intensity": 300, "color": [0.9, 0.9, 0.9]},
                        {"type": "Rect", "position": [-10, 0, 5], "intensity": 300, "color": [0.9, 0.9, 0.9]}
                    ]
                },
                "environment": {
                    "sky": {"sky_type": "simple", "ground_color": [0.4, 0.4, 0.4]},  # Concrete
                    "ground_plane": {"size": [40, 40], "material": {"static_friction": 0.7, "dynamic_friction": 0.7}}
                }
            }
        }
        
        if scenario_type in scenario_configs:
            config = scenario_configs[scenario_type]
            
            # Apply configuration
            if "gravity" in config:
                self.gravity = config["gravity"]
            if "time_of_day" in config:
                self.time_of_day = config["time_of_day"]
            if "lighting" in config:
                for light_type, light_config in config["lighting"].items():
                    if light_type in self.lighting:
                        if isinstance(light_config, dict):
                            for param, value in light_config.items():
                                self.lighting[light_type][param] = value
                        elif isinstance(light_config, list):
                            self.lighting[light_type] = light_config
            if "environment" in config:
                for env_type, env_config in config["environment"].items():
                    for param, value in env_config.items():
                        if env_type in self.environment and param in self.environment[env_type]:
                            self.environment[env_type][param] = value
            if "weather" in config:
                for weather_param, value in config["weather"].items():
                    if weather_param in self.weather:
                        self.weather[weather_param] = value
            
            print(f"Environment configured for {scenario_type} scenario")
            return True
        else:
            print(f"Unknown scenario type: {scenario_type}")
            return False

    def print_config(self):
        """
        Print the current environment configuration
        """
        print("Environment Configuration:")
        print(f"  Scene: {self.scene_name}")
        print(f"  Gravity: {self.gravity} m/s^2")
        print(f"  Time of Day: {self.time_of_day}")
        
        print("\nLighting Configuration:")
        for light_name, light_config in self.lighting.items():
            if isinstance(light_config, dict) and "enabled" in light_config:
                status = "ON" if light_config["enabled"] else "OFF"
                print(f"  {light_name}: {status}")
                print(f"    - Intensity: {light_config.get('intensity', 'N/A')}")
                print(f"    - Color: {light_config.get('color', 'N/A')}")
                if 'position' in light_config:
                    print(f"    - Position: {light_config['position']}")
            elif light_name == "additional_lights":
                print(f"  {light_name}: {len(light_config)} lights")
                for i, light in enumerate(light_config):
                    print(f"    Light {i+1}: {light['type']} at {light['position']}")
        
        print("\nEnvironment Settings:")
        print(f"  Ground size: {self.environment['ground_plane']['size']}m")
        print(f"  Sky type: {self.environment['sky']['sky_type']}")
        
        print("\nWeather Settings:")
        print(f"  Precipitation: {self.weather['precipitation']}")
        print(f"  Fog density: {self.weather['fog_density']}")
        print(f"  Wind: {self.weather['wind_speed']} m/s")

def setup_environment_for_humanoid():
    """
    Set up the environment specifically optimized for humanoid robot simulation
    """
    print("Setting up environment optimized for humanoid robot simulation...")
    
    # Create environment configuration
    env_config = EnvironmentConfig()
    
    # Configure for typical humanoid scenario (indoor office)
    env_config.configure_for_scenario("indoor_office")
    
    # Adjust for humanoid needs: clear sight lines, appropriate lighting
    # Add lights at robot eye level for better camera simulation
    env_config.add_dynamic_light("Sphere", [0, 2, 1.5], intensity=150, color=[0.95, 0.95, 0.9])  # At robot head level
    env_config.add_dynamic_light("Sphere", [2, 0, 1.5], intensity=100, color=[0.9, 0.9, 0.8])   # Additional lighting
    
    # Make sure the ground has appropriate friction for humanoid walking
    env_config.environment["ground_plane"]["material"]["static_friction"] = 0.7
    env_config.environment["ground_plane"]["material"]["dynamic_friction"] = 0.7
    
    print("Environment optimized for humanoid robot simulation:")
    print("  - Adequate lighting for camera sensors")
    print("  - Proper friction for bipedal locomotion")
    print("  - Clear sight lines for perception tasks")
    
    return env_config

if __name__ == "__main__":
    print("Isaac Sim Environment Configuration")
    print("=" * 40)
    
    # Set up environment optimized for humanoid
    humanoid_env = setup_environment_for_humanoid()
    
    print("\nFinal Environment Configuration:")
    print("-" * 35)
    humanoid_env.print_config()
    
    print(f"\nEnvironment is ready for humanoid robot simulation!")
    print("The configuration provides optimal conditions for perception and navigation tasks.")