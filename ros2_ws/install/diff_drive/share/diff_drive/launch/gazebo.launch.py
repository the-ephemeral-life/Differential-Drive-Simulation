import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import ExecuteProcess
from launch_ros.actions import Node

def generate_launch_description():
    pkg_name = 'diff_drive'
    pkg_share = get_package_share_directory(pkg_name)

    # 1. Path to URDF
    urdf_file = os.path.join(pkg_share, 'urdf', 'diff_drive.urdf')
    with open(urdf_file, 'r') as infp:
        robot_desc = infp.read()

    # 2. Launch Gazebo Harmonic (gz sim)
    # We use empty.sdf as the default world
    gazebo = ExecuteProcess(
        cmd=['gz', 'sim', '-r', 'empty.sdf'],
        output='screen'
    )

    # 3. Spawn the Robot
    # We spawn it slightly above ground (z=0.1) to prevent clipping
    spawn_entity = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=['-topic', 'robot_description',
                   '-name', 'my_robot',
                   '-z', '0.1'],
        output='screen'
    )

    # 4. Robot State Publisher
    # Takes the URDF and publishes the TFs (transforms) of the robot
    # Essential for the bridge and for other nodes to know where the robot parts are
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='both',
        parameters=[{'robot_description': robot_desc,
                     'use_sim_time': True}], 
    )

    # 5. Bridge ROS 2 <-> Gazebo
    # Connects the physics engine topics to standard ROS topics
    bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        arguments=[
            # Velocity Command (ROS -> Gazebo)
            '/cmd_vel@geometry_msgs/msg/Twist@gz.msgs.Twist',
            
            # Odometry (Gazebo -> ROS)
            '/odom@nav_msgs/msg/Odometry@gz.msgs.Odometry',
            
            # Joint States (Gazebo -> ROS)
            '/joint_states@sensor_msgs/msg/JointState@gz.msgs.Model',
            
            # TF (Gazebo -> ROS)
            '/tf@tf2_msgs/msg/TFMessage@gz.msgs.Pose_V'
        ],
        output='screen'
    )

    return LaunchDescription([
        gazebo,
        robot_state_publisher,
        spawn_entity,
        bridge
    ])