import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from launch.substitutions import LaunchConfiguration, Command

def generate_launch_description():
    
    # 1. Configuration
    # Replace 'path/to/my_robot.urdf' with the ABSOLUTE path to your file
    urdf_file = '/home/himank/ros2_ws/src/diff_drive/urdf/diff_drive.urdf' 
    
    with open(urdf_file, 'r') as infp:
        robot_desc = infp.read()

    # 2. Start Gazebo (GZ Sim)
    # We use the standard ros_gz_sim launch file
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            os.path.join(get_package_share_directory('ros_gz_sim'), 'launch', 'gz_sim.launch.py')
        ]),
        launch_arguments={'gz_args': '-r empty.sdf'}.items(),
    )

    # 3. Spawn the Robot
    spawn_entity = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=['-topic', 'robot_description', 
                   '-name', 'my_robot', 
                   '-z', '0.5'],
        output='screen'
    )

    # 4. Robot State Publisher (Publishes TF tree for RViz)
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='both',
        parameters=[{'robot_description': robot_desc,
                     'use_sim_time': True}],
    )

    # 5. Bridge (Connects Gazebo Plugins to ROS Topics)
    # This maps the internal Gazebo topics to ROS 2 topics
    # 5. Bridge (Connects Gazebo Plugins to ROS Topics)
    bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        arguments=[
            # Velocity Command (ROS -> Gz)
            '/cmd_vel@geometry_msgs/msg/Twist@gz.msgs.Twist',
            
            # Lidar (Gz -> ROS)
            '/scan@sensor_msgs/msg/LaserScan@gz.msgs.LaserScan',
            
            # Odometry (Gz -> ROS)
            '/odom@nav_msgs/msg/Odometry@gz.msgs.Odometry',
            
            # TF / Pose (Gz -> ROS)
            '/tf@tf2_msgs/msg/TFMessage@gz.msgs.Pose_V',
            
            # Clock (Gz -> ROS)
            '/clock@rosgraph_msgs/msg/Clock@gz.msgs.Clock',
            
            # ===> THIS IS THE NEW LINE <===
            # Wheel Angles (Gz -> ROS)
            '/joint_states@sensor_msgs/msg/JointState@gz.msgs.Model'
        ],
        parameters=[{'qos_overrides./tf.publisher.reliability': 'reliable'}],
        output='screen'
    )
    # 6. RViz
    rviz = Node(
        package='rviz2',
        executable='rviz2',
        arguments=[],
        output='screen'
    )

    return LaunchDescription([
        gazebo,
        robot_state_publisher,
        spawn_entity,
        bridge,
        rviz
    ])