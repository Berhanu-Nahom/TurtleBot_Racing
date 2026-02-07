from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration

def generate_launch_description():
    # Declare launch arguments
    follow_side_arg = DeclareLaunchArgument(
        'follow_side',
        default_value='right',
        description='Which wall to follow: right or left'
    )
    
    target_distance_arg = DeclareLaunchArgument(
        'target_distance',
        default_value='0.35',
        description='Target distance from wall (meters)'
    )
    
    base_speed_arg = DeclareLaunchArgument(
        'base_speed',
        default_value='0.12',
        description='Base movement speed (m/s)'
    )
    
    return LaunchDescription([
        follow_side_arg,
        target_distance_arg,
        base_speed_arg,
        
        Node(
            package='turtlebot_racing',
            executable='circular_track',
            name='circular_track_follower',
            output='screen',
            parameters=[{
                'use_sim_time': False,
                'follow_side': LaunchConfiguration('follow_side'),
                'target_distance': LaunchConfiguration('target_distance'),
                'base_speed': LaunchConfiguration('base_speed'),
            }]
        )
    ])
