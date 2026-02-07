# TurtleBot3 Racing - Reinforcement Learning Package

A ROS 2 package for training TurtleBot3 Burger to perform racing tasks (square and circular motion) using Deep Q-Learning (DQN) with collision avoidance.

## 📋 Project Overview

This package implements reinforcement learning to train a TurtleBot3 robot to:
- Navigate in square patterns
- Navigate in circular patterns  
- Avoid collisions with obstacles
- Learn optimal racing behavior through rewards and penalties

## 🛠️ Prerequisites

### Hardware
- TurtleBot3 Burger robot
- Remote PC with ROS 2 installed
- Proper network connection between PC and TurtleBot3

### Software
- **ROS 2** (Humble/Foxy recommended)
- **Python 3.8+**
- **PyTorch** (for deep learning)
- **NumPy**
- **TurtleBot3 packages**

## 📦 Installation

### 1. Install TurtleBot3 Packages

```bash
sudo apt update
sudo apt install ros-${ROS_DISTRO}-turtlebot3*
```

### 2. Install Python Dependencies

```bash
pip3 install torch numpy
```

### 3. Clone and Build This Package

```bash
# Navigate to your ROS 2 workspace
cd ~/ros2_ws/src

# Copy or clone this package
# (Your package is already in the workspace)

# Build the package
cd ~/ros2_ws
colcon build --packages-select turtlebot_racing

# Source the workspace
source install/setup.bash
```

### 4. Configure TurtleBot3 Model

```bash
echo "export TURTLEBOT3_MODEL=burger" >> ~/.bashrc
source ~/.bashrc
```

## 🚀 Usage

### Setup Your Robot

1. **On TurtleBot3 (SSH into robot):**
```bash
ros2 launch turtlebot3_bringup robot.launch.py
```

2. **On Remote PC (open new terminal):**
```bash
# Verify laser scan data
ros2 topic echo /scan

# Verify you can control robot
ros2 topic pub /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.1}, angular: {z: 0.0}}"
```

### Training the Agent

**Option 1: Using launch file**
```bash
cd ~/ros2_ws
source install/setup.bash
ros2 launch turtlebot_racing train.launch.py
```

**Option 2: Direct execution**
```bash
ros2 run turtlebot_racing train_agent
```

The training will:
- Run for 1000 episodes by default
- Save model checkpoints every 50 episodes to `turtlebot_model.pth`
- Display episode rewards and epsilon values
- Use epsilon-greedy exploration

### Testing Track Followers (Before RL Training)

**Square Track Follower:**
```bash
ros2 launch turtlebot_racing square_track.launch.py
```

**Circular Track Follower:**
```bash
ros2 launch turtlebot_racing circular_track.launch.py
```

See **TRACK_TESTING.md** for detailed setup and usage instructions.

### Testing the Trained Agent

**Option 1: Using launch file**
```bash
ros2 launch turtlebot_racing test.launch.py
```

**Option 2: Direct execution**
```bash
ros2 run turtlebot_racing test_agent
```

The testing will:
- Load the trained model from `turtlebot_model.pth`
- Run 5 test episodes
- Display real-time actions and rewards
- Show collision avoidance behavior

## 📁 Package Structure

```
turtlebot_racing/
├── config/
│   └── training_params.yaml      # Training hyperparameters
├── launch/
│   ├── train.launch.py           # Launch file for training
│   └── test.launch.py            # Launch file for testing
├── resource/
│   └── turtlebot_racing          # Package marker
├── turtlebot_racing/
│   ├── __init__.py
│   ├── tb3_env.py                    # Environment (gym-like interface)
│   ├── train_agent.py                # Training script with DQN
│   ├── test_agent.py                 # Testing/evaluation script
│   ├── square_track_follower.py      # Rule-based square track navigation
│   └── circular_track_follower.py    # Wall-following circular navigation
├── package.xml                    # ROS 2 package manifest
├── setup.py                       # Python package setup
└── README.md                      # This file
```

## 🤖 How It Works

