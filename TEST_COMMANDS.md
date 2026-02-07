# Quick Test Commands - TurtleBot3 Racing

Copy-paste these commands to test each component separately.

---

## 🔧 Prerequisites (Run Once)

```bash
# On TurtleBot3 (in separate terminal, keep running)
ssh ubuntu@<your-turtlebot-ip>
ros2 launch turtlebot3_bringup robot.launch.py
```

```bash
# On Your PC (source workspace first)
cd ~/ros2_ws
source install/setup.bash
```

---

## ✅ Test 1: Check Connection

```bash
# List all topics
ros2 topic list

# Check LIDAR
ros2 topic echo /scan --once

# Check frequency
ros2 topic hz /scan
```

**Expected:** Should see `/scan`, `/cmd_vel` topics. LIDAR at 5-10 Hz.

---

## ✅ Test 2: Manual Control

```bash
ros2 run turtlebot3_teleop teleop_keyboard
```

Press `w` `a` `s` `d` `x` to control. **Press Ctrl+C to stop.**

---

## ✅ Test 3: Square Track (Alone)

### Setup Track First
- Place 4 boxes in square (~1m sides)
- Put robot inside

### Run Test
```bash
# Basic
ros2 run turtlebot_racing square_track

# OR with launch file
ros2 launch turtlebot_racing square_track.launch.py

# OR with Python test script
python3 test_square_only.py
```

### Adjust if Needed
```bash
# Hits walls
ros2 launch turtlebot_racing square_track.launch.py wall_distance:=0.4

# Too slow
ros2 launch turtlebot_racing square_track.launch.py forward_speed:=0.2
```

**Press Ctrl+C to stop.**

---

## ✅ Test 4: Circular Track (Alone)

### Setup Track First
- Arrange 8-12 boxes in circle (~0.5-1m radius)
- Put robot on track

### Run Test
```bash
# Basic
ros2 run turtlebot_racing circular_track

# OR with launch file
ros2 launch turtlebot_racing circular_track.launch.py

# OR with Python test script
python3 test_circular_only.py
```

### Adjust if Needed
```bash
# Drifts from wall
ros2 launch turtlebot_racing circular_track.launch.py turn_gain:=2.0

# Wobbles
ros2 launch turtlebot_racing circular_track.launch.py turn_gain:=1.0

# Wrong side
ros2 launch turtlebot_racing circular_track.launch.py follow_side:=left
```

**Press Ctrl+C to stop.**

---

## ✅ Test 5: Environment Only (No Training)

```bash
python3 test_environment_only.py
```

This tests the RL environment without training. Watch for:
- Actions executed
- Rewards calculated
- Collision detection

**Automatically stops after 15 steps.**

---

## ✅ Test 6: Short Training (10 Episodes)

```bash
python3 test_training_short.py
```

Quick test of training loop. Watch for:
- Episodes completing
- Rewards displayed
- Epsilon decreasing
- Model saved as `test_model.pth`

**Takes ~5-10 minutes. Press Ctrl+C to stop early.**

---

## ✅ Test 7: Full Training (1000 Episodes)

```bash
ros2 run turtlebot_racing train_agent

# OR with launch file
ros2 launch turtlebot_racing train.launch.py
```

Full training session. Watch for:
- Increasing rewards over time
- Decreasing epsilon
- Model saved every 50 episodes

**Takes several hours. Press Ctrl+C to stop anytime.**

---

## ✅ Test 8: Test Trained Model

```bash
# Make sure turtlebot_model.pth exists first
ls -la turtlebot_model.pth

# Then run
ros2 run turtlebot_racing test_agent

# OR with launch file
ros2 launch turtlebot_racing test.launch.py
```

Tests your trained model. Watch for:
- "Loaded trained model successfully!"
- Better performance than random
- Higher rewards

**Press Ctrl+C to stop.**

---

## 🔄 Typical Testing Session

```bash
# 1. Start robot (separate terminal, keep running)
ssh ubuntu@<turtlebot-ip>
ros2 launch turtlebot3_bringup robot.launch.py

# 2. On PC - Source workspace
cd ~/ros2_ws
source install/setup.bash

# 3. Quick connection check
ros2 topic list

# 4. Test square track
ros2 run turtlebot_racing square_track
# [Let it run 2-3 laps, then Ctrl+C]

# 5. Test circular track
ros2 run turtlebot_racing circular_track
# [Let it run 2-3 laps, then Ctrl+C]

# 6. Short training test
python3 test_training_short.py
# [Wait for 10 episodes to complete]

# 7. If all good, run full training
ros2 launch turtlebot_racing train.launch.py
# [Let it train 500+ episodes]

# 8. Test trained model
ros2 run turtlebot_racing test_agent
```

---

## 🛑 How to Stop Tests

**Any running test:**
- Press `Ctrl+C` in the terminal
- Robot will stop automatically

**If robot doesn't stop:**
```bash
# Emergency stop command
ros2 topic pub /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.0}, angular: {z: 0.0}}" --once
```

---

## 📊 Success Indicators

### Square Track Working ✓
- Robot moves forward
- Stops before walls (~0.3m)
- Turns 90 degrees
- Completes laps

### Circular Track Working ✓
- Smooth circular motion
- Maintains ~0.35m from wall
- No oscillation
- Completes laps

### Training Working ✓
- Episodes complete
- Rewards increase over time
- Epsilon decreases
- Model files saved

---

## 💾 Save Test Logs

```bash
# Save output to file
ros2 run turtlebot_racing square_track 2>&1 | tee square_test.log
ros2 run turtlebot_racing circular_track 2>&1 | tee circular_test.log
python3 test_training_short.py 2>&1 | tee training_test.log
```

Files saved in current directory.

---

## 🐛 Quick Fixes

**No topics visible:**
```bash
# Check ROS_DOMAIN_ID
echo $ROS_DOMAIN_ID
# Set if needed
export ROS_DOMAIN_ID=30
```

**Robot doesn't move:**
```bash
# Test with teleop first
ros2 run turtlebot3_teleop teleop_keyboard
```

**Import errors:**
```bash
# Re-source workspace
source ~/ros2_ws/install/setup.bash
```

**Can't find test scripts:**
```bash
# Navigate to package directory
cd ~/ros2_ws/src/Dec9
# Or wherever you put the package
```

---

## 📖 More Help

- **INDIVIDUAL_TESTS.md** - Detailed testing guide
- **TRACK_TESTING.md** - Track setup and tuning
- **TROUBLESHOOTING.md** - Common problems
- **QUICKSTART.md** - Quick reference

---

**Remember:** Test one thing at a time! If something doesn't work, fix it before moving on.
