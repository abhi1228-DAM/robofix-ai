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