### Environment (`tb3_env.py`)
- Subscribes to `/scan` topic for laser sensor data
- Publishes velocity commands to `/cmd_vel`
- Provides gym-like interface with `step()` and `reset()` methods
- Simplifies 360-degree laser scan to 24 sectors
- Detects collisions when obstacles are closer than 0.15m

### Actions
- **Action 0:** Forward (linear: 0.15 m/s)
- **Action 1:** Left turn (linear: 0.05 m/s, angular: 0.5 rad/s)
- **Action 2:** Right turn (linear: 0.05 m/s, angular: -0.5 rad/s)

### Rewards
- **Collision:** -100 (episode ends)
- **Moving forward:** +5
- **Turning:** +0.1

### Neural Network
- **Input:** 24 laser scan sectors
- **Hidden layers:** 2 layers with 64 neurons each, ReLU activation
- **Output:** Q-values for 3 actions
- **Optimizer:** Adam with learning rate 0.001

### Training Algorithm
- Deep Q-Network (DQN) with online learning
- Epsilon-greedy exploration (ε starts at 1.0, decays to 0.05)
- Discount factor γ = 0.99

## 🎯 Setting Up Racing Tracks

### Square Track
1. Place 4 boxes/obstacles in a square formation
2. Leave ~1.0m spacing between obstacles
3. Position robot inside or outside the square
4. The robot should learn to follow the square perimeter

### Circular Track  
1. Arrange boxes/obstacles in a circle
2. Use radius of ~0.5m to 1.0m
3. Position robot on the track
4. The robot should learn circular motion

## 📊 Monitoring Training

Watch the training progress:
```bash
# Terminal output shows:
Episode: 0, Reward: -85.0, Epsilon: 1.00
Episode: 1, Reward: 45.5, Epsilon: 0.99
Episode: 2, Reward: 120.3, Epsilon: 0.99
...
```

Good training indicators:
- Rewards increasing over time
- Fewer collisions in later episodes
- Epsilon decreasing (less random exploration)

## 🔧 Customization

### Modify Training Parameters

Edit `config/training_params.yaml` to adjust:
- Number of episodes
- Learning rate
- Epsilon decay rate
- Reward values
- Collision threshold
- Action velocities

### Modify Code

**To change actions:**
Edit the `step()` method in `tb3_env.py`

**To change reward structure:**
Modify reward calculation in `step()` method

**To change network architecture:**
Edit the `DQN` class in `train_agent.py`

## 🐛 Troubleshooting

### No laser scan data
```bash
# Check if /scan topic is publishing
ros2 topic hz /scan

# Check TurtleBot3 bringup is running on robot
```

### Robot doesn't move
```bash
# Verify cmd_vel topic
ros2 topic echo /cmd_vel

# Test manual control
ros2 run turtlebot3_teleop teleop_keyboard
```

### Import errors
```bash
# Rebuild and source workspace
cd ~/ros2_ws
colcon build --packages-select turtlebot_racing --symlink-install
source install/setup.bash
```

### Training crashes or poor performance
- Reduce linear/angular velocities in `tb3_env.py`
- Increase collision threshold if too sensitive
- Adjust reward values for your environment
- Ensure good lighting and clear obstacles for LIDAR

## 📚 Future Improvements

- [ ] Add replay buffer for more stable learning
- [ ] Implement target network for DQN
- [ ] Add goal-based navigation (reach target positions)
- [ ] Support for different track shapes
- [ ] Visualization of Q-values and policy
- [ ] Integration with RViz for visualization
- [ ] Add IMU data for better orientation tracking
- [ ] Multi-agent racing scenarios

## 📝 License

Apache 2.0

## 👤 Author

Your Name - your_email@example.com

## 🙏 Acknowledgments

- TurtleBot3 documentation
- ROS 2 community
- PyTorch tutorials
- Deep Q-Learning papers

---

**Note:** This is a basic implementation for educational purposes. For production use, consider implementing:
- Experience replay buffer
- Target network
- Double DQN
- Prioritized experience replay
- More sophisticated reward shaping
