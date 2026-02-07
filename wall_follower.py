#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from sensor_msgs.msg import LaserScan
from rclpy.qos import QoSProfile, QoSReliabilityPolicy, QoSHistoryPolicy
import numpy as np

class SquareFollower(Node):
    def __init__(self):
        super().__init__('square_track_follower')

        # --- WALL FOLLOWING PARAMETERS ---
        self.FORWARD_SPEED = 0.15        # Constant forward speed
        self.TARGET_WALL_DISTANCE = 0.35 # Desired distance from right wall
        self.MIN_FRONT_DISTANCE = 0.30   # Distance to start turning at corners
        
        # PID-like gains for smooth wall following
        self.Kp = 2.0  # Proportional gain for angular correction
        
        # --- ROS SETUP ---
        self.cmd_vel_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        
        qos_profile = QoSProfile(
            reliability=QoSReliabilityPolicy.BEST_EFFORT,
            history=QoSHistoryPolicy.KEEP_LAST,
            depth=10
        )
        self.scan_sub = self.create_subscription(
            LaserScan, '/scan', self.scan_callback, qos_profile
        )
        self.latest_scan = None
        
        self.timer = self.create_timer(0.1, self.control_loop)
        
        print("[INFO] Wall-Following Square Track Follower Initialized")
        print(f"[INFO] Target wall distance: {self.TARGET_WALL_DISTANCE}m")

    def scan_callback(self, msg):
        self.latest_scan = msg.ranges

    def get_range(self, angle_deg):
        """Get distance at specific angle (0=front, 90=left, 270=right)"""
        if self.latest_scan is None:
            return 3.5
        
        # Convert angle to index (360 laser points, 0-359)
        idx = int(angle_deg) % 360
        dist = self.latest_scan[idx]
        
        # Return valid distance or max range
        if 0.05 < dist < 3.5:
            return dist
        return 3.5
    
    def get_min_range_sector(self, start_angle, end_angle):
        """Get minimum distance in an angular sector"""
        if self.latest_scan is None:
            return 3.5
        
        distances = []
        for angle in range(start_angle, end_angle):
            idx = angle % 360
            dist = self.latest_scan[idx]
            if 0.05 < dist < 3.5:
                distances.append(dist)
        
        return min(distances) if distances else 3.5

    def control_loop(self):
        if self.latest_scan is None:
            print("⏳ Waiting for Lidar...", end='\r')
            return

        twist = Twist()
        
        # Get sensor readings
        front_dist = self.get_min_range_sector(355, 5)     # Front (±5 degrees)
        right_dist = self.get_range(270)                   # Right side (90° right)
        front_right = self.get_range(315)                  # Front-right diagonal
        
        # --- WALL-FOLLOWING LOGIC ---
        
        # Always move forward
        twist.linear.x = self.FORWARD_SPEED
        
        # Check if corner detected (wall in front)
        if front_dist < self.MIN_FRONT_DISTANCE:
            # Turn left sharply at corners
            twist.angular.z = 0.8
            print(f"🔄 Corner detected! Turning... (front: {front_dist:.2f}m)", end='\r')
        
        else:
            # Follow right wall with proportional control
            error = right_dist - self.TARGET_WALL_DISTANCE
            
            # Positive error = too far from wall → turn right (negative angular)
            # Negative error = too close to wall → turn left (positive angular)
            twist.angular.z = -self.Kp * error
            
            # Clamp angular velocity
            twist.angular.z = max(-1.0, min(1.0, twist.angular.z))
            
            print(f"📍 Following wall | Right: {right_dist:.2f}m | Front: {front_dist:.2f}m | Turn: {twist.angular.z:.2f}", end='\r')

        self.cmd_vel_pub.publish(twist)

def main(args=None):
    rclpy.init(args=args)
    node = SquareFollower()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.cmd_vel_pub.publish(Twist())
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
