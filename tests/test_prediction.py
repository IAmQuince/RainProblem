from rain_problem.model import CircleState, TargetState
from rain_problem.prediction import (
    predict_circle_target_collision,
    predict_circle_target_collision_legacy,
    predict_circle_target_collision_result,
    predict_target_x_at_time,
    wrapped_interval_segments,
)


def test_predict_target_x_at_time_wraps():
    target = TargetState(x=790, y=400, width=100, height=200, speed_px_s=180)
    assert predict_target_x_at_time(target, 1.0, 800) == 170


def test_wrapped_interval_segments_splits_right_edge():
    assert wrapped_interval_segments(790, 20, 800) == [(790, 800.0), (0.0, 10)]


def test_prediction_true_for_direct_top_overlap():
    circle = CircleState(x=450, y=0, radius=5, speed_px_s=300)
    target = TargetState(x=450, y=400, width=100, height=200, speed_px_s=0)
    assert predict_circle_target_collision(circle, target, 600, 800) is True


def test_prediction_false_when_path_misses():
    circle = CircleState(x=50, y=0, radius=5, speed_px_s=300)
    target = TargetState(x=450, y=400, width=100, height=200, speed_px_s=0)
    assert predict_circle_target_collision(circle, target, 600, 800) is False


def test_prediction_handles_wrapped_target_interval():
    circle = CircleState(x=3, y=0, radius=5, speed_px_s=300)
    target = TargetState(x=790, y=400, width=40, height=200, speed_px_s=0)
    assert predict_circle_target_collision(circle, target, 600, 800) is True


def test_swept_interval_catches_moving_front_face_hit_missed_by_legacy():
    # This is the screenshot class of failure: the particle is not overlapping
    # at the target top endpoint or screen-bottom endpoint, but the moving
    # rectangle sweeps into it while the particle is vertically inside the target.
    circle = CircleState(x=650, y=0, radius=5, speed_px_s=300)
    target = TargetState(x=300, y=400, width=100, height=200, speed_px_s=180)
    assert predict_circle_target_collision_legacy(circle, target, 600, 800) is False
    result = predict_circle_target_collision_result(circle, target, 600, 800, mode="continuous_swept_interval")
    assert result.will_collide is True
    assert result.reason in {"swept_front_face", "swept_interval"}
    assert result.impact_time_s is not None


def test_top_or_bottom_mode_preserves_legacy_behavior():
    circle = CircleState(x=650, y=0, radius=5, speed_px_s=300)
    target = TargetState(x=300, y=400, width=100, height=200, speed_px_s=180)
    assert predict_circle_target_collision(circle, target, 600, 800, mode="top_or_bottom") is False


def test_simulation_refreshes_predictions_for_existing_active_circle():
    from rain_problem.settings import default_settings
    from rain_problem.simulation import RainSimulation

    settings = default_settings()
    settings["window"]["width"] = 800
    settings["window"]["height"] = 600
    settings["simulation"]["spawn_attempts_per_frame"] = 0
    settings["simulation"]["prediction_mode"] = "continuous_swept_interval"
    sim = RainSimulation(settings)
    circle = CircleState(x=650, y=150, radius=5, speed_px_s=300)
    circle.predicted_collision = False
    sim.state.circles.append(circle)
    sim.state.target = TargetState(x=300, y=400, width=100, height=200, speed_px_s=180)
    sim.refresh_predictions()
    assert circle.predicted_collision is True
    assert sim.state.stats.current_predicted_collisions == 1


def test_step_refreshes_after_target_motion_before_visible_draw():
    from rain_problem.settings import default_settings
    from rain_problem.simulation import RainSimulation

    settings = default_settings()
    settings["window"]["width"] = 800
    settings["window"]["height"] = 600
    settings["simulation"]["spawn_attempts_per_frame"] = 0
    settings["simulation"]["prediction_mode"] = "continuous_swept_interval"
    sim = RainSimulation(settings)
    sim.state.target = TargetState(x=300, y=400, width=100, height=200, speed_px_s=180)
    circle = CircleState(x=650, y=150, radius=5, speed_px_s=300)
    sim.state.circles.append(circle)
    sim.step(1.0 / 60.0, spawn=False)
    assert circle.predicted_collision is True
    assert sim.state.stats.current_predicted_collisions == 1
