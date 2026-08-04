"""Launch the cetacean detector node with a params file.

Usage:
  ros2 launch cetacean_detector cetacean_detector.launch.py \
      params:=/path/to/config/params_adaptive.yaml

The detector then listens on its image/telemetry topics; publish frames with a
live camera driver or the companion demo_source.launch.py.
"""
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    params = LaunchConfiguration("params")

    return LaunchDescription([
        DeclareLaunchArgument(
            "params",
            description="Path to a detector params YAML (params_fixed / "
                        "params_adaptive / params_range)."),
        Node(
            package="cetacean_detector",
            executable="detector_node",
            name="cetacean_detector",
            output="screen",
            parameters=[params],
        ),
    ])
