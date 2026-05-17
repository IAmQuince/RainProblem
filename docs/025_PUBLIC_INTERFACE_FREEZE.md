# Public Interface Freeze

**Document ID:** RP-API-FREEZE-R03  
**Revision:** R03

## Stable commands

- `python -m rain_problem`
- `python -m rain_problem --gui auto`
- `python -m rain_problem --gui qt`
- `python -m rain_problem --gui pygame`
- `python -m rain_problem --headless --frames 300`
- `python -m rain_problem --diagnostics`
- `python -m rain_problem --settings path/to/settings.json`

## Stable Python API

- `rain_problem.get_app_info()`
- `rain_problem.settings.default_settings()`
- `rain_problem.settings.load_settings()`
- `rain_problem.settings.save_settings()`
- `rain_problem.simulation.RainSimulation`
- `rain_problem.simulation.run_headless_simulation()`
- `rain_problem.prediction.predict_circle_target_collision()`
- `rain_problem.prediction.predict_circle_target_collision_result()`
- `rain_problem.prediction.predict_circle_target_collision_legacy()`

## Compatibility rule

Future package runs must preserve these entry points or add a documented compatibility shim.
