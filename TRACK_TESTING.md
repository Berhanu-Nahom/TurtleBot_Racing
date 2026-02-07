# Track Follower Testing Guide

This guide explains how to test your TurtleBot3 with the square and circular track followers before running full RL training.

## 🎯 Purpose

These track followers help you:
1. **Test your robot setup** - Verify sensors and motors work correctly
2. **Validate your track design** - Ensure obstacles are properly positioned
3. **Baseline performance** - Compare RL-trained robot against rule-based behavior
4. **Troubleshoot issues** - Identify problems before training

---

## 📦 Square Track Follower

### How It Works
The robot follows a simple state machine:
1. **Move Forward** - Until wall detected at set distance
2. **Turn 90°** - Rotate counter-clockwise
3. **Repeat** - Complete laps around the square

### Track Setup
```
    [BOX]
     
[BOX]   [BOX]    <- 1.0-1.5m sides
     
    [BOX]
```

- Use 4 boxes/obstacles in square formation
- Recommended spacing: 1.0-1.5 meters between boxes
- Place robot inside facing a wall
- Ensure LIDAR can detect all walls

### Running

**Option 1: Using launch file (recommended)**
```bash
# Basic usage
ros2 launch turtlebot_racing square_track.launch.py

# Custom parameters
ros2 launch turtlebot_racing square_track.launch.py wall_distance:=0.35 forward_speed:=0.12
```

**Option 2: Direct execution**
```bash
ros2 run turtlebot_racing square_track
```

### Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `wall_distance` | 0.3 m | Distance from wall to trigger turn |
| `safe_distance` | 0.25 m | Emergency stop distance |
| `forward_speed` | 0.15 m/s | Linear velocity |
| `turn_speed` | 0.5 rad/s | Angular velocity for turns |
| `side_length` | 1.0 m | Expected side length (for timing) |

### Tuning Tips

**Robot overshoots corners:**
```bash
# Reduce wall distance
ros2 launch turtlebot_racing square_track.launch.py wall_distance:=0.25
```

**Robot too slow:**
```bash
# Increase speeds
ros2 launch turtlebot_racing square_track.launch.py forward_speed:=0.20 turn_speed:=0.6
```

**Turns not 90 degrees:**
- Turn duration calculated automatically
- Adjust `turn_speed` parameter
- Floor friction affects actual turn

---

## 🏁 Circular Track Follower

### How It Works
The robot uses **wall-following algorithm**:
1. **Maintain distance** from wall (right or left side)
2. **Proportional control** - Adjust turning based on distance error
3. **Speed adaptation** - Slow down near obstacles
4. **Lap counting** - Track distance traveled

### Track Setup
```
   [BOX][BOX]
 [BOX]     [BOX]
[BOX]  🤖   [BOX]   <- 0.5-1.0m radius
 [BOX]     [BOX]
   [BOX][BOX]
```

- Arrange 8-12 boxes in circular formation
- Recommended radius: 0.5-1.0 meters
- More boxes = smoother circle
- Place robot on track facing tangent direction

### Running

**Option 1: Using launch file (recommended)**
```bash
# Follow right wall (inside of circle)
ros2 launch turtlebot_racing circular_track.launch.py

# Follow left wall (outside of circle)
ros2 launch turtlebot_racing circular_track.launch.py follow_side:=left

# Custom parameters
ros2 launch turtlebot_racing circular_track.launch.py target_distance:=0.30 base_speed:=0.15
```

**Option 2: Direct execution**
```bash
ros2 run turtlebot_racing circular_track
```

### Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `follow_side` | 'right' | Wall to follow ('right' or 'left') |
| `target_distance` | 0.35 m | Desired distance from wall |
| `max_distance` | 0.50 m | Maximum allowed distance |
| `min_distance` | 0.20 m | Emergency stop threshold |
| `base_speed` | 0.12 m/s | Base linear velocity |
| `max_speed` | 0.18 m/s | Maximum velocity on straights |
| `turn_gain` | 1.5 | PID proportional gain |

### Tuning Tips

**Robot drifts away from wall:**
```bash
# Increase turn gain
ros2 param set /circular_track_follower turn_gain 2.0

# Or reduce target distance
ros2 launch turtlebot_racing circular_track.launch.py target_distance:=0.30
```

**Robot oscillates (wobbles):**
```bash
# Decrease turn gain
ros2 param set /circular_track_follower turn_gain 1.0

# Or increase target distance
ros2 launch turtlebot_racing circular_track.launch.py target_distance:=0.40
```

**Robot too cautious:**
```bash
# Increase speeds
ros2 launch turtlebot_racing circular_track.launch.py base_speed:=0.15 max_speed:=0.22
```

---

## 🛠️ Common Testing Workflow

