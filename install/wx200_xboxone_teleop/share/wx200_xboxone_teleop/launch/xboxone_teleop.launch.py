#!/usr/bin/env python3
"""
Launch file for Xbox One teleoperation of WidowX-200
"""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
from ament_index_python.packages import get_package_share_directory
import os


def generate_launch_description():
    # Declare arguments
    robot_model_arg = DeclareLaunchArgument(
        'robot_model',
        default_value='wx200',
        description='Robot model name'
    )
    
    use_sim_arg = DeclareLaunchArgument(
        'use_sim',
        default_value='false',
        description='Launch in simulation mode'
    )
    
    # Get package share directory
    pkg_share = get_package_share_directory('wx200_xboxone_teleop')
    config_file = os.path.join(pkg_share, 'config', 'xboxone_config.yaml')
    
    # Launch Interbotix control stack (handles robot drivers, RViz)
    interbotix_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            PathJoinSubstitution([
                FindPackageShare('interbotix_xsarm_control'),
                'launch',
                'xsarm_control.launch.py'
            ])
        ]),
        launch_arguments={
            'robot_model': LaunchConfiguration('robot_model'),
            'use_sim': LaunchConfiguration('use_sim'),
        }.items()
    )
    
    # Joy node (reads controller)
    joy_node = Node(
        package='joy',
        executable='joy_node',
        name='joy_node',
        parameters=[{
            'dev': '/dev/input/js0',
            'deadzone': 0.1,
            'autorepeat_rate': 20.0
        }],
        remappings=[
            ('joy', [LaunchConfiguration('robot_model'), '/commands/joy_raw'])
        ]
    )
    
    # Our Xbox One teleoperation node
    teleop_node = Node(
        package='wx200_xboxone_teleop',
        executable='teleop_node',
        name='xboxone_teleop_node',
        output='screen',
        parameters=[{
            'robot_model': LaunchConfiguration('robot_model'),
            'config_file': config_file
        }]
    )
    
    return LaunchDescription([
        robot_model_arg,
        use_sim_arg,
        interbotix_launch,
        joy_node,
        teleop_node
    ])
