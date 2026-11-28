"""Gazebo Harmonic + VRX world + Dangpo.

  ros2 launch dangpo_description vrx.launch.py                       # sydney_regatta
  ros2 launch dangpo_description vrx.launch.py rviz:=true cam_width:=960 cam_height:=540

Needs the VRX workspace (vrx_gz) sourced: its plugins (libSimpleHydrodynamics.so, libPolyhedraBuoyancyDrag.so)
and worlds are taken from there.
"""
import os
from ament_index_python.packages import get_package_share_directory, PackageNotFoundError
from launch import LaunchDescription
from launch.actions import (DeclareLaunchArgument, IncludeLaunchDescription, OpaqueFunction,
                            SetEnvironmentVariable, AppendEnvironmentVariable)
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def _setup(context):
    lc = lambda n: LaunchConfiguration(n).perform(context)
    share = get_package_share_directory('dangpo_description')
    world = lc('world')
    world_file = world if world.endswith('.sdf') else world + '.sdf'
    try:
        cand = os.path.join(get_package_share_directory('vrx_gz'), 'worlds', world_file)
        if os.path.exists(cand):
            world_file = cand
    except PackageNotFoundError:
        pass
    world_name = os.path.splitext(os.path.basename(world_file))[0]

    import xacro
    doc = xacro.process_file(
        os.path.join(share, 'urdf', 'dangpo.urdf.xacro'),
        mappings={'gazebo': 'true',
                  'mesh_prefix': 'file://' + os.path.join(share, 'meshes'),
                  'cam_width': lc('cam_width'), 'cam_height': lc('cam_height'), 'cam_rate': lc('cam_rate'),
                  'light_r': lc('light_r'), 'light_g': lc('light_g'), 'light_b': lc('light_b'),
                  'light_beam_deg': lc('light_beam_deg')})
    urdf = doc.toxml()

    gz = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(
            get_package_share_directory('ros_gz_sim'), 'launch', 'gz_sim.launch.py')),
        launch_arguments={'gz_args': ('-s ' if lc('headless') == 'true' else '') + f'-r -v 3 {world_file}',
                          'on_exit_shutdown': 'true'}.items())

    rsp = Node(package='robot_state_publisher', executable='robot_state_publisher', output='screen',
               parameters=[{'robot_description': urdf, 'use_sim_time': True}])

    spawn = Node(package='ros_gz_sim', executable='create', output='screen',
                 arguments=['-world', world_name, '-name', 'dangpo', '-string', urdf,
                            '-x', lc('x'), '-y', lc('y'), '-z', lc('z'), '-Y', lc('yaw')])

    bridge = Node(package='ros_gz_bridge', executable='parameter_bridge', output='screen',
                  parameters=[{'config_file': os.path.join(share, 'config', 'bridge.yaml'),
                               'use_sim_time': True}],
                  remappings=[('/dangpo/odom/tf', '/tf')])

    rviz = Node(package='rviz2', executable='rviz2', output='screen',
                arguments=['-d', os.path.join(share, 'rviz', 'sim.rviz')],
                parameters=[{'use_sim_time': True}],
                condition=IfCondition(lc('rviz')))
    return [gz, rsp, spawn, bridge, rviz]


def generate_launch_description():
    share = get_package_share_directory('dangpo_description')
    args = [
        ('world', 'sydney_regatta'), ('x', '-532.0'), ('y', '162.0'), ('z', '0.15'), ('yaw', '1.0'),
        ('rviz', 'false'), ('headless', 'false'), ('cam_width', '1920'), ('cam_height', '1080'), ('cam_rate', '15'),
        ('light_r', '1.0'), ('light_g', '1.0'), ('light_b', '1.0'), ('light_beam_deg', '60'),
    ]
    return LaunchDescription(
        [DeclareLaunchArgument(n, default_value=v) for n, v in args] + [
            AppendEnvironmentVariable('GZ_SIM_RESOURCE_PATH', os.path.dirname(share)),
            OpaqueFunction(function=_setup)])
