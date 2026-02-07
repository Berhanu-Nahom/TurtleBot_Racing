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
        
        # Parameters - Optimized for FAST & SMOOTH racing
        self.declare_parameter('follow_side', 'right')  # 'right' or 'left' wall
        self.declare_parameter('target_distance', 0.37)  # Target distance from outer wall
        self.declare_parameter('max_distance', 0.50)     # Max allowed distance
        self.declare_parameter('min_distance', 0.25)     # Min safe distance
        self.declare_parameter('base_speed', 0.15)       # Faster base speed
        self.declare_parameter('max_speed', 0.18)        # Faster max speed
        self.declare_parameter('turn_gain', 0.75)        # Even lower gain for ultra-smooth turning
        self.declare_parameter('base_angular', 0.32)     # Gentler base turn for smooth arcs
        
        self.follow_side = self.get_parameter('follow_side').value
        self.target_distance = self.get_parameter('target_distance').value
        self.max_distance = self.get_parameter('max_distance').value
        self.min_distance = self.get_parameter('min_distance').value
        self.base_speed = self.get_parameter('base_speed').value
        self.max_speed = self.get_parameter('max_speed').value
        self.turn_gain = self.get_parameter('turn_gain').value
        self.base_angular = self.get_parameter('base_angular').value
        
        # State variables
        self.latest_scan = None
        self.lap_count = 0
        self.total_distance = 0.0
        self.last_time = None
        self.lap_start_distance = 0.0
        
        # Smoothing variables for gentle motion
        self.prev_angular_speed = 0.0
        self.prev_linear_speed = 0.0
        self.motion_started = False
        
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
        # Left side sensors (inner obstacle when following right wall) - WIDER range
        sector = self.latest_scan[60:120]  # Expanded from 70:110 to 60:120
        return min(sector) if sector else float('inf')
    
    def get_left_distance(self):
        """Get distance on left side"""
        if self.latest_scan is None or len(self.latest_scan) < 360:
            return float('inf')
        sector = self.latest_scan[75:105]  # 90° left
        return min(sector) if sector else float('inf')
    
    def get_right_distance(self):
        """Get distance on right side"""
        if self.latest_scan is None or len(self.latest_scan) < 360:
            return float('inf')
        sector = self.latest_scan[255:285]  # 270° right
        return min(sector) if sector else float('inf')
    
    def calculate_speed(self, wall_dist, front_dist, inner_dist):
        """Calculate linear speed - smooth gradual changes"""
        # CRITICAL: Slow when very close to obstacles
        if front_dist < 0.30 or inner_dist < 0.28:
            return 0.07  # Minimum speed (increased from 0.05 for flow)
        
        # Strong slow down when detecting obstacles
        if inner_dist < 0.45 or front_dist < 0.45:
            return self.base_speed * 0.55  # 55% speed
        
        # Moderate slow down when approaching
        if inner_dist < 0.55 or front_dist < 0.50 or wall_dist < 0.25:
            return self.base_speed * 0.75  # 75% speed
        
        # Full speed when clear - smooth cruising
        return self.max_speed
    
    def calculate_angular_velocity(self, wall_dist):
        """
        Calculate angular velocity for SMOOTH CIRCULAR motion
        Base circular motion + wall-following correction for gentle curves
        Positive = turn left (counter-clockwise)
        Negative = turn right (clockwise)
        """
        # Start with constant circular motion
        if self.follow_side == 'right':
            # Following right wall = turn left (counter-clockwise)
            base_turn = self.base_angular
        else:
            # Following left wall = turn right (clockwise)
            base_turn = -self.base_angular
        
        # Add gentle correction based on wall distance
        error = wall_dist - self.target_distance
        correction = -error * self.turn_gain if self.follow_side == 'right' else error * self.turn_gain
        
        # Combine base circular motion + wall correction
        angular_z = base_turn + correction
        
        # Clamp angular velocity for smooth motion
        max_angular = 0.6  # Lower max for smoother curves
        angular_z = np.clip(angular_z, -max_angular, max_angular)
        
        return angular_z
    
    def control_loop(self):
        """Main control loop - smooth circular racing with obstacle avoidance"""
        if self.latest_scan is None:
            self.get_logger().info('Waiting for LIDAR data...', throttle_duration_sec=2.0)
            return
        
        # Get sensor readings from ALL directions
        wall_dist = self.get_wall_distance()      # Outer wall (right)
        front_dist = self.get_front_distance()     # Front obstacles
        inner_dist = self.get_inner_obstacle_distance()  # Inner obstacle (LEFT side)
        left_dist = self.get_left_distance()       # Left clearance
        right_dist = self.get_right_distance()     # Right clearance
        
        # FALLBACK: If no walls detected (all inf), use default circular motion
        if wall_dist == float('inf') and front_dist == float('inf') and inner_dist == float('inf'):
            # No walls detected - just do circular motion to find track
            linear_speed = self.max_speed
            angular_speed = self.base_angular
            self.get_logger().info('🔍 Searching for track - circular motion', throttle_duration_sec=1.0)
        else:
            # Normal operation - calculate based on sensors
            linear_speed = self.calculate_speed(wall_dist, front_dist, inner_dist)
            angular_speed = self.calculate_angular_velocity(wall_dist)
        
        # SMOOTH OBSTACLE AVOIDANCE - gradual adjustments
        # Priority 1: INNER OBSTACLE (most critical for circular track)
        if inner_dist < 0.35:
            # Inner obstacle detected - MODERATE turn away for smoothness
            angular_speed = -0.45  # Reduced from 0.6 for smoother motion
            self.get_logger().warn(f'🔴 Inner obstacle at {inner_dist:.2f}m - Turning right', 
                                  throttle_duration_sec=0.3)
        
        # Priority 2: FRONT OBSTACLE - decide left or right
        elif front_dist < 0.35:
            # Check if both sides are blocked (robot facing wall directly)
            if left_dist == float('inf') and right_dist == float('inf'):
                # Both sides open or not detected - turn in circular direction
                angular_speed = self.base_angular  # Keep circular motion
                linear_speed = 0.06  # Very slow
                self.get_logger().warn(f'⚠️  Front blocked at {front_dist:.2f}m - Continuing turn', 
                                      throttle_duration_sec=0.3)
            elif left_dist > right_dist:
                # More space on left - turn LEFT smoothly
                angular_speed = 0.55
                self.get_logger().warn(f'⚠️  Front obstacle at {front_dist:.2f}m - Turning left', 
                                      throttle_duration_sec=0.3)
            else:
                # More space on right - turn RIGHT smoothly
                angular_speed = -0.55
                self.get_logger().warn(f'⚠️  Front obstacle at {front_dist:.2f}m - Turning right', 
                                      throttle_duration_sec=0.3)
        
        # Priority 3: Early warning - GENTLE avoidance
        elif front_dist < 0.50 or inner_dist < 0.50:
            # Gentle and smooth avoidance adjustment
            if inner_dist < front_dist:
                # Inner obstacle closer - gentle turn away
                angular_speed = max(angular_speed, -0.25)  # Reduced from 0.4
            else:
                # Front obstacle closer - gentle increase
                angular_speed *= 1.25  # Reduced from 1.5
        
        # ALWAYS MOVE FORWARD - never backward
        linear_speed = max(linear_speed, 0.06)  # Minimum 0.06 m/s forward
        
        # ULTRA-SMOOTH MOTION - apply exponential moving average filter
        # This prevents jerky movements by gradually transitioning speeds
        if self.motion_started:
            alpha = 0.25  # Lower alpha = smoother transitions
            linear_speed = alpha * linear_speed + (1 - alpha) * self.prev_linear_speed
            angular_speed = alpha * angular_speed + (1 - alpha) * self.prev_angular_speed
        else:
            # First motion - no smoothing to start moving immediately
            self.motion_started = True
        
        # Store for next iteration
        self.prev_linear_speed = linear_speed
        self.prev_angular_speed = angular_speed
        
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
                f'🏁 F:{front_dist:.2f}m L:{left_dist:.2f}m R:{right_dist:.2f}m Inner:{inner_dist:.2f}m | '
                f'Speed:{linear_speed:.2f} Turn:{angular_speed:.2f}',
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
