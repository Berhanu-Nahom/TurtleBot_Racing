import rclpy
import torch
import torch.nn as nn
import numpy as np
import time
from turtlebot_racing.tb3_env import TurtleBotEnv

# Simple Neural Network (same as training)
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

def main(args=None):
    rclpy.init(args=args)
    env = TurtleBotEnv()
    
    # Wait for first scan
    print("Waiting for sensor data...")
    while env.latest_scan is None:
        rclpy.spin_once(env)
    
    print("Sensor data received!")
    
    # Setup
    state_size = len(env.latest_scan[::15])
    action_size = 3
    
    model = DQN(state_size, action_size)
    
    # Load trained model
    try:
        model.load_state_dict(torch.load('turtlebot_model.pth'))
        model.eval()
        print("Loaded trained model successfully!")
    except:
        print("Warning: Could not load trained model. Using random policy.")
    
    # Test run
    episodes = 5
    
    for e in range(episodes):
        state = env.reset()
        state = torch.FloatTensor(state)
        done = False
        total_reward = 0
        steps = 0
        
        print(f"\n=== Episode {e+1}/{episodes} ===")
        
        while not done and steps < 500:  # Max 500 steps per episode
            rclpy.spin_once(env, timeout_sec=0.1)
            
            # Select action (greedy - no exploration)
            with torch.no_grad():
                q_values = model(state)
                action = torch.argmax(q_values).item()
            
            # Take action
            next_state_np, reward, done = env.step(action)
            next_state = torch.FloatTensor(next_state_np)
            total_reward += reward
            steps += 1
            
            # Display action
            action_names = ["Forward", "Left", "Right"]
            print(f"Step {steps}: Action={action_names[action]}, Reward={reward:.2f}, Min Distance={min(env.latest_scan):.3f}m")
            
            state = next_state
            time.sleep(0.1)  # Small delay for visualization
            
        print(f"Episode {e+1} finished: Total Reward={total_reward:.2f}, Steps={steps}")
        
        # Pause between episodes
        if e < episodes - 1:
            print("Waiting 5 seconds before next episode...")
            time.sleep(5)
    
    print("\nTesting completed!")
    rclpy.shutdown()

if __name__ == '__main__':
    main()
