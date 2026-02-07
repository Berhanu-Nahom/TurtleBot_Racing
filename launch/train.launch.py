from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='turtlebot_racing',
            executable='train_agent',
            name='turtlebot_training',
            output='screen',
            parameters=[{
                'use_sim_time': False  # Set to True if using Gazebo simulation
            }]
        )
    ])
