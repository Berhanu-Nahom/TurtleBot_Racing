# TurtleBot3 Racing - Troubleshooting Guide

## Common Issues and Solutions

### 1. Package Build Errors

#### Error: "Package 'turtlebot_racing' not found"
```bash
# Solution: Build the package
cd ~/ros2_ws
colcon build --packages-select turtlebot_racing
source install/setup.bash
```

#### Error: "No module named 'turtlebot_racing'"
```bash
# Solution: Source the workspace
source ~/ros2_ws/install/setup.bash

# Add to ~/.bashrc for permanent fix:
echo "source ~/ros2_ws/install/setup.bash" >> ~/.bashrc
```

### 2. ROS 2 Connection Issues

#### Robot not detected / No topics visible
```bash
# Check ROS_DOMAIN_ID matches between PC and robot
# On both PC and TurtleBot3:
echo $ROS_DOMAIN_ID

# Set same domain (0-101):
export ROS_DOMAIN_ID=30

# Add to ~/.bashrc on both machines
echo "export ROS_DOMAIN_ID=30" >> ~/.bashrc
```

#### Cannot SSH into TurtleBot3
```bash
# Find TurtleBot3 IP:
# Look at TurtleBot's screen or use:
nmap -sP 192.168.1.0/24  # Adjust to your network

# SSH (default password: turtlebot):
ssh ubuntu@<turtlebot-ip>
```

### 3. Sensor Issues

#### No laser scan data (`/scan` topic empty)
```bash
# Check if topic exists:
ros2 topic list | grep scan

# Check if LIDAR is spinning on robot
# Check bringup is running on TurtleBot3:
ros2 launch turtlebot3_bringup robot.launch.py

# Test topic directly:
ros2 topic echo /scan --once
```

#### Error: "latest_scan is None"
- Training script waits for first scan
- Ensure TurtleBot3 bringup is running
- Check LIDAR sensor is connected and spinning
- Verify network connection between PC and robot

### 4. Training Issues

#### Training starts but robot doesn't move
```bash
# Check cmd_vel is publishing:
ros2 topic echo /cmd_vel

# Check velocities in tb3_env.py are reasonable
# Default: linear=0.15, angular=0.5

# Test manual control:
ros2 run turtlebot3_teleop teleop_keyboard
```

#### Robot immediately collides every episode
```bash
# Adjust collision threshold in config/training_params.yaml:
collision_threshold: 0.20  # Increase from 0.15

# Or in tb3_env.py line 31:
if min(self.latest_scan) < 0.20:  # Changed from 0.15
```

#### Rewards not improving
- **Train longer:** Need 500+ episodes
- **Adjust rewards:** Edit `config/training_params.yaml`
- **Check environment:** Ensure obstacles are visible to LIDAR
- **Reduce difficulty:** Start with fewer obstacles
- **Learning rate:** Try 0.0001 or 0.01 instead of 0.001

#### Model not saving
```bash
# Check current directory permissions:
ls -la turtlebot_model.pth

# Run from directory where you have write permissions
cd ~/ros2_ws
ros2 launch turtlebot_racing train.launch.py
```

### 5. Python/Torch Issues

#### ImportError: No module named 'torch'
```bash
# Install PyTorch:
pip3 install torch

# Or use conda:
conda install pytorch -c pytorch
```

#### ImportError: No module named 'rclpy'
```bash
# Source ROS 2:
source /opt/ros/${ROS_DISTRO}/setup.bash

# Verify ROS_DISTRO is set:
echo $ROS_DISTRO
```

### 6. Runtime Errors

#### "CUDA out of memory" (if using GPU)
```python
# In train_agent.py, force CPU usage:
device = torch.device('cpu')
model = DQN(state_size, action_size).to(device)
```

#### Robot movements are jerky/unstable
```python
# In tb3_env.py, reduce velocities:
# Action 0 (Forward):
twist.linear.x = 0.10  # Reduced from 0.15

# Action 1 & 2 (Turns):
twist.linear.x = 0.03  # Reduced from 0.05
twist.angular.z = 0.3  # Reduced from 0.5
```

#### Episode ends too quickly
```python
# In train_agent.py, increase max steps:
while not done and steps < 1000:  # Increased from 500
```

