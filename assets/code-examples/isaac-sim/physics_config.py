#!/usr/bin/env python3
"""
Physics Configuration Example for Isaac Sim
This script demonstrates how to configure physics parameters for humanoid robot simulation.
"""

class PhysicsConfig:
    """
    Class to represent physics configuration for Isaac Sim
    """
    def __init__(self):
        # Gravity settings
        self.gravity = -9.81  # m/s^2 (negative for downward)
        
        # Solver settings
        self.solver_type = "TGS"  # Time-stepping Gauss-Seidel
        self.max_velocity_iterations = 25
        self.max_position_iterations = 5
        
        # Material properties
        self.default_static_friction = 0.5
        self.default_dynamic_friction = 0.5
        self.default_restitution = 0.0  # Bounciness (0 = no bounce)
        
        # Simulation settings
        self.time_step = 1.0/60.0  # 60 FPS
        self.enable_ccd = False  # Continuous collision detection
        self.ccd_threshold = 0.001
        
        # Joint settings
        self.joint_damping = 0.1
        self.joint_friction = 0.1
        
        # Collision settings
        self.enable_collisions = True
        self.collision_margin = 0.001

    def get_config_dict(self):
        """
        Return configuration as dictionary
        """
        return {
            'gravity': self.gravity,
            'solver_type': self.solver_type,
            'max_velocity_iterations': self.max_velocity_iterations,
            'max_position_iterations': self.max_position_iterations,
            'default_static_friction': self.default_static_friction,
            'default_dynamic_friction': self.default_dynamic_friction,
            'default_restitution': self.default_restitution,
            'time_step': self.time_step,
            'enable_ccd': self.enable_ccd,
            'ccd_threshold': self.ccd_threshold,
            'joint_damping': self.joint_damping,
            'joint_friction': self.joint_friction,
            'enable_collisions': self.enable_collisions,
            'collision_margin': self.collision_margin
        }
    
    def print_config(self):
        """
        Print the physics configuration
        """
        print("Physics Configuration:")
        print(f"  Gravity: {self.gravity} m/s^2")
        print(f"  Solver: {self.solver_type}")
        print(f"  Time Step: {self.time_step} s")
        print(f"  Static Friction: {self.default_static_friction}")
        print(f"  Dynamic Friction: {self.default_dynamic_friction}")
        print(f"  Restitution: {self.default_restitution}")
        print(f"  Max Velocity Iterations: {self.max_velocity_iterations}")
        print(f"  Max Position Iterations: {self.max_position_iterations}")
        print(f"  Joint Damping: {self.joint_damping}")
        print(f"  Joint Friction: {self.joint_friction}")
        print(f"  Enable Collisions: {self.enable_collisions}")

def configure_humanoid_physics():
    """
    Configure physics specifically for humanoid robot simulation
    """
    print("Configuring physics for humanoid robot simulation...")
    
    # Create default configuration
    config = PhysicsConfig()
    
    # Adjust for humanoid-specific needs
    config.joint_damping = 0.05  # Lower damping for more natural movement
    config.joint_friction = 0.02  # Lower friction for smoother joints
    config.time_step = 1.0/100.0  # Higher fidelity for precise control
    
    # Specific parameters for humanoid stability
    config.collision_margin = 0.0005  # Smaller margin for precise collision detection
    config.enable_ccd = True  # Enable CCD for fast-moving limbs
    config.ccd_threshold = 0.0001  # Lower threshold for better CCD accuracy
    
    print("Humanoid-specific physics parameters applied:")
    print(f"  - Time step: {config.time_step}s (higher fidelity)")
    print(f"  - Joint damping: {config.joint_damping} (lower for natural movement)")
    print(f"  - Joint friction: {config.joint_friction} (lower for smooth joints)")
    print(f"  - Collision margin: {config.collision_margin}m (precise detection)")
    print(f"  - CCD enabled: {config.enable_ccd} (accurate fast movement)")
    
    return config

def validate_physics_config(config):
    """
    Validate physics configuration parameters
    """
    errors = []
    
    # Check gravity is reasonable
    if abs(config.gravity) < 1.0 or abs(config.gravity) > 20.0:
        errors.append(f"Gravity value ({config.gravity}) seems unrealistic")
    
    # Check time step is reasonable
    if config.time_step <= 0 or config.time_step > 1.0/30.0:
        errors.append(f"Time step ({config.time_step}) may be too large for stable simulation")
    
    # Check friction values are in valid range
    if config.default_static_friction < 0 or config.default_static_friction > 10:
        errors.append(f"Static friction ({config.default_static_friction}) is out of expected range")
    
    if config.default_dynamic_friction < 0 or config.default_dynamic_friction > 10:
        errors.append(f"Dynamic friction ({config.default_dynamic_friction}) is out of expected range")
    
    # Check restitution is reasonable
    if config.default_restitution < 0 or config.default_restitution > 1:
        errors.append(f"Restitution ({config.default_restitution}) should be between 0 and 1")
    
    if errors:
        print("Validation errors found:")
        for error in errors:
            print(f"  - {error}")
        return False
    else:
        print("Physics configuration validated successfully!")
        return True

if __name__ == "__main__":
    print("Isaac Sim Physics Configuration Example")
    print("=" * 45)
    
    # Configure physics for humanoid
    physics_config = configure_humanoid_physics()
    
    print("\nFinal Physics Configuration:")
    physics_config.print_config()
    
    print("\nValidating configuration...")
    is_valid = validate_physics_config(physics_config)
    
    if is_valid:
        print(f"\nPhysics configuration is ready for humanoid simulation!")
        print(f"Use the following parameters in Isaac Sim:")
        print(f"  - Set gravity to {physics_config.gravity} m/s^2")
        print(f"  - Set solver to {physics_config.solver_type}")
        print(f"  - Set time step to {physics_config.time_step} seconds")
    else:
        print(f"\nPhysics configuration has validation errors!")