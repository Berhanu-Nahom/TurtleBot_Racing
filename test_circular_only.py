#!/usr/bin/env python3
"""
Simple standalone test for Circular Track Follower
Run this to test ONLY the circular track navigation
"""

import rclpy
from turtlebot_racing.circular_track_follower import CircularTrackFollower

def main():
    print("="*50)
    print("CIRCULAR TRACK FOLLOWER - STANDALONE TEST")
    print("="*50)
    print("\nThis will test circular track navigation")
    print("Make sure:")
    print("  1. Robot bringup is running on TurtleBot3")
    print("  2. 8-12 boxes arranged in circle (~0.5-1m radius)")
    print("  3. Robot positioned on track")
    print("\nPress Ctrl+C to stop\n")
    print("="*50)
    
    rclpy.init()
    node = CircularTrackFollower()
    
    try:
        print("\n✓ Node initialized")
        print(f"✓ Following {node.follow_side} wall")
        print(f"✓ Target distance: {node.target_distance}m")
        print("\nWatch for:")
        print("  - Smooth circular motion")
        print("  - Constant wall distance")
        print("  - Lap completion messages\n")
        
        rclpy.spin(node)
        
    except KeyboardInterrupt:
        print("\n\n[TEST STOPPED BY USER]")
        print(f"Completed {node.lap_count} laps")
        print(f"Total distance: {node.total_distance:.2f}m")
        
    finally:
        node.stop_robot()
        node.destroy_node()
        rclpy.shutdown()
        print("\n✓ Test complete\n")

if __name__ == '__main__':
    main()
