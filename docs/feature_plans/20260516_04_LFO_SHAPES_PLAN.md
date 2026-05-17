# R05 LFO and Custom Shapes Feature Plan

R05 adds LFO automation, profile persistence, statistics, classroom mode, and custom obstacle shapes.

## Design constraints

- Automation produces effective runtime settings without mutating saved base settings.
- Profiles store settings, automation, shapes, and education options, not transient active drops.
- Custom polygon collisions use an explainable center-inside/edge-distance method.
- Main launchers remain inspection/launch only.
