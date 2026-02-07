# Testing Checklist for TurtleBot3 Racing

Use this checklist to systematically test your robot before and after training.

## ✅ Pre-Testing Setup

### Hardware
- [ ] TurtleBot3 battery fully charged (>11V)
- [ ] LIDAR sensor connected and spinning
- [ ] Wheels can rotate freely
- [ ] OpenCR board LED is on
- [ ] All cables properly connected
- [ ] Robot on flat, clear surface

### Network
- [ ] TurtleBot3 and PC on same network
- [ ] Can SSH into TurtleBot3: `ssh ubuntu@<ip>`
- [ ] ROS_DOMAIN_ID set on both (and matching)
- [ ] Low latency: `ping <turtlebot-ip>` (<10ms)

### Software
- [ ] ROS 2 sourced: `source /opt/ros/${ROS_DISTRO}/setup.bash`
- [ ] Workspace built: `colcon build --packages-select turtlebot_racing`
- [ ] Workspace sourced: `source ~/ros2_ws/install/setup.bash`
- [ ] Python dependencies installed: `pip3 install -r requirements.txt`

---

## ✅ Basic Functionality Tests

### 1. Robot Bringup
```bash
# On TurtleBot3
ros2 launch turtlebot3_bringup robot.launch.py
```
- [ ] No error messages
- [ ] LIDAR spinning
- [ ] Battery level displayed

### 2. Topic Verification
```bash
# On PC
ros2 topic list
```
- [ ] `/scan` topic exists
- [ ] `/cmd_vel` topic exists
- [ ] `/odom` topic exists (optional)

### 3. Sensor Data
```bash
ros2 topic echo /scan --once
```
- [ ] Scan data received
- [ ] Range values reasonable (0.12m to 3.5m)
- [ ] No all-zero or all-infinity values

### 4. Manual Control
```bash
ros2 run turtlebot3_teleop teleop_keyboard
```
- [ ] Robot moves forward (w key)
- [ ] Robot turns left (a key)
- [ ] Robot turns right (d key)
- [ ] Robot stops (s key)
- [ ] Movements are smooth

---

## ✅ Track Setup Tests

### Square Track
- [ ] 4 obstacles/boxes positioned
- [ ] Square shape with ~1.0-1.5m sides
- [ ] All obstacles at same height as LIDAR
- [ ] Clear path inside square
- [ ] Robot can fit with clearance

**Validate with LIDAR:**
```bash
ros2 topic echo /scan
```
- [ ] All 4 walls visible in scan data
- [ ] Wall distances correct (~1.0m or your setup)

### Circular Track
- [ ] 8-12 obstacles arranged in circle
- [ ] Radius: 0.5-1.0 meters
- [ ] Consistent spacing between obstacles
- [ ] All obstacles at LIDAR height
- [ ] Clear track for robot

**Validate with LIDAR:**
```bash
ros2 topic echo /scan
```
- [ ] Circular pattern visible in scan
- [ ] Inner and outer walls distinguishable

---

## ✅ Square Track Follower Test

### Launch
```bash
ros2 launch turtlebot_racing square_track.launch.py
```

### Observe
- [ ] "Waiting for LIDAR data..." message appears
- [ ] "Square Track Follower initialized!" message
- [ ] Robot starts moving forward
- [ ] Parameters displayed correctly

### Behavior
- [ ] Robot moves forward smoothly
- [ ] Stops before hitting wall (~0.3m away)
- [ ] Turns left approximately 90 degrees
- [ ] "Turn X/4" messages appear
- [ ] Completes all 4 turns
- [ ] "LAP 1 COMPLETED" message after 4 turns
- [ ] Can complete multiple laps

### Performance
- [ ] No collisions with walls
- [ ] Consistent turn angles
- [ ] Lap time: _____ seconds (record)
- [ ] Success rate: ___/5 laps

### Tuning (if needed)
```bash
# If overshooting corners
ros2 launch turtlebot_racing square_track.launch.py wall_distance:=0.25

# If too slow
ros2 launch turtlebot_racing square_track.launch.py forward_speed:=0.20
```

---

## ✅ Circular Track Follower Test

### Launch
```bash
ros2 launch turtlebot_racing circular_track.launch.py
```

### Observe
- [ ] "Waiting for LIDAR data..." message
- [ ] "Circular Track Follower initialized!" message
- [ ] "Following right wall at 0.35m" message
- [ ] Robot starts moving

### Behavior
- [ ] Robot follows wall smoothly
- [ ] Maintains ~0.35m distance from wall
- [ ] Continuous circular motion (no stopping)
- [ ] Status messages every 2 seconds
- [ ] "LAP X COMPLETED" messages appear
- [ ] Can complete multiple laps

### Performance
- [ ] No collisions with walls
- [ ] Smooth path (no oscillation)
- [ ] Consistent wall distance
- [ ] Lap time: _____ seconds (record)
- [ ] Success rate: ___/5 laps

