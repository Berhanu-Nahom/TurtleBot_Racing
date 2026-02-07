# Individual Component Testing Guide

Quick guide for testing each component of your TurtleBot3 Racing package separately.

---

## 🧪 Test 1: Basic Robot Connection

**Purpose:** Verify robot is connected and sensors working

```bash
# On TurtleBot3
ssh ubuntu@<turtlebot-ip>
ros2 launch turtlebot3_bringup robot.launch.py
```

**On your PC, check topics:**
```bash
# List all topics
ros2 topic list

# Check LIDAR data
ros2 topic echo /scan --once

# Check LIDAR frequency
ros2 topic hz /scan
```

**Expected:** Should see `/scan`, `/cmd_vel`, `/odom` topics. LIDAR at ~5-10 Hz.

---

## 🧪 Test 2: Manual Control Only

**Purpose:** Verify you can control the robot manually

```bash
# On PC
ros2 run turtlebot3_teleop teleop_keyboard
```

**Test:**
- Press `w` - robot moves forward
- Press `a` - robot turns left  
- Press `d` - robot turns right
- Press `s` - robot stops

**Expected:** Smooth, responsive movement in all directions.

---

## 🧪 Test 3: Square Track Follower ONLY

**Purpose:** Test square/rectangle track navigation

### Setup
- Place 4 boxes in square formation (~1m sides)
- Position robot inside facing a wall
- Ensure clear path

### Run
```bash
# Basic test
ros2 run turtlebot_racing square_track

# OR with custom parameters
ros2 launch turtlebot_racing square_track.launch.py wall_distance:=0.35
```

### Watch For
- ✅ "Square Track Follower initialized!" message
- ✅ Robot moves forward
- ✅ Stops before wall (~0.3m)
- ✅ Turns left 90 degrees
- ✅ "Turn X/4" messages
- ✅ "LAP X COMPLETED" after 4 turns

### Stop
Press `Ctrl+C`

### Adjust if Needed
```bash
# Robot hits walls - increase stopping distance
ros2 launch turtlebot_racing square_track.launch.py wall_distance:=0.4

# Robot too slow
ros2 launch turtlebot_racing square_track.launch.py forward_speed:=0.2

# Turns not 90 degrees - adjust turn speed
ros2 launch turtlebot_racing square_track.launch.py turn_speed:=0.6
```

---

## 🧪 Test 4: Circular Track Follower ONLY

**Purpose:** Test circular track navigation

### Setup
- Arrange 8-12 boxes in circle (~0.5-1m radius)
- Position robot on track facing tangent direction
- Ensure clear track

### Run
```bash
# Basic test (follows right wall)
ros2 run turtlebot_racing circular_track

# OR with launch file
ros2 launch turtlebot_racing circular_track.launch.py

# Follow left wall instead
ros2 launch turtlebot_racing circular_track.launch.py follow_side:=left
```

### Watch For
- ✅ "Circular Track Follower initialized!" message
- ✅ "Following right wall at 0.35m" message
- ✅ Robot starts moving
- ✅ Maintains ~0.35m from wall
- ✅ Smooth circular motion
- ✅ "LAP X COMPLETED" messages
- ✅ Status updates every 2 seconds

### Stop
Press `Ctrl+C`

### Adjust if Needed
```bash
# Robot drifts away from wall
ros2 launch turtlebot_racing circular_track.launch.py turn_gain:=2.0

# Robot wobbles/oscillates
ros2 launch turtlebot_racing circular_track.launch.py turn_gain:=1.0

# Robot too far from wall
ros2 launch turtlebot_racing circular_track.launch.py target_distance:=0.30

# Robot too close to wall
ros2 launch turtlebot_racing circular_track.launch.py target_distance:=0.40
```

---

## 🧪 Test 5: RL Environment ONLY (No Training)

**Purpose:** Test environment can step through actions

### Create Test Script
```bash
cd ~/ros2_ws/src/Dec9/turtlebot_racing
nano test_env_only.py
```

**Paste this:**
```python
#!/usr/bin/env python3
import rclpy
from turtlebot_racing.tb3_env import TurtleBotEnv
import time

rclpy.init()
env = TurtleBotEnv()

print("Waiting for sensor data...")
while env.latest_scan is None:
    rclpy.spin_once(env)
    time.sleep(0.1)

print("Testing environment...")
for i in range(10):
    action = i % 3  # Cycle through actions
    state, reward, done = env.step(action)
    print(f"Step {i}: Action={action}, Reward={reward:.1f}, Done={done}, MinDist={min(state):.2f}m")
    rclpy.spin_once(env)
    time.sleep(0.5)
    if done:
        print("Episode ended (collision)")
        env.reset()

print("Environment test complete!")
rclpy.shutdown()
```

