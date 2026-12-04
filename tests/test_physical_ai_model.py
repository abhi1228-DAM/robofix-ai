"""Regression checks tying the Gazebo model, TF frames and Nav2 footprint together."""
from __future__ import annotations

import math
from pathlib import Path
import xml.etree.ElementTree as ET



ROOT = Path(__file__).resolve().parents[1]
SDF_PATH = ROOT / "simulation" / "robofix_single_robot.sdf"
NAV2_PATH = ROOT / "deployment" / "physical_ai" / "config" / "nav2_params.yaml"
SLAM_PATH = ROOT / "deployment" / "physical_ai" / "config" / "slam_toolbox.yaml"
BT_DIR = ROOT / "deployment" / "physical_ai" / "launch"


def _vehicle_model():
    root = ET.parse(SDF_PATH).getroot()
    model = root.find(".//model[@name='vehicle_blue']")
    assert model is not None
    return model


def test_drive_wheels_are_axle_aligned_cylinders_with_matching_inertia():
    model = _vehicle_model()
    for name in ("left_wheel", "right_wheel"):
        link = model.find(f"link[@name='{name}']")
        assert link is not None
        for geometry in ("visual", "collision"):
            cylinder = link.find(f"{geometry}/geometry/cylinder")
            assert cylinder is not None
            assert math.isclose(float(cylinder.findtext("radius")), 0.30)
            assert math.isclose(float(cylinder.findtext("length")), 0.12)
        inertia = link.find("inertial/inertia")
        assert inertia is not None
        assert math.isclose(float(inertia.findtext("ixx")), 0.0474)
        assert math.isclose(float(inertia.findtext("iyy")), 0.0474)
        assert math.isclose(float(inertia.findtext("izz")), 0.09)
        joint = model.find(f"joint[@name='{name}_joint']")
        assert joint is not None
        axis = joint.findtext("axis/xyz")
        assert axis is not None and axis.split() == ["0", "0", "1"]


def test_drive_axle_tf_offset_matches_wheel_axis_and_chassis_pose():
    model = _vehicle_model()
    chassis_pose = [float(v) for v in model.findtext("link[@name='chassis']/pose").split()]
    left_pose = [float(v) for v in model.findtext("link[@name='left_wheel']/pose").split()]
    right_pose = [float(v) for v in model.findtext("link[@name='right_wheel']/pose").split()]
    assert math.isclose(left_pose[0], right_pose[0], abs_tol=1e-6)
    assert math.isclose(left_pose[1], -right_pose[1], abs_tol=1e-6)
    assert math.isclose(left_pose[2], right_pose[2], abs_tol=1e-6)
    axle_x = (left_pose[0] + right_pose[0]) / 2.0
    axle_z = (left_pose[2] + right_pose[2]) / 2.0
    assert math.isclose(axle_x - chassis_pose[0], 0.705710, abs_tol=1e-5)
    assert math.isclose(axle_z - chassis_pose[2], -0.200, abs_tol=1e-5)


def test_nav2_and_slam_use_drive_axle_with_measured_asymmetric_footprint():
    nav = NAV2_PATH.read_text()
    slam = SLAM_PATH.read_text()
    base = "vehicle_blue/drive_axle"
    expected = '[[0.300, 0.685], [0.300, -0.685], [-1.711, -0.685], [-1.711, 0.685]]'
    assert nav.count(f"robot_base_frame: {base}") == 4
    assert nav.count(f'footprint: "{expected}"') == 2
    assert f"base_frame: {base}" in slam


def test_default_navigation_trees_do_not_spin_or_clear_costmaps_on_failure():
    for name in (
        "navigate_to_pose_w_replanning_and_recovery.xml",
        "navigate_through_poses_w_replanning_and_recovery.xml",
    ):
        root = ET.parse(BT_DIR / name).getroot()
        tags = {element.tag for element in root.iter()}
        assert "Spin" not in tags
        assert "ClearEntireCostmap" not in tags
        assert "RecoveryNode" not in tags
        assert "FollowPath" in tags
