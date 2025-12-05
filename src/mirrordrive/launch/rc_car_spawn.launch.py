import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from launch.substitutions import LaunchConfiguration
import xacro  


def generate_launch_description():
    # Package paths
    pkg_mirrordrive = get_package_share_directory('mirrordrive')
    pkg_ros_gz_sim = get_package_share_directory('ros_gz_sim')

    # World file
    world_file = os.path.join(pkg_mirrordrive, 'worlds', 'racetrack.sdf')

    # Xacro file
    xacro_file = os.path.join(pkg_mirrordrive, 'models', 'rccar.xacro')

    xacro_doc = xacro.process_file(xacro_file)
    robot_description = xacro_doc.toxml()

    # === 2) Start Gazebo Sim with the world ===
    gz_sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_ros_gz_sim, 'launch', 'gz_sim.launch.py')
        ),
        launch_arguments={
            'gz_args': f'-r -v 4 {world_file}'
        }.items(),
    )

    # Robot_state_publisher: publish URDF as /tf 
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='both',
        parameters=[
            {'use_sim_time': True},
            {'robot_description': robot_description},
        ]
    )

    # ROS <-> Gazebo bridge for Topics 
    bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        parameters=[{
            'config_file': os.path.join(pkg_mirrordrive, 'config', 'ros_gz_bridge.yaml'),
            'qos_overrides./tf_static.publisher.durability': 'transient_local',
        }],
        output='screen'
    )

    # Spawn the model into the world from URDF 
    gz_spawn_entity = Node(
        package='ros_gz_sim',
        executable='create',
        output='screen',
        arguments=[
            '-name', 'mirrordrive',
            '-string', robot_description,
            '-z', '0.15',
            '-allow_renaming', 'true',
        ]
    )

    return LaunchDescription([
        gz_sim,
        bridge,
        robot_state_publisher,
        gz_spawn_entity,
    ])
