#!/usr/bin/env python3
"""
Simple standalone test for Square Track Follower
Run this to test ONLY the square track navigation
"""

import rclpy
from turtlebot_racing.square_track_follower import SquareTrackFollower

def main():
    print("="*50)
    print("SQUARE TRACK FOLLOWER - STANDALONE TEST")
    print("="*50)
    print("\nThis will test square/rectangular track navigation")
    print("Make sure:")
    print("  1. Robot bringup is running on TurtleBot3")
    print("  2. 4 boxes arranged in square (~1m sides)")
    print("  3. Robot positioned inside square")
    print("\nPress Ctrl+C to stop\n")
    print("="*50)
    
    rclpy.init()
    node = SquareTrackFollower()
    
    try:
        print("\n✓ Node initialized")
        print("✓ Starting square track following...")
        print("\nWatch for:")
        print("  - Forward motion")
        print("  - 90-degree turns")
        print("  - Lap completion messages\n")
        
        rclpy.spin(node)
        
    except KeyboardInterrupt:
        print("\n\n[TEST STOPPED BY USER]")
        print(f"Completed {node.turn_count} turns, {node.lap_count} laps")
        
    finally:
        node.stop_robot()
        node.destroy_node()
        rclpy.shutdown()
        print("\n✓ Test complete\n")

if __name__ == '__main__':
    main()
