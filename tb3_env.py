import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from sensor_msgs.msg import LaserScan
from rclpy.qos import ReliabilityPolicy, QoSProfile
import math
import numpy as np

class TurtleBotEnv(Node):
    def __init__(self):
        super().__init__('turtlebot_env')
        
        # Publishers & Subscribers
        self.cmd_vel_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        self.scan_sub = self.create_subscription(
            LaserScan, 
            '/scan', 
            self.scan_callback, 
            QoSProfile(depth=10, reliability=ReliabilityPolicy.BEST_EFFORT))
        
        self.latest_scan = None
        self.collision = False

    def scan_callback(self, msg):
        # Simplify 360 scan into fewer sectors (e.g., 24)
        scan_range = msg.ranges
        # Replace infinity/zeros with max range
        self.latest_scan = [x if x != float('inf') and not math.isnan(x) else 3.5 for x in scan_range]
        
        # Check collision (if object is closer than 0.15m)
        if min(self.latest_scan) < 0.15:
            self.collision = True
        else:
            self.collision = False

    def step(self, action):
        # 1. Execute Action
        twist = Twist()
        if action == 0: # Forward
            twist.linear.x = 0.15
            twist.angular.z = 0.0
        elif action == 1: # Left
            twist.linear.x = 0.10
            twist.angular.z = 0.5
        elif action == 2: # Right
            twist.linear.x = 0.10
            twist.angular.z = -0.5
            
        self.cmd_vel_pub.publish(twist)
        
        # 2. Get sensor readings for reward calculation
        if self.latest_scan is None:
            state = np.zeros(24)
            return state, 0, False
            
        # Front distance (center ±10 degrees)
        front_readings = self.latest_scan[0:10] + self.latest_scan[-10:]
        front_dist = min(front_readings) if front_readings else 3.5
        
        # Right side distance (270° ±15 degrees for wall following)
        right_readings = self.latest_scan[260:280]
        right_dist = min(right_readings) if right_readings else 3.5
        
        # Left side distance
        left_readings = self.latest_scan[80:100]
        left_dist = min(left_readings) if left_readings else 3.5
        
        # 3. Calculate Reward
        reward = 0
        done = False
        
        # COLLISION PENALTY (highest priority)
        if self.collision or front_dist < 0.15:
            reward = -200  # Very high penalty for collision
            done = True
            stop = Twist()
            self.cmd_vel_pub.publish(stop)
        
        # Too close to wall (danger zone)
        elif front_dist < 0.25:
            reward = -50  # Strong penalty for getting too close
        
        else:
            # Base reward for staying alive and moving
            reward = 1.0
            
            # WALL-FOLLOWING REWARD (encourage staying near right wall)
            target_wall_dist = 0.35  # Ideal distance from wall
            if 0.25 < right_dist < 0.55:  # Wall detected on right
                wall_error = abs(right_dist - target_wall_dist)
                wall_reward = 10.0 * (1.0 - wall_error)  # Higher reward when close to target
                reward += wall_reward
            
            # Forward motion bonus
            if action == 0:  # Moving forward
                reward += 5.0
            
            # Penalize excessive turning when not at corners
            if action in [1, 2] and front_dist > 0.5:
                reward -= 2.0  # Discourage random turning
                
        # 4. Return State (Scan data simplified to 24 sectors)
        state = self.latest_scan[::15]  # Take every 15th ray (24 inputs)
        
        return np.array(state), reward, done

    def reset(self):
        # NOTE: In Real Robot, you cannot "Reset" position automatically.
        # In Simulation, you call the Gazebo reset service.
        # For this template, we just stop the robot.
        stop = Twist()
        self.cmd_vel_pub.publish(stop)
        self.collision = False
        return np.array(self.latest_scan[::15])