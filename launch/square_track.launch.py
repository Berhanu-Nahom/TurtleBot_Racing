from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration

def generate_launch_description():
    # Declare launch arguments
    wall_distance_arg = DeclareLaunchArgument(
        'wall_distance',
        default_value='0.3',
        description='Distance from wall to start turning (meters)'
    )
    
    forward_speed_arg = DeclareLaunchArgument(
        'forward_speed',
        default_value='0.15',
        description='Forward movement speed (m/s)'
    )
    
    turn_speed_arg = DeclareLaunchArgument(
        'turn_speed',
        default_value='0.5',
        description='Turning speed (rad/s)'
    )
    
    return LaunchDescription([
        wall_distance_arg,
        forward_speed_arg,
        turn_speed_arg,
        
        Node(
            package='turtlebot_racing',
            executable='square_track',
            name='square_track_follower',
            output='screen',
            parameters=[{
                'use_sim_time': False,
                'wall_distance': LaunchConfiguration('wall_distance'),
                'forward_speed': LaunchConfiguration('forward_speed'),
                'turn_speed': LaunchConfiguration('turn_speed'),
            }]
        )
    ])
