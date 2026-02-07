#!/bin/bash

# Simple Test Menu for TurtleBot3 Racing Package
# Run this to choose which component to test

echo "=================================================="
echo "  TurtleBot3 Racing - Individual Test Menu"
echo "=================================================="
echo ""
echo "Select a test to run:"
echo ""
echo "1) Square Track Follower"
echo "2) Circular Track Follower"
echo "3) RL Environment Only (no training)"
echo "4) Short Training Test (10 episodes)"
echo "5) Full Training (1000 episodes)"
echo "6) Test Trained Model"
echo "7) Manual Robot Control"
echo "8) Check Robot Connection"
echo "9) Exit"
echo ""
read -p "Enter your choice (1-9): " choice

case $choice in
    1)
        echo ""
        echo "Starting Square Track Follower..."
        echo "Press Ctrl+C to stop"
        echo ""
        python3 test_square_only.py
        ;;
    2)
        echo ""
        echo "Starting Circular Track Follower..."
        echo "Press Ctrl+C to stop"
        echo ""
        python3 test_circular_only.py
        ;;
    3)
        echo ""
        echo "Starting RL Environment Test..."
        echo "Press Ctrl+C to stop"
        echo ""
        python3 test_environment_only.py
        ;;
    4)
        echo ""
        echo "Starting Short Training Test (10 episodes)..."
        echo "Press Ctrl+C to stop"
        echo ""
        python3 test_training_short.py
        ;;
    5)
        echo ""
        echo "Starting Full Training (1000 episodes)..."
        echo "This will take a long time!"
        echo "Press Ctrl+C to stop"
        echo ""
        ros2 run turtlebot_racing train_agent
        ;;
    6)
        echo ""
        echo "Starting Trained Model Test..."
        echo "Press Ctrl+C to stop"
        echo ""
        ros2 run turtlebot_racing test_agent
        ;;
    7)
        echo ""
        echo "Starting Manual Control..."
        echo "Use keyboard to control robot"
        echo ""
        ros2 run turtlebot3_teleop teleop_keyboard
        ;;
    8)
        echo ""
        echo "Checking Robot Connection..."
        echo ""
        echo "Available topics:"
        ros2 topic list
        echo ""
        echo "LIDAR data (first reading):"
        timeout 5s ros2 topic echo /scan --once
        ;;
    9)
        echo "Exiting..."
        exit 0
        ;;
    *)
        echo "Invalid choice. Please run again and select 1-9."
        exit 1
        ;;
esac

echo ""
echo "Test completed!"
echo ""
