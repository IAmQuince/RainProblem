# Risk Register

| Risk | Impact | Mitigation |
|---|---|---|
| Main launcher modifies Python unexpectedly | User trust and environment stability risk | Launcher-policy audit; optional install scripts only |
| PySide6 is large and path-sensitive | GUI install friction | Make PySide6 optional; keep Pygame/headless modes |
| Green drops remain misclassified near moving front face | Visual correctness problem | Continuous swept prediction and visible-state refresh tests |
| GUI polish expands sprint scope | Delays stabilization | R05 focuses on policy and correctness first |
| Double-nested extraction creates long paths | Windows path issues | Diagnostics report package nesting and max path length |
