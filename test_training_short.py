#!/usr/bin/env python3
"""
Simple standalone test for RL Training (short version)
Run this to test ONLY the training loop with 10 episodes
"""

import rclpy
import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
import random
from turtlebot_racing.tb3_env import TurtleBotEnv

class DQN(nn.Module):
    def __init__(self, input_dim, output_dim):
        super(DQN, self).__init__()
        self.fc1 = nn.Linear(input_dim, 64)
        self.fc2 = nn.Linear(64, 64)
        self.fc3 = nn.Linear(64, output_dim)
        
    def forward(self, x):
        x = torch.relu(self.fc1(x))
        x = torch.relu(self.fc2(x))
        return self.fc3(x)

def main():
    print("="*50)
    print("RL TRAINING - SHORT TEST (10 EPISODES)")
    print("="*50)
    print("\nThis will test the training loop")
    print("Make sure:")
    print("  1. Robot bringup is running on TurtleBot3")
    print("  2. Robot in clear space with obstacles")
    print("  3. You want to train for 10 episodes only")
    print("\nPress Ctrl+C to stop early\n")
    print("="*50)
    
    rclpy.init()
    env = TurtleBotEnv()
    
    print("\n⏳ Waiting for first scan...")
    while env.latest_scan is None:
        rclpy.spin_once(env)
    
    print("✓ Sensor data received!")
    
    # Setup
    state_size = len(env.latest_scan[::15])
    action_size = 3
    
    model = DQN(state_size, action_size)
    optimizer = optim.Adam(model.parameters(), lr=0.001)
    criterion = nn.MSELoss()
    
    epsilon = 1.0
    epsilon_decay = 0.95  # Faster decay for short test
    epsilon_min = 0.1
    
    episodes = 10  # SHORT TEST
    
    print(f"\n--- Starting Training: {episodes} Episodes ---\n")
    
    try:
        for e in range(episodes):
            state = env.reset()
            state = torch.FloatTensor(state)
            done = False
            total_reward = 0
            steps = 0
            
            while not done and steps < 100:  # Max 100 steps per episode
                rclpy.spin_once(env, timeout_sec=0.1)
                
                # Epsilon greedy
                if random.random() < epsilon:
                    action = random.randint(0, 2)
                else:
                    with torch.no_grad():
                        q_values = model(state)
                        action = torch.argmax(q_values).item()
                
                # Take step
                next_state_np, reward, done = env.step(action)
                next_state = torch.FloatTensor(next_state_np)
                total_reward += reward
                steps += 1
                
                # Simple Q-learning update
                target = reward
                if not done:
                    target = reward + 0.99 * torch.max(model(next_state)).item()
                
                prediction = model(state)
                target_vec = prediction.clone().detach()
                target_vec[action] = target
                
                loss = criterion(prediction, target_vec)
                optimizer.zero_grad()
                loss.backward()
                optimizer.step()
                
                state = next_state
            
            # Decay epsilon
            if epsilon > epsilon_min:
                epsilon *= epsilon_decay
            
            print(f"Episode {e+1}/{episodes}: Reward={total_reward:.1f}, Steps={steps}, Epsilon={epsilon:.2f}")
        
        print("\n✓ Training test complete!")
        print("\nTraining is working correctly if you saw:")
        print("  ✓ All episodes completed")
        print("  ✓ Rewards calculated each episode")
        print("  ✓ Epsilon decreased over time")
        print("  ✓ No crashes or errors")
        
        # Save test model
        torch.save(model.state_dict(), 'test_model.pth')
        print("\n✓ Test model saved as 'test_model.pth'")
        
    except KeyboardInterrupt:
        print(f"\n\n[TEST STOPPED BY USER at episode {e+1}]")
        
    finally:
        env.reset()
        rclpy.shutdown()
        print("\n✓ Test complete\n")

if __name__ == '__main__':
    main()
