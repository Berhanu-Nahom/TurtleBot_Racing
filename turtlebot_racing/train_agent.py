import rclpy
import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
import random
import time
from turtlebot_racing.tb3_env import TurtleBotEnv

# Simple Neural Network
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
    while env.latest_scan is None:
        rclpy.spin_once(env)
    
    # Hyperparameters
    state_size = len(env.latest_scan[::15]) # Ensure this matches step() logic
    action_size = 3
    epsilon = 1.0
    epsilon_decay = 0.995
    epsilon_min = 0.05
    learning_rate = 0.001
    
    model = DQN(state_size, action_size)
    optimizer = optim.Adam(model.parameters(), lr=learning_rate)
    criterion = nn.MSELoss()
    
    episodes = 1000
    
    # Main Training Loop
    for e in range(episodes):
        state = env.reset()
        state = torch.FloatTensor(state)
        done = False
        total_reward = 0
        
        while not done:
            # Handle ROS callbacks
            rclpy.spin_once(env, timeout_sec=0.1)
            
            # Epsilon Greedy Action
            if random.random() < epsilon:
                action = random.randint(0, 2)
            else:
                with torch.no_grad():
                    q_values = model(state)
                    action = torch.argmax(q_values).item()
            
            # Take Step
            next_state_np, reward, done = env.step(action)
            next_state = torch.FloatTensor(next_state_np)
            total_reward += reward
            
            # --- Simple Q-Learning Update (Online) ---
            # Ideally, use Replay Buffer and Target Network for stability
            target = reward
            if not done:
                target = reward + 0.99 * torch.max(model(next_state)).item()
            
            current_q = model(state)[action]
            target_q = model(state).clone().detach() # Dummy copy
            target_q[action] = target # But actually we need loss against current_q
            
            # Calculate Loss
            # Re-run forward to get gradient graph
            prediction = model(state)
            target_vec = prediction.clone().detach()
            target_vec[action] = target
            
            loss = criterion(prediction, target_vec)
            
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
            
            state = next_state
            
        # End of Episode
        if epsilon > epsilon_min:
            epsilon *= epsilon_decay
            
        print(f"Episode: {e}, Reward: {total_reward}, Epsilon: {epsilon:.2f}")

        # Save model every 50 episodes
        if e % 50 == 0:
            torch.save(model.state_dict(), 'turtlebot_model.pth')
            
        # Simulation Reset Logic (Specific to Gazebo)
        # You would typically call /reset_simulation service here
        
    rclpy.shutdown()

if __name__ == '__main__':
    main()