# ROS2 Action Sequences

ROS 2 actions are a crucial communication pattern for long-running tasks in robotics, making them ideal for Vision-Language-Action (VLA) systems where tasks like navigation, manipulation, and perception can take significant time to complete. This chapter explores how to design and implement action sequences for VLA applications.

## Understanding ROS 2 Actions

Unlike topics (continuous data streams) or services (request-response), actions are designed for:
- Long-running tasks with ongoing feedback
- Tasks that can be preempted or canceled
- Sequences of operations with intermediate status updates

### Action Structure

An action definition consists of three parts:
- **Goal**: Request sent to start an action
- **Feedback**: Ongoing updates during execution
- **Result**: Final outcome when the action completes

## VLA Action Design

In VLA systems, actions are typically organized by functionality:

### Navigation Actions
- `NavigateToPose`: Move the robot to a specific location
- `FollowWaypoints`: Navigate through a sequence of locations
- `ComputePathToPose`: Plan a path without executing it

### Manipulation Actions
- `PickUpObject`: Grasp an object from the environment
- `PlaceObject`: Place an object at a specific location
- `MoveGroup`: Move robot arms to specific configurations

### Perception Actions
- `DetectObjects`: Identify objects in the environment
- `RecognizeScene`: Understand the current scene context
- `TrackObject`: Follow a specific object over time

## Action Sequence Management

For complex VLA tasks, multiple actions may need to be sequenced together:

1. **Path Planning** → `ComputePathToPose`
2. **Navigation** → `NavigateToPose`
3. **Object Detection** → `DetectObjects`
4. **Manipulation** → `PickUpObject`
5. **Placement** → `PlaceObject`

### Sequence Execution Patterns

**Sequential Execution**: Each action must complete before the next begins
**Concurrent Execution**: Multiple actions can run in parallel if they don't conflict
**Conditional Execution**: Next action depends on the result of the current action

## Implementation Example

Here's an example of how an action sequence might be implemented:

```python
import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped
from nav2_msgs.action import NavigateToPose
from example_interfaces.action import FollowWaypoints


class ActionSequenceManager(Node):
    def __init__(self):
        super().__init__('action_sequence_manager')
        
        # Create action clients for navigation
        self.nav_client = ActionClient(
            self, 
            NavigateToPose, 
            'navigate_to_pose'
        )
        
        self.waypoint_client = ActionClient(
            self,
            FollowWaypoints,
            'follow_waypoints'
        )
    
    def execute_navigation_sequence(self, waypoints):
        """
        Execute a sequence of navigation actions.
        
        Args:
            waypoints: List of PoseStamped objects defining the path
        """
        # Send the sequence of waypoints to the navigation system
        goal_msg = FollowWaypoints.Goal()
        goal_msg.poses = waypoints
        
        self.nav_client.wait_for_server()
        future = self.nav_client.send_goal_async(
            goal_msg,
            feedback_callback=self.feedback_callback
        )
        
        future.add_done_callback(self.goal_response_callback)
    
    def feedback_callback(self, feedback_msg):
        """Handle feedback during action execution."""
        self.get_logger().info(
            f'Navigation progress: {feedback_msg.feedback.current_waypoint}'
        )
    
    def goal_response_callback(self, future):
        """Handle goal response."""
        goal_handle = future.result()
        if not goal_handle.accepted:
            self.get_logger().info('Goal rejected')
            return
            
        self.get_logger().info('Goal accepted')
        result_future = goal_handle.get_result_async()
        result_future.add_done_callback(self.result_callback)
    
    def result_callback(self, future):
        """Handle action result."""
        result = future.result().result
        self.get_logger().info(f'Navigation result: {result}')
```

## Action Integration with VLA Pipeline

The VLA pipeline integrates actions to execute complex tasks:

```
Natural Language → LLM Plan → Action Sequence → ROS 2 Execution → Result
```

### The Planning Phase
1. LLM interprets the command and identifies required actions
2. Actions are sequenced with proper dependencies
3. Parameters are extracted from the command

### The Execution Phase
1. Actions are sent to appropriate action servers
2. Progress is monitored and reported
3. Errors are handled with appropriate fallbacks

## Best Practices

### Error Handling
- Always handle action rejection or failure
- Implement retry logic for transient failures
- Gracefully degrade functionality when actions fail

### Feedback Management
- Provide meaningful feedback to the user during long operations
- Use intermediate results to keep the user informed
- Implement timeouts to avoid indefinite waiting

### Resource Management
- Consider robot capabilities when sequencing actions
- Coordinate multiple action clients to avoid conflicts
- Monitor system resources during action execution

## Learning Outcomes

After completing this chapter, you should be able to:
- Explain the role of ROS 2 actions in VLA systems
- Design action sequences for complex robotic tasks
- Implement action clients and servers for VLA applications
- Handle action execution, feedback, and error conditions
- Integrate actions into the broader VLA pipeline