### 7. Network/Communication Issues

#### High latency between PC and robot
```bash
# Test latency:
ping <turtlebot-ip>

# Should be <10ms on same network
# If high latency, check:
# - Both on same WiFi network
# - No firewall blocking ROS 2 ports
# - ROS_DOMAIN_ID matches
```

#### DDS communication errors
```bash
# Try Cyclone DDS (more reliable):
sudo apt install ros-${ROS_DISTRO}-rmw-cyclonedds-cpp

# Add to ~/.bashrc:
echo "export RMW_IMPLEMENTATION=rmw_cyclonedds_cpp" >> ~/.bashrc
source ~/.bashrc
```

### 8. Testing Issues

#### Test agent not loading model
```bash
# Ensure model file exists:
ls -la turtlebot_model.pth

# Check file path in test_agent.py
# Model should be in same directory as execution
```

#### Test agent uses random actions
- Model file not found (trains from scratch)
- Model architecture mismatch
- Check console for "Could not load trained model" warning

### 9. Environment Setup Issues

#### TURTLEBOT3_MODEL not set
```bash
# Set the model:
export TURTLEBOT3_MODEL=burger

# Make permanent:
echo "export TURTLEBOT3_MODEL=burger" >> ~/.bashrc
source ~/.bashrc
```

#### Wrong ROS 2 version
```bash
# Check your ROS 2 version:
printenv | grep ROS_DISTRO

# This package works with ROS 2 Foxy, Galactic, Humble
```

### 10. Real Robot Specific Issues

#### Battery low warning
- TurtleBot3 needs >11V battery voltage
- Charge or replace battery
- Low battery causes unpredictable behavior

#### Wheels not moving but commands sent
- Check OpenCR board LED on robot
- May need to reboot TurtleBot3
- Check motor connections

#### LIDAR not spinning
- Check 12V power connection to LIDAR
- Check LIDAR USB connection
- May need to reboot robot

## Debugging Commands

### Check all active nodes
```bash
ros2 node list
```

### Check node info
```bash
ros2 node info /turtlebot_env
```

### Monitor topic bandwidth
```bash
ros2 topic bw /scan
ros2 topic bw /cmd_vel
```

### Check topic type
```bash
ros2 topic info /scan
ros2 topic info /cmd_vel
```

### Record data for debugging
```bash
ros2 bag record /scan /cmd_vel
```

### Play back recorded data
```bash
ros2 bag play <bagfile>
```

## Performance Optimization

### Speed up training
1. Reduce max_steps_per_episode to 200-300
2. Use fewer scan points (downsample more)
3. Simplify reward function
4. Use smaller network (32 neurons instead of 64)

### Improve learning stability
1. Add replay buffer (requires code modification)
2. Use target network (requires code modification)
3. Decrease learning rate to 0.0001
4. Increase epsilon_decay to 0.999 (slower exploration)

### Better collision avoidance
1. Increase collision penalty to -200
2. Add "near collision" penalty for objects <0.3m
3. Reward maintaining safe distance

## Getting More Help

1. **Check logs:**
   ```bash
   ros2 run turtlebot_racing train_agent 2>&1 | tee training.log
   ```

2. **Enable debug output:**
   Add to your Python code:
   ```python
   self.get_logger().set_level(rclpy.logging.LoggingSeverity.DEBUG)
   ```

3. **Visualize in RViz:**
   ```bash
   ros2 launch turtlebot3_bringup rviz2.launch.py
   ```

4. **Check ROS 2 documentation:**
   - https://docs.ros.org/
   - https://emanual.robotis.com/docs/en/platform/turtlebot3/

5. **TurtleBot3 e-Manual:**
   - https://emanual.robotis.com/docs/en/platform/turtlebot3/overview/

## Still Having Issues?

Create an issue with:
- Error messages (full traceback)
- Your ROS 2 version: `echo $ROS_DISTRO`
- Python version: `python3 --version`
- PyTorch version: `python3 -c "import torch; print(torch.__version__)"`
- Steps to reproduce the problem

---
**Tip:** When in doubt, restart everything:
1. Stop all ROS nodes (Ctrl+C)
2. Reboot TurtleBot3
3. Re-source workspace
4. Start fresh
