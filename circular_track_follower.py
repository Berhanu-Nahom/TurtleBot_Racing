#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from sensor_msgs.msg import LaserScan
from rclpy.qos import ReliabilityPolicy, QoSProfile
import numpy as np
import time

class CircularTrackFollower(Node):
    """
    Circular Track Follower for TurtleBot3
    
    This node makes the robot follow a circular race track by:
    1. Maintaining a constant distance from the wall on one side (wall-following)
    2. Adjusting turning radius to stay on track
    3. Detecting and counting laps
    
    The robot uses LIDAR to follow the inner or outer wall of the circular track.
    """
    
    def __init__(self):
        super().__init__('circular_track_follower')
        
        # Publishers & Subscribers
        self.cmd_vel_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        self.scan_sub = self.create_subscription(
            LaserScan,
            '/scan',
            self.scan_callback,
            QoSProfile(depth=10, reliability=ReliabilityPolicy.BEST_EFFORT))
        
        # Parameters - Optimized for circular racing
        self.declare_parameter('follow_side', 'right')  # 'right' or 'left' wall
        self.declare_parameter('target_distance', 0.40)  # Target distance from outer wall
        self.declare_parameter('max_distance', 0.60)     # Max allowed distance
        self.declare_parameter('min_distance', 0.25)     # Min safe distance from obstacles
        self.declare_parameter('base_speed', 0.18)       # Base linear velocity (faster for racing)
        self.declare_parameter('max_speed', 0.22)        # Max linear velocity
        self.declare_parameter('turn_gain', 1.2)         # PID gain for smooth turning
        
        self.follow_side = self.get_parameter('follow_side').value
        self.target_distance = self.get_parameter('target_distance').value
        self.max_distance = self.get_parameter('max_distance').value
        self.min_distance = self.get_parameter('min_distance').value
        self.base_speed = self.get_parameter('base_speed').value
        self.max_speed = self.get_parameter('max_speed').value
        self.turn_gain = self.get_parameter('turn_gain').value
        
        # State variables
        self.latest_scan = None
        self.lap_count = 0
        self.total_distance = 0.0
        self.last_time = None
        self.lap_start_distance = 0.0
        
        # Control timer (20 Hz for smooth control)
        self.timer = self.create_timer(0.05, self.control_loop)
        
        self.get_logger().info('Circular Track Follower initialized!')
        self.get_logger().info(f'Following {self.follow_side} wall at {self.target_distance}m distance')
        
    def scan_callback(self, msg):
        """Process LIDAR scan data"""
        scan_range = msg.ranges
        # Replace infinity/NaN with max range
        self.latest_scan = [x if (x != float('inf') and not np.isnan(x)) else 3.5 
                           for x in scan_range]
    
    def get_wall_distance(self):
        """Get distance to the outer wall (right side for circular track)"""
        if self.latest_scan is None or len(self.latest_scan) < 360:
            return self.target_distance
        
        if self.follow_side == 'right':
            # Right side: 270 degrees (outer wall)
            sector = self.latest_scan[250:290]
        else:
            # Left side: 90 degrees
            sector = self.latest_scan[70:110]
        
        if not sector:
            return self.target_distance
        
        # Use median instead of min for smoother following
        return np.median(sector)
    
    def get_front_distance(self):
        """Get minimum distance in front"""
        if self.latest_scan is None:
            return float('inf')
        
        # Front sector: ±20 degrees
        front_left = self.latest_scan[-20:] if len(self.latest_scan) > 20 else []
        front_right = self.latest_scan[:20] if len(self.latest_scan) > 20 else []
        front_sector = front_left + front_right
        
        return min(front_sector) if front_sector else float('inf')
    
    def get_front_left_distance(self):
        """Get distance at 45 degrees left"""
        if self.latest_scan is None or len(self.latest_scan) < 360:
            return float('inf')
        sector = self.latest_scan[30:60]
        return min(sector) if sector else float('inf')
    
    def get_front_right_distance(self):
        """Get distance at 45 degrees right"""
        if self.latest_scan is None or len(self.latest_scan) < 360:
            return float('inf')
        sector = self.latest_scan[300:330]
        return min(sector) if sector else float('inf')
    
    def get_inner_obstacle_distance(self):
        """Get distance to inner obstacle (center of circular track)"""
        if self.latest_scan is None or len(self.latest_scan) < 360:
            return float('inf')
        # Left side sensors (inner obstacle when following right wall)
        sector = self.latest_scan[70:110]
        return min(sector) if sector else float('inf')
    
    def calculate_speed(self, wall_dist, front_dist, inner_dist):
        """Calculate linear speed based on distances - optimized for racing"""
        # Emergency slow down if obstacle directly ahead
        if front_dist < 0.30:
            return self.base_speed * 0.4
        
        # Slow down if too close to inner obstacle
        if inner_dist < self.min_distance:
            return self.base_speed * 0.6
        
        # Slight speed reduction when too close to outer wall
        if wall_dist < self.min_distance + 0.05:
            return self.base_speed * 0.85
        
        # Full speed when in good position
        return self.max_speed
    
    def calculate_angular_velocity(self, wall_dist):
        """
        Calculate angular velocity using proportional control
        Positive = turn left (counter-clockwise)
        Negative = turn right (clockwise)
        """
        # Error: difference from target distance
        error = wall_dist - self.target_distance
        
        if self.follow_side == 'right':
            # Following right wall: if too far, turn right (negative)
            angular_z = -error * self.turn_gain
        else:
            # Following left wall: if too far, turn left (positive)
            angular_z = error * self.turn_gain
        
        # Clamp angular velocity
        max_angular = 0.8
        angular_z = np.clip(angular_z, -max_angular, max_angular)
        
        return angular_z
    
    def control_loop(self):
        """Main control loop - smooth circular racing with obstacle avoidance"""
        if self.latest_scan is None:
            self.get_logger().info('Waiting for LIDAR data...', throttle_duration_sec=2.0)
            return
        
        # Get sensor readings
        wall_dist = self.get_wall_distance()      # Outer wall (right)
        front_dist = self.get_front_distance()     # Front obstacles
        inner_dist = self.get_inner_obstacle_distance()  # Inner obstacle
        
        # Calculate velocities
        linear_speed = self.calculate_speed(wall_dist, front_dist, inner_dist)
        angular_speed = self.calculate_angular_velocity(wall_dist)
        
        # NO EMERGENCY STOP - just slow down smoothly
        # This keeps the robot moving continuously for racing
        if front_dist < 0.20 or inner_dist < 0.20:
            linear_speed *= 0.3  # Slow down but keep moving
            self.get_logger().warn(f'Close to obstacle - Front: {front_dist:.2f}m, Inner: {inner_dist:.2f}m', 
                                  throttle_duration_sec=1.0)
        
        # Publish velocity command
        twist = Twist()
        twist.linear.x = linear_speed
        twist.angular.z = angular_speed
        self.cmd_vel_pub.publish(twist)
        
        # Track distance (rough estimate)
        current_time = time.time()
        if self.last_time is not None:
            dt = current_time - self.last_time
            self.total_distance += linear_speed * dt
            
            # Detect lap completion (simple heuristic: every ~3-4 meters for small track)
            # You can adjust this based on your track size
            lap_distance = 3.14 * 2 * 0.5  # Approximate for 0.5m radius circle
            if self.total_distance - self.lap_start_distance > lap_distance:
                self.lap_count += 1
                self.lap_start_distance = self.total_distance
                self.get_logger().info(f'=== LAP {self.lap_count} COMPLETED === (Distance: {self.total_distance:.2f}m)')
        
        self.last_time = current_time
        
        # Log status periodically
        if int(time.time() * 2) % 4 == 0:  # Every 2 seconds
            self.get_logger().info(
                f'Wall: {wall_dist:.2f}m, Front: {front_dist:.2f}m, '
                f'Speed: {linear_speed:.2f}m/s, Turn: {angular_speed:.2f}rad/s, '
                f'Laps: {self.lap_count}',
                throttle_duration_sec=2.0)
    
    def stop_robot(self):
        """Stop the robot"""
        twist = Twist()
        twist.linear.x = 0.0
        twist.angular.z = 0.0
        self.cmd_vel_pub.publish(twist)
        self.get_logger().info(f'Robot stopped after {self.lap_count} laps, {self.total_distance:.2f}m traveled')


def main(args=None):
    rclpy.init(args=args)
    
    node = CircularTrackFollower()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info('Keyboard interrupt detected')
    finally:
        node.stop_robot()
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
