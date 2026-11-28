"""RViz only (no Gazebo).  ros2 launch dangpo_description display.launch.py [gui:=true]"""
import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition, UnlessCondition
from launch.substitutions import Command, LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    share = get_package_share_directory('dangpo_description')
    xacro_file = os.path.join(share, 'urdf', 'dangpo.urdf.xacro')
    gui = LaunchConfiguration('gui')
    robot_description = ParameterValue(
        Command(['xacro ', xacro_file, ' gazebo:=false',
                 ' light_r:=', LaunchConfiguration('light_r'),
                 ' light_g:=', LaunchConfiguration('light_g'),
                 ' light_b:=', LaunchConfiguration('light_b')]),
        value_type=str)
    return LaunchDescription([
        DeclareLaunchArgument('gui', default_value='true', description='joint_state_publisher_gui (prop joints)'),
        DeclareLaunchArgument('light_r', default_value='1.0'),
        DeclareLaunchArgument('light_g', default_value='1.0'),
        DeclareLaunchArgument('light_b', default_value='1.0'),
        Node(package='robot_state_publisher', executable='robot_state_publisher',
             parameters=[{'robot_description': robot_description}], output='screen'),
        Node(package='joint_state_publisher_gui', executable='joint_state_publisher_gui', condition=IfCondition(gui)),
        Node(package='joint_state_publisher', executable='joint_state_publisher', condition=UnlessCondition(gui)),
        Node(package='rviz2', executable='rviz2', arguments=['-d', os.path.join(share, 'rviz', 'display.rviz')],
             output='screen'),
    ])
