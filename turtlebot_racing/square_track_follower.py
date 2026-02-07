#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from sensor_msgs.msg import LaserScan
from rclpy.qos import QoSProfile, QoSReliabilityPolicy, QoSHistoryPolicy
import time

class SquareFollower(Node):
    def __init__(self):
        super().__init__('square_track_follower')

        # --- WALL DETECTION PARAMETERS ---
        self.FORWARD_SPEED = 0.15
        self.TURN_SPEED = 0.8
        
        self.WALL_DISTANCE = 0.30     # Distance to detect wall and start turning
        self.TURN_TIME = 1.8          # Time to complete 90-degree turn
        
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
        
        # State Machine: FORWARD -> TURNING -> FORWARD (wall-triggered)
        self.state = "FORWARD"
        self.turn_start_time = 0
        
        self.timer = self.create_timer(0.1, self.control_loop)
        
        print("[INFO] Wall-Detection Square Track Follower Initialized")
        print(f"[INFO] Moves forward until {self.WALL_DISTANCE}m from wall, then turns")

    def scan_callback(self, msg):
        self.latest_scan = msg.ranges

    def get_front_dist(self):
        if self.latest_scan is None: return 3.5
        # Check center 20 degrees
        raw = self.latest_scan
        front_data = raw[0:10] + raw[-10:]
        # Filter valid data
        valid = [x for x in front_data if 0.05 < x < 3.5]
        if not valid: return 3.5 # Assume clear if no data
        return min(valid)

    def control_loop(self):
        if self.latest_scan is None:
            print("⏳ Waiting for Lidar...", end='\r')
            return

        front_dist = self.get_front_dist()
        twist = Twist()
        current_time = time.time()

        # --- WALL-DETECTION STATE MACHINE ---

        # 1. FORWARD STATE - Move until wall detected
        if self.state == "FORWARD":
            if front_dist < self.WALL_DISTANCE:
                # Wall detected! Start turning
                print(f"\n🛑 Wall detected at {front_dist:.2f}m! Starting turn...")
                self.state = "TURNING"
                self.turn_start_time = current_time
                twist.linear.x = 0.0
                twist.angular.z = self.TURN_SPEED
            else:
                # Keep moving forward
                print(f"⬆️  Moving forward... (wall: {front_dist:.2f}m)", end='\r')
                twist.linear.x = self.FORWARD_SPEED
                twist.angular.z = 0.0
        
        # 2. TURNING STATE - Turn for fixed time, then go forward again
        elif self.state == "TURNING":
            elapsed = current_time - self.turn_start_time
            if elapsed > self.TURN_TIME:
                # Turn complete, resume forward
                print(f"✅ Turn complete! Moving forward again.\n")
                self.state = "FORWARD"
                twist.linear.x = self.FORWARD_SPEED
                twist.angular.z = 0.0
            else:
                # Continue turning
                print(f"🔄 Turning... ({elapsed:.1f}s/{self.TURN_TIME}s)", end='\r')
                twist.linear.x = 0.0
                twist.angular.z = self.TURN_SPEED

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