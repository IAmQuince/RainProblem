# Simulation Model Spec

**Document ID:** RP-SIM-R03  
**Revision:** R03

## Entities

- `CircleState`: x, y, radius, speed, predicted collision, prediction reason, predicted impact time, actual collision flag.
- `TargetState`: x, y, width, height, horizontal speed.
- `SimulationState`: world dimensions, target, circles, stats, pause state.

## Motion

Particles fall vertically at `circle_speed_px_s`.  The target moves horizontally at `target_speed_px_s` and wraps around the world width.

## Spawn

Each frame performs `spawn_attempts_per_frame` independent attempts with probability `spawn_probability`, capped by `max_active_circles`.

## Prediction

New circles are classified at spawn time.  R03 default mode is `swept_interval`.


## R03 Active Prediction Refresh

R03 recomputes each active circle prediction before drawing. Spawn-time totals remain available for history, while current active prediction totals drive live interpretation.
