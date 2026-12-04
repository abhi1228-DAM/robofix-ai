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
    models = world.findall("model")
    diff_drive_models = [
        model.attrib.get("name")
        for model in models
        if model.find("plugin[@name='gz::sim::systems::DiffDrive']") is not None
    ]
    assert diff_drive_models == ["vehicle_blue"]
    # Arena walls and obstacles are static fixtures, not additional robots.
    for model in models:
        if model.attrib.get("name") not in {"ground_plane", "vehicle_blue"}:
            assert model.findtext("static") == "true"


def test_single_robot_world_baseline_matches_telemetry_configuration():
    from pathlib import Path
    import xml.etree.ElementTree as ET

    world_path = Path(__file__).parents[1] / "simulation" / "robofix_single_robot.sdf"
    root = ET.parse(world_path).getroot()
    plugin = root.find(".//plugin[@name='gz::sim::systems::DiffDrive']")
    assert plugin is not None
    assert plugin.findtext("odom_publish_frequency") == "20"


def test_scene_uses_live_lidar_returns_not_a_decorative_sweep():
    from pathlib import Path
    source = Path(__file__).parents[1] / "robofix_3d_scene.py"
    text = source.read_text(encoding="utf-8")
    assert "collect_live_mapping()" in text
    assert 'scan = snapshot.get("scan")' in text
    assert 'snapshot["lidar"] = lidar' in text
    assert "updateLiveLidar(LIVE_ODOMETRY.lidar || {})" in SCENE_HTML
    assert "new THREE.Points(scanGeometry, scanMaterial)" in SCENE_HTML
    assert "decorative, not sensor data" not in SCENE_HTML