### Tuning (if needed)
```bash
# If drifting from wall
ros2 launch turtlebot_racing circular_track.launch.py turn_gain:=2.0

# If oscillating
ros2 launch turtlebot_racing circular_track.launch.py turn_gain:=1.0

# If hitting walls
ros2 launch turtlebot_racing circular_track.launch.py target_distance:=0.40
```

---

## ✅ RL Training Test

### Launch Training
```bash
ros2 launch turtlebot_racing train.launch.py
```

### Initial Observations
- [ ] "Waiting for first scan" message
- [ ] Training starts when sensor data received
- [ ] Episode 0 begins
- [ ] Reward values displayed

### During Training (First 10 Episodes)
- [ ] Robot takes actions (forward/left/right)
- [ ] Commands published to `/cmd_vel`
- [ ] Collisions detected and penalized
- [ ] Episode ends on collision
- [ ] Reset between episodes
- [ ] Epsilon value displayed and decreasing

**Episode Log Example:**
```
Episode: 0, Reward: -100, Epsilon: 1.00
Episode: 1, Reward: 25.5, Epsilon: 0.99
Episode: 2, Reward: -85.0, Epsilon: 0.99
```

- [ ] Reward values changing
- [ ] Epsilon decreasing over time
- [ ] Some episodes have positive rewards

### Model Saving
- [ ] Model saved at episode 50
- [ ] File `turtlebot_model.pth` created
- [ ] No permission errors

### Long-term Training (Check periodically)
- [ ] Rewards generally increasing
- [ ] Fewer collisions in later episodes
- [ ] Epsilon reaches minimum (0.05)
- [ ] Robot behavior improving

**Expected Progress:**
- Episodes 0-50: Random, many collisions
- Episodes 50-200: Learning basics, some success
- Episodes 200-500: Good obstacle avoidance
- Episodes 500+: Expert behavior

---

## ✅ Trained Agent Test

### Launch Testing
```bash
ros2 launch turtlebot_racing test.launch.py
```

### Observations
- [ ] "Loaded trained model successfully!" message
- [ ] Or "Warning: Could not load..." if no model
- [ ] Test episodes begin

### Performance
- [ ] Robot moves confidently
- [ ] Avoids obstacles
- [ ] Better than random behavior
- [ ] Completes episodes without collision
- [ ] Higher total rewards than early training

**Compare to Baseline:**
| Metric | Square Follower | Circular Follower | RL Agent |
|--------|----------------|-------------------|----------|
| Lap completion | ✓ | ✓ | ? |
| Avg lap time | __s | __s | __s |
| Smoothness | ✓ | ✓✓ | ? |
| Adaptability | ✗ | ✗ | ✓ |

---

## ✅ Safety Checks

### Emergency Stop
- [ ] Ctrl+C stops the program immediately
- [ ] Robot stops moving
- [ ] No runaway behavior

### Collision Handling
- [ ] Robot detects obstacles <0.15m
- [ ] Emergency stop activated
- [ ] "EMERGENCY STOP" message displayed
- [ ] Robot can recover after backing up

### Battery
- [ ] Monitor battery during tests
- [ ] Replace/recharge if <11V
- [ ] Note any performance degradation

---

## ✅ Data Collection

### Record Baseline Performance
```bash
# Square track
ros2 bag record -o square_baseline /scan /cmd_vel
# Run square follower for 3 laps

# Circular track
ros2 bag record -o circular_baseline /scan /cmd_vel
# Run circular follower for 5 laps
```

### Record Training Progress
```bash
ros2 bag record -o training_session /scan /cmd_vel
# Run training for 100 episodes
```

### Record Trained Performance
```bash
ros2 bag record -o trained_agent /scan /cmd_vel
# Run test agent for 5 episodes
```

---

## ✅ Troubleshooting Verification

If any test fails, refer to **TROUBLESHOOTING.md**

Common issues checklist:
- [ ] Check ROS_DOMAIN_ID matches
- [ ] Verify network connectivity
- [ ] Ensure LIDAR is working
- [ ] Check battery level
- [ ] Verify all topics are publishing
- [ ] Try manual teleop control
- [ ] Restart robot and try again

---

## 📊 Performance Summary

Fill this out after completing all tests:

**Hardware Status:** ⬜ Pass ⬜ Fail  
**Network Setup:** ⬜ Pass ⬜ Fail  
**Manual Control:** ⬜ Pass ⬜ Fail  
**Square Follower:** ⬜ Pass ⬜ Fail  
**Circular Follower:** ⬜ Pass ⬜ Fail  
**RL Training:** ⬜ Pass ⬜ Fail  
**Trained Agent:** ⬜ Pass ⬜ Fail  

**Overall Status:** ⬜ Ready for experiments ⬜ Needs fixes

**Notes:**
```
(Add any observations, issues, or improvements here)




```

---

## 🎯 Ready for Research!

Once all tests pass:
1. ✅ Hardware verified working
2. ✅ Track followers provide baseline
3. ✅ RL training runs successfully
4. ✅ Trained agent shows improvement
5. ➡️ **Begin systematic experiments**
6. ➡️ **Collect data for your project**
7. ➡️ **Compare RL vs rule-based approaches**

**Good luck with your TurtleBot3 Racing project! 🏁🤖**
