# Decision Log

## DEC-RP-20260516-004 No Automatic Dependency Installation

Main launchers and diagnostics must not download dependencies, install packages, upgrade pip, create virtual environments, or activate virtual environments. Optional install scripts may exist, but they must be clearly named and deliberately run by the user.

Rationale: the package is intended to support local zip handoff as well as GitHub development. Automatic environment modification creates avoidable friction and can fail in path-sensitive dependency installs.

## DEC-RP-20260516-005 Continuous Visible-State Prediction

The default prediction mode is `continuous_swept_interval`. Prediction state is refreshed after target motion so colors match the rectangle position that is actually visible on screen.
