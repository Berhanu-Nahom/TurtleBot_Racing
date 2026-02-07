#!/bin/bash

# TurtleBot3 Racing Package Setup Script
# Run this script to set up your development environment

echo "======================================"
echo "TurtleBot3 Racing Package Setup"
echo "======================================"

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Check if ROS 2 is installed
if [ -z "$ROS_DISTRO" ]; then
    echo -e "${RED}Error: ROS 2 is not sourced. Please run:${NC}"
    echo "source /opt/ros/<your-distro>/setup.bash"
    exit 1
fi

echo -e "${GREEN}✓ ROS 2 detected: $ROS_DISTRO${NC}"

# Check if TurtleBot3 packages are installed
if ! ros2 pkg list | grep -q "turtlebot3"; then
    echo -e "${YELLOW}⚠ TurtleBot3 packages not found. Installing...${NC}"
    sudo apt update
    sudo apt install -y ros-${ROS_DISTRO}-turtlebot3*
else
    echo -e "${GREEN}✓ TurtleBot3 packages found${NC}"
fi

# Install Python dependencies
echo -e "${YELLOW}Installing Python dependencies...${NC}"
pip3 install -r requirements.txt

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ Python dependencies installed${NC}"
else
    echo -e "${RED}✗ Failed to install Python dependencies${NC}"
    exit 1
fi

# Set TURTLEBOT3_MODEL environment variable
if ! grep -q "TURTLEBOT3_MODEL" ~/.bashrc; then
    echo -e "${YELLOW}Adding TURTLEBOT3_MODEL to ~/.bashrc${NC}"
    echo "export TURTLEBOT3_MODEL=burger" >> ~/.bashrc
    echo -e "${GREEN}✓ Added TURTLEBOT3_MODEL=burger to ~/.bashrc${NC}"
else
    echo -e "${GREEN}✓ TURTLEBOT3_MODEL already set${NC}"
fi

# Get the workspace directory
WORKSPACE_DIR=$(pwd | sed 's/\/src\/.*//')

# Build the package
echo -e "${YELLOW}Building package...${NC}"
cd $WORKSPACE_DIR
colcon build --packages-select turtlebot_racing

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ Package built successfully${NC}"
else
    echo -e "${RED}✗ Failed to build package${NC}"
    exit 1
fi

# Source the workspace
source $WORKSPACE_DIR/install/setup.bash

echo ""
echo -e "${GREEN}======================================"
echo "Setup Complete!"
echo "======================================${NC}"
echo ""
echo "Next steps:"
echo "1. Source your workspace: source $WORKSPACE_DIR/install/setup.bash"
echo "2. On TurtleBot3: ros2 launch turtlebot3_bringup robot.launch.py"
echo "3. On Remote PC: ros2 launch turtlebot_racing train.launch.py"
echo ""
echo "For testing: ros2 launch turtlebot_racing test.launch.py"
echo ""
