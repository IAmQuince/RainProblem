import rain_problem
from rain_problem import get_app_info


def test_app_info_has_required_keys():
    info = get_app_info()
    assert info["app_name"] == "Rain Problem"
    assert info["package_id"] == "20260516_04_lfo-shapes"


def test_paths_exports_gui_runtime_aliases():
    import rain_problem.paths as paths

    assert callable(paths.runtime_dir)
    assert callable(paths.runtime_data_dir)
    assert paths.runtime_dir() == paths.runtime_data_dir()
