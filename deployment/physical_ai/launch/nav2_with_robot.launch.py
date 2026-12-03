"""Launch Nav2 and a guarded velocity relay to the Gazebo robot."""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration


def generate_launch_description():
    nav2_share = get_package_share_directory("nav2_bringup")
    navigation_launch = os.path.join(
        nav2_share, "launch", "navigation_launch.py"
    )

    include_navigation = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(navigation_launch),
        launch_arguments={
            "params_file": LaunchConfiguration("params_file"),
            "use_sim_time": LaunchConfiguration("use_sim_time"),
            "autostart": LaunchConfiguration("autostart"),
            "use_composition": "False",
            "use_respawn": "True",
        }.items(),
    )

    # The SLAM sidecar publishes the self-filtered scan. Keep the controller
    # -> cmd_vel_nav -> velocity_smoother -> /cmd_vel path intact.
    command_relay = ExecuteProcess(
        cmd=["python3", "/config/cmd_vel_relay.py"],
        output="screen",
        respawn=True,
        respawn_delay=2.0,
    )

    return LaunchDescription(
        [
            DeclareLaunchArgument(
                "params_file",
                default_value="/config/nav2_params.yaml",
                description="Robot-specific Nav2 parameter file",
            ),
            DeclareLaunchArgument(
                "use_sim_time",
                default_value="true",
                description="Use the Gazebo simulation clock",
            ),
            DeclareLaunchArgument(
                "autostart",
                default_value="true",
                description="Automatically activate the Nav2 lifecycle nodes",
            ),
            command_relay,
            include_navigation,
        ]
    )
