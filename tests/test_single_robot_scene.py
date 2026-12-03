from robofix_3d_scene import SCENE_HTML


def test_scene_contains_one_robot_model():
    assert SCENE_HTML.count("const rover = new THREE.Group(); scene.add(rover)") == 1
    assert "greenRover" not in SCENE_HTML


def test_scene_has_one_vehicle_status_panel():
    assert 'id="blue-state"' in SCENE_HTML
    assert 'id="green-state"' not in SCENE_HTML
    assert "BLUE ROBOT ODOMETRY LIVE" in SCENE_HTML


def test_robot_pose_is_updated_from_odometry():
    assert "updateVehiclePose(rover, blueState, -1.0)" in SCENE_HTML
    assert "state.position_x_m" in SCENE_HTML
    assert "state.yaw_rad" in SCENE_HTML


def test_simulation_world_contains_exactly_one_mobile_robot():
    from pathlib import Path
    import xml.etree.ElementTree as ET

    world_path = Path(__file__).parents[1] / "simulation" / "robofix_single_robot.sdf"
    root = ET.parse(world_path).getroot()
    world = root.find("world")
    models = [model.attrib.get("name") for model in world.findall("model")]
    mobile_robots = [name for name in models if name != "ground_plane"]
    assert mobile_robots == ["vehicle_blue"]


def test_single_robot_world_baseline_matches_telemetry_configuration():
    from pathlib import Path
    import xml.etree.ElementTree as ET

    world_path = Path(__file__).parents[1] / "simulation" / "robofix_single_robot.sdf"
    root = ET.parse(world_path).getroot()
    plugin = root.find(".//plugin[@name='gz::sim::systems::DiffDrive']")
    assert plugin is not None
    assert plugin.findtext("odom_publish_frequency") == "20"
