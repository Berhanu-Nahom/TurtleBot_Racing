#!/usr/bin/env python3
"""
Simple standalone test for RL Environment
Run this to test ONLY the environment (no training)
"""

import rclpy
from turtlebot_racing.tb3_env import TurtleBotEnv
import time

def main():
    print("="*50)
    print("RL ENVIRONMENT - STANDALONE TEST")
    print("="*50)
    print("\nThis will test the RL environment WITHOUT training")
    print("Make sure:")
    print("  1. Robot bringup is running on TurtleBot3")
    print("  2. Robot in clear space with some obstacles")
    print("\nPress Ctrl+C to stop\n")
    print("="*50)
    
    rclpy.init()
    env = TurtleBotEnv()
    
    print("\n⏳ Waiting for LIDAR data...")
    while env.latest_scan is None:
        rclpy.spin_once(env)
        time.sleep(0.1)
    
    print("✓ LIDAR data received!")
    print("\n--- Testing Environment Step Function ---\n")
    
    action_names = ["FORWARD", "LEFT", "RIGHT"]
    
    try:
        for i in range(15):
            # Cycle through actions
            action = i % 3
            
            print(f"\nStep {i+1}:")
            print(f"  Action: {action_names[action]}")
            
            # Take step
            state, reward, done = env.step(action)
            
            print(f"  Reward: {reward:.1f}")
            print(f"  Min Distance: {min(state):.2f}m")
            print(f"  Collision: {done}")
            
            rclpy.spin_once(env)
            time.sleep(0.5)
            
            if done:
                print("\n⚠️  COLLISION DETECTED - Episode ended")
                print("Resetting environment...\n")
                env.reset()
                time.sleep(2)
        
        print("\n✓ Environment test complete!")
        print("\nEnvironment is working correctly if you saw:")
        print("  ✓ Actions executed (robot moved)")
        print("  ✓ Rewards calculated")
        print("  ✓ States returned (distance values)")
        print("  ✓ Collision detection worked")
        
    except KeyboardInterrupt:
        print("\n\n[TEST STOPPED BY USER]")
        
    finally:
        env.reset()
        rclpy.shutdown()
        print("\n✓ Test complete\n")

if __name__ == '__main__':
    main()
