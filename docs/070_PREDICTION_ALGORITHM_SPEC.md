# Prediction Algorithm Spec

## Modes

- `og_spawn_snapshot`: historical behavior retained for comparison.
- `top_or_bottom`: endpoint-only legacy predictor.
- `swept_interval`: relative-motion swept overlap predictor.
- `continuous_swept_interval`: default visible-state predictor, refreshed for active drops each frame.

## R05 correction

A drop should be red when the moving rectangle's swept front face will enter the drop path during the interval where vertical overlap is possible. Active drops are re-evaluated continuously so visual color is synchronized with the target state currently displayed.
