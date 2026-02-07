# TurtleBot3 Racing - Quick Start Guide

## 🚀 Quick Setup (First Time)

### 1. Run Setup Script
```bash
cd ~/ros2_ws/src/Dec9  # or your package location
./setup.sh
```

### 2. Source Workspace
```bash
source ~/ros2_ws/install/setup.bash
```

## 🤖 Running on Real Robot

### Terminal 1: On TurtleBot3 (SSH)
```bash
ssh ubuntu@<turtlebot-ip>
ros2 launch turtlebot3_bringup robot.launch.py
```

### Terminal 2: On Your PC - Track Testing (First!)
```bash
source ~/ros2_ws/install/setup.bash
# Test square track
ros2 launch turtlebot_racing square_track.launch.py
# OR test circular track
ros2 launch turtlebot_racing circular_track.launch.py
```

### Terminal 3: On Your PC - Training (After testing tracks)
```bash
source ~/ros2_ws/install/setup.bash
ros2 launch turtlebot_racing train.launch.py
```

### Terminal 4: On Your PC - Testing (after training)
```bash
source ~/ros2_ws/install/setup.bash
ros2 launch turtlebot_racing test.launch.py
```

## 📊 Monitoring

### Check sensor data
```bash
ros2 topic echo /scan
ros2 topic hz /scan
```

### Check robot movement
```bash
ros2 topic echo /cmd_vel
```

### List all topics
```bash
ros2 topic list
```

## 🎮 Manual Control (Testing)

```bash
ros2 run turtlebot3_teleop teleop_keyboard
```

## 🛠️ Common Commands

### Rebuild package after changes
```bash
cd ~/ros2_ws
colcon build --packages-select turtlebot_racing --symlink-install
source install/setup.bash
```

### Run without launch file
```bash
# Track Testing
ros2 run turtlebot_racing square_track
ros2 run turtlebot_racing circular_track

# Training
ros2 run turtlebot_racing train_agent

# Testing
ros2 run turtlebot_racing test_agent
```

### Stop robot immediately
Press `Ctrl+C` in the terminal running the agent, or:
```bash
ros2 topic pub /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.0}, angular: {z: 0.0}}" --once
```

## 🏁 Track Setup Tips

### Square Track
```
    BOX
     |
BOX--+--BOX
     |
    BOX
```
- 4 boxes in square formation
- ~1.0m between boxes
- Robot starts inside or outside

### Circular Track
```
   BOX BOX
 BOX     BOX
BOX   R   BOX
 BOX     BOX
   BOX BOX
```
- 8-12 boxes in circle
- 0.5-1.0m radius
- Robot starts on track

## 🐛 Quick Fixes

### Robot not responding
1. Check TurtleBot3 bringup is running: `ros2 topic list`
2. Should see `/scan` and `/cmd_vel` topics
3. Test with teleop: `ros2 run turtlebot3_teleop teleop_keyboard`

### Training not starting
1. Wait for sensor data (script will show "Waiting...")
2. Check `/scan` topic: `ros2 topic hz /scan`
3. Ensure robot's LIDAR is spinning

### Model not saving
1. Check write permissions in current directory
2. Model saves as `turtlebot_model.pth` in working directory
3. Training saves every 50 episodes

## 📈 Expected Training Progress

```
Episode: 0, Reward: -100, Epsilon: 1.00   <- Random, likely collision
Episode: 10, Reward: 25, Epsilon: 0.90    <- Learning basics
Episode: 50, Reward: 150, Epsilon: 0.60   <- Avoiding obstacles
Episode: 200, Reward: 400, Epsilon: 0.25  <- Good navigation
Episode: 500+, Reward: 1000+, Epsilon: 0.05 <- Expert behavior
```

## 🎯 Training Tips

1. **Start with obstacles far apart** - easier to learn
2. **Gradually increase difficulty** - add more boxes
3. **Train for 500+ episodes** - need time to learn
4. **Save checkpoints** - automatically saved every 50 episodes
5. **Monitor rewards** - should increase over time
6. **Test periodically** - run test_agent to see progress

## 📁 Important Files

- `turtlebot_model.pth` - Saved trained model
- `config/training_params.yaml` - Adjust hyperparameters
- `turtlebot_racing/tb3_env.py` - Environment logic
- `turtlebot_racing/train_agent.py` - Training algorithm

## 🔄 Workflow

1. **Setup track** with boxes (square or circular)
2. **Start robot** bringup on TurtleBot3
3. **Test track followers** - validate setup works (see TRACK_TESTING.md)
   - `ros2 launch turtlebot_racing square_track.launch.py`
   - `ros2 launch turtlebot_racing circular_track.launch.py`
4. **Start training** on PC - teach robot with RL
5. **Monitor progress** - rewards should increase
6. **Test model** - see learned behavior vs rule-based
7. **Iterate** - adjust params, retrain

## 💡 Parameter Tuning

Edit `config/training_params.yaml`:

- **Collision too sensitive?** Increase `collision_threshold`
- **Robot too slow?** Increase velocities in `actions`
- **Training too short?** Increase `episodes`
- **Not exploring enough?** Decrease `epsilon_decay`
- **Not learning?** Adjust `learning_rate` or `rewards`

## 📞 Need Help?

1. Check README.md for detailed documentation
2. Verify all prerequisites are installed
3. Test robot manually with teleop first
4. Check ROS 2 topics are publishing correctly

---
**Remember:** Always ensure clear space around the robot during training!
