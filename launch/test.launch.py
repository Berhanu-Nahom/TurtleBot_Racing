from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='turtlebot_racing',
            executable='test_agent',
            name='turtlebot_testing',
            output='screen',
            parameters=[{
                'use_sim_time': False  # Set to True if using Gazebo simulation
            }]
        )
    ])