### Run
```bash
chmod +x test_env_only.py
python3 test_env_only.py
```

**Expected:** Should see action-reward pairs, no crashes.

---

## 🧪 Test 6: RL Training ONLY (Short Test)

**Purpose:** Verify training loop works

### Modify Training for Quick Test
```bash
# Run just 5 episodes for testing
ros2 run turtlebot_racing train_agent
```

**Watch for first 5 episodes:**
- ✅ Episode 0 starts
- ✅ Actions published to `/cmd_vel`
- ✅ Rewards calculated
- ✅ Episode ends on collision or timeout
- ✅ Episode 1 starts automatically
- ✅ Epsilon decreases

**Stop after 5 episodes:** `Ctrl+C`

---

## 🧪 Test 7: Trained Model Testing ONLY

**Purpose:** Test model loading and inference

### Prerequisites
- Must have `turtlebot_model.pth` file from training
- Or it will use random actions

### Run
```bash
ros2 run turtlebot_racing test_agent
```

**Watch For:**
- ✅ "Loaded trained model successfully!" OR
- ⚠️ "Warning: Could not load..." (uses random)
- ✅ 5 test episodes run
- ✅ Actions displayed
- ✅ Rewards calculated
- ✅ Performance metrics

**Stop anytime:** `Ctrl+C`

---

## 📊 Test Results Template

Fill this out as you test:

**Date:** ___________

### Test 1: Robot Connection
- Status: ⬜ Pass ⬜ Fail
- Notes: ___________

### Test 2: Manual Control
- Status: ⬜ Pass ⬜ Fail
- Notes: ___________

### Test 3: Square Track Follower
- Status: ⬜ Pass ⬜ Fail
- Laps completed: ___/3
- Issues: ___________

### Test 4: Circular Track Follower
- Status: ⬜ Pass ⬜ Fail
- Laps completed: ___/3
- Issues: ___________

### Test 5: RL Environment
- Status: ⬜ Pass ⬜ Fail
- Notes: ___________

### Test 6: RL Training (5 episodes)
- Status: ⬜ Pass ⬜ Fail
- Episodes completed: ___/5
- Notes: ___________

### Test 7: Model Testing
- Status: ⬜ Pass ⬜ Fail
- Model loaded: ⬜ Yes ⬜ No
- Notes: ___________

---

## 🔧 Quick Troubleshooting

### Test Failed: Robot Connection
- Check network: `ping <turtlebot-ip>`
- Check ROS_DOMAIN_ID matches
- Restart robot bringup

### Test Failed: Manual Control
- Check battery level (>11V)
- Check wheels can rotate
- Try slower speeds

### Test Failed: Square/Circular Follower
- Check LIDAR spinning
- Check track setup (see TRACK_TESTING.md)
- Adjust parameters (see commands above)

### Test Failed: RL Environment
- Check imports: `python3 -c "import torch; import numpy"`
- Check ROS topics: `ros2 topic list`
- Source workspace again

### Test Failed: Training/Testing
- Check disk space (for model saving)
- Check all previous tests pass
- Review error messages

---

## ✅ Success Criteria

**Minimum to proceed:**
- ✅ Tests 1-2 must pass (basic functionality)
- ✅ At least one of Test 3 or 4 passes (track follower works)

**Ready for full training:**
- ✅ All tests 1-5 pass
- ✅ Test 6 completes at least 5 episodes

**Ready for research:**
- ✅ All 7 tests pass
- ✅ Consistent, repeatable results

---

## 🎯 Testing Order

**First time setup:**
1. Test 1 (Connection)
2. Test 2 (Manual)
3. Test 3 (Square) OR Test 4 (Circular)
4. Test 5 (Environment)
5. Test 6 (Short training)
6. Full training (100+ episodes)
7. Test 7 (Model testing)

**Daily testing:**
1. Test 1 (quick connection check)
2. Test 2 (quick manual check)
3. Your actual experiment

---

## 📝 Test Logs

Save terminal output for debugging:

```bash
# Square track test
ros2 run turtlebot_racing square_track 2>&1 | tee square_test.log

# Circular track test
ros2 run turtlebot_racing circular_track 2>&1 | tee circular_test.log

# Training test
ros2 run turtlebot_racing train_agent 2>&1 | tee training_test.log
```

Files saved in current directory for later review.

---

**Remember:** Test one component at a time. If something fails, fix it before moving to the next test!