### 1. Initial Setup
```bash
# Terminal 1: On TurtleBot3
ssh ubuntu@<turtlebot-ip>
ros2 launch turtlebot3_bringup robot.launch.py

# Terminal 2: On PC - Verify sensors
ros2 topic echo /scan --once
```

### 2. Test Square Track
```bash
# Position robot in square track
ros2 launch turtlebot_racing square_track.launch.py

# Watch for:
# - "Turn X/4" messages
# - "LAP X COMPLETED" messages
# - Smooth forward motion
# - Clean 90-degree turns
```

### 3. Test Circular Track
```bash
# Position robot on circular track
ros2 launch turtlebot_racing circular_track.launch.py

# Watch for:
# - "LAP X COMPLETED" messages
# - Stable wall distance (~0.35m)
# - Smooth circular motion
# - No oscillation
```

### 4. Compare Performance
```bash
# Record data
ros2 bag record /scan /cmd_vel /rosout

# Run both tracks multiple times
# Note completion times and smoothness
```

---

## 📊 Expected Behavior

### Square Track
- **Lap time:** 15-25 seconds (depends on size)
- **Behavior:** Stop-turn-go pattern
- **Challenges:** Sharp corners, precise turning

### Circular Track
- **Lap time:** 10-20 seconds (depends on radius)
- **Behavior:** Continuous smooth motion
- **Challenges:** Maintaining constant distance, smooth path

---

## 🐛 Troubleshooting

### Robot doesn't start moving
```bash
# Check LIDAR data
ros2 topic hz /scan  # Should be ~5-10 Hz

# Check node status
ros2 node list
ros2 node info /square_track_follower
```

### Robot crashes into walls

**Square Track:**
```bash
# Increase wall distance
ros2 launch turtlebot_racing square_track.launch.py wall_distance:=0.40

# Reduce speed
ros2 launch turtlebot_racing square_track.launch.py forward_speed:=0.10
```

**Circular Track:**
```bash
# Increase minimum distance
ros2 param set /circular_track_follower min_distance 0.25

# Reduce speed
ros2 launch turtlebot_racing circular_track.launch.py base_speed:=0.08
```

### Robot gets stuck

**Check LIDAR coverage:**
```bash
# Visualize in RViz
ros2 launch turtlebot3_bringup rviz2.launch.py
```

**Manually reset:**
```bash
# Stop current program (Ctrl+C)
# Use teleop to reposition
ros2 run turtlebot3_teleop teleop_keyboard
# Restart track follower
```

### Robot misses turns (Square)
- Walls too far from detection zone
- Increase `wall_distance` parameter
- Add more obstacles to make walls more visible

### Robot can't follow circle
- Circle too tight (reduce radius)
- Not enough obstacles (add more boxes)
- Wrong `follow_side` parameter
- Adjust `turn_gain` parameter

---

## 🎓 Using with RL Training

After testing these track followers:

1. **Use as demonstration data** - Record successful runs
2. **Compare RL performance** - Trained agent should outperform
3. **Reward shaping** - Design rewards based on observed behavior
4. **Track validation** - Ensure RL can physically complete the track

### Recording Demo Data
```bash
# Record successful runs
ros2 bag record -o square_demo /scan /cmd_vel
ros2 bag record -o circular_demo /scan /cmd_vel

# Use for imitation learning (advanced)
```

---

## 📈 Performance Metrics

### What to Measure
- **Lap completion time**
- **Number of collisions**
- **Distance from ideal path**
- **Smoothness of motion** (angular velocity variance)
- **Success rate** (% of laps completed)

### Logging Data
```bash
# The nodes log automatically:
# - Lap counts
# - Distance traveled
# - Sensor readings
# - Current state

# View logs
ros2 run rqt_console rqt_console
```

---

## 🔄 Next Steps

1. ✅ Test square track follower
2. ✅ Test circular track follower
3. ✅ Validate track setups work
4. ✅ Collect baseline performance metrics
5. ➡️ **Begin RL training** with `train_agent`
6. ➡️ Compare RL vs rule-based performance

---

## 💡 Tips for Best Results

### Square Track
- Keep sides equal length for predictable behavior
- Use consistent obstacle heights (LIDAR level)
- Corners should be at 90 degrees
- Start robot facing perpendicular to wall

### Circular Track
- More obstacles = smoother following
- Maintain consistent spacing between obstacles
- Larger radius = easier to follow
- Start robot facing tangent to circle

### General
- Good lighting for safety (though LIDAR doesn't need it)
- Clear floor surface (no cables, uneven surfaces)
- Fully charged battery
- Calibrated LIDAR sensor

---

**Remember:** These are baseline behaviors. Your RL-trained robot should learn to perform better, adapt to variations, and handle unexpected situations!
