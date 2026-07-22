import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch.conditions import IfCondition
from launch_ros.actions import Node


def generate_launch_description():
    pkg_share = get_package_share_directory('tl_740D_imu_pkg')

    urdf_path = os.path.join(pkg_share, 'descriptions', 'urdf', 'tl740D_imu.urdf.xacro')
    rviz_config_path = os.path.join(pkg_share, 'rviz', 'tl740d.rviz')

    with open(urdf_path, 'r') as f:
        robot_description_content = f.read()

    # ----- Launch arguments (co the override khi chay: ros2 launch ... port:=/dev/ttyUSB1) -----
    port_arg = DeclareLaunchArgument(
        'port', default_value='/dev/ttyUSB0',
        description='Cong serial ket noi TL740D'
    )
    baudrate_arg = DeclareLaunchArgument(
        'baudrate', default_value='115200',
        description='Baudrate serial'
    )
    frame_id_arg = DeclareLaunchArgument(
        'frame_id', default_value='imu_link',
        description='Frame id cua cam bien IMU'
    )
    parent_frame_arg = DeclareLaunchArgument(
        'parent_frame', default_value='world',
        description='Frame goc de broadcast TF dong'
    )
    use_rviz_arg = DeclareLaunchArgument(
        'use_rviz', default_value='true',
        description='Co mo rviz2 tu dong hay khong'
    )

    # ----- robot_state_publisher: publish TF tinh tu URDF -----
    robot_state_publisher_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='screen',
        parameters=[{'robot_description': robot_description_content}]
    )

    # ----- Node doc IMU + publish topic + TF dong -----
    imu_node = Node(
        package='tl_740D_imu_pkg',
        executable='test_tl740D.py',
        name='imu_sensor',
        output='screen',
        parameters=[{
            'port': LaunchConfiguration('port'),
            'baudrate': LaunchConfiguration('baudrate'),
            'frame_id': LaunchConfiguration('frame_id'),
            'parent_frame': LaunchConfiguration('parent_frame'),
        }]
    )

    # ----- RViz2 (tuy chon, co the tat bang use_rviz:=false) -----
    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',
        arguments=['-d', rviz_config_path] if os.path.exists(rviz_config_path) else [],
        condition=IfCondition(LaunchConfiguration('use_rviz'))
    )

    return LaunchDescription([
        port_arg,
        baudrate_arg,
        frame_id_arg,
        parent_frame_arg,
        use_rviz_arg,
        robot_state_publisher_node,
        imu_node,
        rviz_node,
    ])