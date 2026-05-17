"""PySide6 dockable GUI frontend for Rain Problem.

The rest of the package remains importable and headless-testable without GUI
optional dependencies.  This module imports PySide6 only when the dockable GUI
is explicitly launched or probed.
"""

from __future__ import annotations

import csv
import json
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Callable, Dict, Optional

from .automation import AUTOMATABLE_TARGETS, WAVEFORMS, channels_to_dicts, default_channel, get_path
from .constants import APP_NAME, QT_STUDIO_FRONTEND, __version__
from .diagnostics import generate_diagnostic_report
from .paths import runtime_dir, screenshots_dir
from .prediction import predict_target_x_at_time, wrapped_interval_segments
from .profiles import autosave_last_session, load_profile, save_profile, user_profiles_dir
from .settings import default_settings, normalize_settings, save_settings
from .shapes import CustomShape, next_shape_id, shapes_to_dicts
from .simulation import RainSimulation
from .statistics import STAT_EXPLANATIONS, export_statistics_csv, explain_statistic

try:  # pragma: no cover - GUI dependency is optional in CI.
    from PySide6.QtCore import QSettings, Qt, QTimer
    from PySide6.QtGui import QAction, QColor, QFont, QGuiApplication, QPainter, QPen
    from PySide6.QtWidgets import (
        QApplication,
        QCheckBox,
        QComboBox,
        QDockWidget,
        QDoubleSpinBox,
        QFileDialog,
        QFormLayout,
        QGridLayout,
        QHBoxLayout,
        QInputDialog,
        QLabel,
        QLineEdit,
        QMainWindow,
        QMessageBox,
        QPushButton,
        QScrollArea,
        QSpinBox,
        QStatusBar,
        QTableWidget,
        QTableWidgetItem,
        QTextEdit,
        QToolBar,
        QVBoxLayout,
        QWidget,
    )
except Exception as exc:  # pragma: no cover - handled by app launcher.
    raise RuntimeError("PySide6 is required for the dockable GUI. Nothing was installed or changed. Use optional_install_user_dependencies.bat or install PySide6 manually if you want dockable GUI mode.") from exc


def _rgb(value: Any, fallback: tuple[int, int, int] = (255, 255, 255)) -> tuple[int, int, int]:
    if isinstance(value, (list, tuple)) and len(value) >= 3:
        return (max(0, min(255, int(value[0]))), max(0, min(255, int(value[1]))), max(0, min(255, int(value[2]))))
    return fallback


def _color(value: Any, fallback: tuple[int, int, int] = (255, 255, 255)) -> QColor:
    r, g, b = _rgb(value, fallback)
    return QColor(r, g, b)


class RainCanvas(QWidget):
    """Central simulation drawing canvas with basic custom-shape editing."""

    def __init__(self, owner: "RainMainWindow", simulation: RainSimulation, settings: dict, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.owner = owner
        self.simulation = simulation
        self.settings = settings
        self.setMinimumSize(320, 240)
        self.setMouseTracking(True)
        self.drawing_polygon = False
        self.pending_polygon: list[tuple[float, float]] = []

    def sizeHint(self):  # type: ignore[no-untyped-def]
        from PySide6.QtCore import QSize
        win = self.settings.get("window", {})
        return QSize(int(win.get("width", 800)), int(win.get("height", 600)))

    def resizeEvent(self, event):  # type: ignore[no-untyped-def]
        self.simulation.resize(max(320, self.width()), max(240, self.height()))
        self.settings["window"]["width"] = self.simulation.state.width
        self.settings["window"]["height"] = self.simulation.state.height
        super().resizeEvent(event)

    def mousePressEvent(self, event):  # type: ignore[no-untyped-def]
        if self.drawing_polygon and event.button() == Qt.MouseButton.LeftButton:
            self.pending_polygon.append((float(event.position().x()), float(event.position().y())))
            self.owner._log(f"Polygon point added: {len(self.pending_polygon)}")
            self.update()
            return
        if self.drawing_polygon and event.button() == Qt.MouseButton.RightButton:
            self.cancel_polygon()
            return
        super().mousePressEvent(event)

    def mouseDoubleClickEvent(self, event):  # type: ignore[no-untyped-def]
        if self.drawing_polygon and event.button() == Qt.MouseButton.LeftButton:
            self.finish_polygon()
            return
        super().mouseDoubleClickEvent(event)

    def start_polygon(self) -> None:
        self.drawing_polygon = True
        self.pending_polygon = []
        self.owner._log("Polygon drawing started. Left-click points; double-click to finish; right-click to cancel.")
        self.update()

    def cancel_polygon(self) -> None:
        self.drawing_polygon = False
        self.pending_polygon = []
        self.owner._log("Polygon drawing canceled.")
        self.update()

    def finish_polygon(self) -> None:
        if len(self.pending_polygon) < 3:
            self.owner._log("Polygon needs at least three points.")
            return
        sid = next_shape_id(self.simulation.state.custom_shapes)
        shape = CustomShape(id=sid, label=f"Polygon {sid.split('_')[-1]}", kind="polygon", points=list(self.pending_polygon), color=[90, 160, 255])
        self.simulation.state.custom_shapes.append(shape)
        self.simulation.sync_shapes_to_settings()
        self.owner.refresh_shape_table()
        self.drawing_polygon = False
        self.pending_polygon = []
        self.owner._log(f"Polygon shape added: {shape.label}")
        self.update()

    def paintEvent(self, event):  # type: ignore[no-untyped-def]
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        state = self.simulation.state
        visuals = self.settings.get("visuals", {})
        painter.fillRect(self.rect(), _color(visuals.get("background_color"), (0, 0, 0)))
        if self.settings.get("education", {}).get("classroom_mode", False) and self.settings.get("education", {}).get("show_grid", False):
            self._draw_grid(painter)
        if visuals.get("show_prediction_overlay", False):
            self._draw_prediction_overlay(painter)
        self._draw_target(painter)
        self._draw_custom_shapes(painter)
        self._draw_pending_polygon(painter)
        self._draw_circles(painter)
        if visuals.get("show_hud", True):
            self._draw_hud(painter)
        if self.settings.get("education", {}).get("classroom_mode", False) and self.settings.get("education", {}).get("show_legend", True):
            self._draw_legend(painter)
        if visuals.get("show_help", False):
            self._draw_help(painter)
        painter.end()

    def _draw_grid(self, painter: QPainter) -> None:
        painter.setPen(QPen(QColor(70, 70, 70), 1))
        step = 50
        for x in range(0, max(1, self.width()), step):
            painter.drawLine(x, 0, x, self.height())
        for y in range(0, max(1, self.height()), step):
            painter.drawLine(0, y, self.width(), y)

    def _draw_target(self, painter: QPainter) -> None:
        state = self.simulation.state
        target = state.target
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(_color(self.settings["visuals"].get("target_color"), (255, 255, 255)))
        for start, end in wrapped_interval_segments(target.x, target.width, state.width):
            painter.drawRect(int(start), int(target.y), max(1, int(end - start)), int(target.height))

    def _draw_custom_shapes(self, painter: QPainter) -> None:
        for shape in self.simulation.state.custom_shapes:
            if not getattr(shape, "active", True):
                continue
            painter.setPen(QPen(_color(getattr(shape, "color", [90, 160, 255]), (90, 160, 255)), 2))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            if shape.kind == "circle":
                r = int(shape.radius * shape.scale)
                painter.drawEllipse(int(shape.x - r), int(shape.y - r), r * 2, r * 2)
            elif shape.kind == "polygon":
                pts = shape.world_points()
                if len(pts) >= 2:
                    for a, b in zip(pts, pts[1:] + pts[:1]):
                        painter.drawLine(int(a[0]), int(a[1]), int(b[0]), int(b[1]))
            else:
                painter.drawRect(int(shape.x), int(shape.y), int(shape.width * shape.scale), int(shape.height * shape.scale))
            painter.drawText(int(shape.x) + 4, int(shape.y) - 4, shape.label)

    def _draw_pending_polygon(self, painter: QPainter) -> None:
        if not self.drawing_polygon:
            return
        painter.setPen(QPen(QColor(255, 220, 90), 2))
        pts = self.pending_polygon
        for x, y in pts:
            painter.drawEllipse(int(x) - 3, int(y) - 3, 6, 6)
        if len(pts) >= 2:
            for a, b in zip(pts, pts[1:]):
                painter.drawLine(int(a[0]), int(a[1]), int(b[0]), int(b[1]))

    def _draw_circles(self, painter: QPainter) -> None:
        visuals = self.settings.get("visuals", {})
        hit_color = _color(visuals.get("predicted_collision_color"), (255, 0, 0))
        safe_color = _color(visuals.get("safe_color"), (0, 255, 0))
        fn_color = _color(visuals.get("false_negative_color"), (255, 180, 0))
        actual_pen = QPen(QColor(255, 255, 255), 1)
        painter.setPen(Qt.PenStyle.NoPen)
        for circle in self.simulation.state.circles:
            painter.setBrush(fn_color if circle.actual_collision and not circle.predicted_collision else (hit_color if circle.predicted_collision else safe_color))
            r = int(circle.radius)
            painter.drawEllipse(int(circle.x - r), int(circle.y - r), r * 2, r * 2)
            if circle.actual_collision:
                painter.setBrush(Qt.BrushStyle.NoBrush)
                painter.setPen(actual_pen)
                painter.drawEllipse(int(circle.x - r - 2), int(circle.y - r - 2), r * 2 + 4, r * 2 + 4)
                painter.setPen(Qt.PenStyle.NoPen)

    def _draw_prediction_overlay(self, painter: QPainter) -> None:
        state = self.simulation.state
        visuals = self.settings.get("visuals", {})
        painter.setPen(QPen(_color(visuals.get("overlay_color"), (120, 120, 120)), 1))
        target = state.target
        for circle in state.circles[:400]:
            if circle.speed_px_s <= 0:
                continue
            impact_t = circle.predicted_impact_time_s
            if impact_t is None:
                impact_t = max(0.0, (target.y - circle.y) / circle.speed_px_s)
            future_x = predict_target_x_at_time(target, impact_t, state.width)
            painter.drawLine(int(circle.x), int(circle.y), int(circle.x), int(target.y + target.height))
            for start, end in wrapped_interval_segments(future_x, target.width, state.width):
                painter.drawRect(int(start), int(target.y), max(1, int(end - start)), int(target.height))

    def _draw_hud(self, painter: QPainter) -> None:
        state = self.simulation.state
        sim = self.simulation.effective_settings.get("simulation", self.settings.get("simulation", {}))
        visuals = self.settings.get("visuals", {})
        painter.setPen(_color(visuals.get("hud_color"), (220, 220, 220)))
        scale = float(self.settings.get("ui", {}).get("ui_scale", 1.0))
        painter.setFont(QFont("Consolas", max(8, int((12 if self.settings.get("education", {}).get("classroom_mode", False) else 10) * scale))))
        status = "PAUSED" if state.paused else "LIVE"
        summary = state.summary()
        active_auto = sum(1 for c in self.simulation.automation_channels if c.enabled)
        lines = [
            f"Rain Problem [{status}] {QT_STUDIO_FRONTEND} frames={state.stats.frames} active={len(state.circles)} spawned={state.stats.spawned}",
            f"hit-rate={summary.get('hit_rate_percent',0):.1f}% actual={state.stats.actual_collisions} active-predicted hit={state.stats.current_predicted_collisions} safe={state.stats.current_predicted_safe} shapes={len(state.custom_shapes)} LFO={active_auto}",
            f"target={float(sim.get('target_speed_px_s',0)):.1f}px/s circle={float(sim.get('circle_speed_px_s',0)):.1f}px/s spawn={sim.get('spawn_attempts_per_frame')}x{float(sim.get('spawn_probability',0)):.2f}",
        ]
        y = 18
        for line in lines:
            painter.drawText(8, y, line)
            y += 18

    def _draw_legend(self, painter: QPainter) -> None:
        painter.setPen(QPen(QColor(230, 230, 230), 1))
        x, y = 8, max(90, self.height() - 90)
        lines = ["Legend: green=safe prediction, red=predicted hit, orange=observed hit after safe prediction", "Blue outlines are custom obstacles. Use Shapes > Draw Polygon to test geometry."]
        for line in lines:
            painter.drawText(x, y, line)
            y += 18

    def _draw_help(self, painter: QPainter) -> None:
        state = self.simulation.state
        visuals = self.settings.get("visuals", {})
        panel_w = min(760, max(260, state.width - 80))
        panel_h = min(430, max(220, state.height - 100))
        x, y = 40, 70
        painter.fillRect(x, y, panel_w, panel_h, _color(visuals.get("help_background_color"), (20, 20, 20)))
        painter.setPen(QPen(_color(visuals.get("hud_color"), (220, 220, 220)), 1))
        painter.drawRect(x, y, panel_w, panel_h)
        lines = [
            "Rain Problem Controls",
            "Space: pause/resume    R: reset    H/F1: help",
            "D: diagnostics         S: screenshot/export PNG",
            "+/-: circle speed      Left/Right: target speed",
            "P: prediction overlay  O: OG/default settings",
            "Automation dock: enable LFOs for target speed, spawn rate, radius, etc.",
            "Shapes dock: draw polygons or add simple shapes and compare hit statistics.",
        ]
        yy = y + 26
        for line in lines:
            painter.drawText(x + 16, yy, line)
            yy += 28


class RainMainWindow(QMainWindow):
    """Main dockable GUI window."""

    def __init__(self, settings: dict, settings_path: Optional[str] = None) -> None:
        super().__init__()
        normalize_settings(settings)
        self.settings = settings
        self.settings_path = settings_path
        self.current_profile_path: Optional[str] = settings_path
        self.qt_settings = QSettings("AISOP", "RainProblem")
        self.simulation = RainSimulation(self.settings)
        self.canvas = RainCanvas(self, self.simulation, self.settings)
        self.setCentralWidget(self.canvas)
        self.last_tick = time.perf_counter()
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._on_timer)
        self.result_labels: Dict[str, QLabel] = {}
        self.stats_labels: Dict[str, QLabel] = {}
        self.log_view: Optional[QTextEdit] = None
        self.automation_channel_combo: Optional[QComboBox] = None
        self.automation_controls: Dict[str, Any] = {}
        self.shape_table: Optional[QTableWidget] = None
        self._build_actions()
        self._build_menus()
        self._build_toolbar()
        self._build_docks()
        self.setStatusBar(QStatusBar(self))
        self._apply_theme(self.settings.get("ui", {}).get("theme", "system"))
        self._restore_qsettings()
        self._log("Rain Problem GUI started.")
        self._restart_timer()

    def _build_actions(self) -> None:
        self.act_new_profile = QAction("New Profile", self); self.act_new_profile.triggered.connect(self.new_profile)
        self.act_open = QAction("Open Profile JSON...", self); self.act_open.triggered.connect(self.open_profile_dialog)
        self.act_save = QAction("Save Profile", self); self.act_save.triggered.connect(self.save_profile_current)
        self.act_save_as = QAction("Save Profile As...", self); self.act_save_as.triggered.connect(self.save_profile_as_dialog)
        self.act_export_csv = QAction("Export Particle CSV...", self); self.act_export_csv.triggered.connect(self.export_csv_dialog)
        self.act_export_stats = QAction("Export Statistics CSV...", self); self.act_export_stats.triggered.connect(self.export_statistics_dialog)
        self.act_export_png = QAction("Export PNG Screenshot...", self); self.act_export_png.triggered.connect(self.export_png_dialog)
        self.act_diagnostics = QAction("Write Diagnostic Report", self); self.act_diagnostics.triggered.connect(self.write_diagnostics)
        self.act_exit = QAction("Exit", self); self.act_exit.triggered.connect(self.close)
        self.act_pause = QAction("Pause/Resume", self); self.act_pause.setShortcut("Space"); self.act_pause.triggered.connect(self.toggle_pause)
        self.act_reset = QAction("Reset", self); self.act_reset.setShortcut("R"); self.act_reset.triggered.connect(self.reset_simulation)
        self.act_step = QAction("Step One Frame", self); self.act_step.triggered.connect(self.step_one_frame)
        self.act_overlay = QAction("Prediction Overlay", self); self.act_overlay.setCheckable(True); self.act_overlay.setChecked(bool(self.settings["visuals"].get("show_prediction_overlay", False))); self.act_overlay.triggered.connect(self.toggle_overlay)
        self.act_help = QAction("Help Overlay", self); self.act_help.setShortcut("H"); self.act_help.setCheckable(True); self.act_help.setChecked(bool(self.settings["visuals"].get("show_help", False))); self.act_help.triggered.connect(self.toggle_help)
        self.act_classroom = QAction("Classroom Mode", self); self.act_classroom.setCheckable(True); self.act_classroom.setChecked(bool(self.settings.get("education", {}).get("classroom_mode", False))); self.act_classroom.triggered.connect(self.toggle_classroom_mode)
        self.act_og = QAction("Reload OG Defaults", self); self.act_og.setShortcut("O"); self.act_og.triggered.connect(self.reload_defaults)
        self.act_restore_layout = QAction("Restore Dock Layout", self); self.act_restore_layout.triggered.connect(self.restore_default_layout)
        self.act_about = QAction("About", self); self.act_about.triggered.connect(self.show_about)

    def _build_menus(self) -> None:
        file_menu = self.menuBar().addMenu("File")
        for action in (self.act_new_profile, self.act_open, self.act_save, self.act_save_as): file_menu.addAction(action)
        file_menu.addSeparator(); file_menu.addAction(self.act_export_csv); file_menu.addAction(self.act_export_stats); file_menu.addAction(self.act_export_png)
        file_menu.addSeparator(); file_menu.addAction(self.act_diagnostics); file_menu.addSeparator(); file_menu.addAction(self.act_exit)
        sim_menu = self.menuBar().addMenu("Simulation")
        for action in (self.act_pause, self.act_reset, self.act_step, self.act_overlay, self.act_help, self.act_classroom, self.act_og): sim_menu.addAction(action)
        self.view_menu = self.menuBar().addMenu("View"); self.view_menu.addAction(self.act_restore_layout)
        settings_menu = self.menuBar().addMenu("Settings")
        theme_menu = settings_menu.addMenu("Theme")
        for theme in ("system", "dark", "light"):
            action = QAction(theme.title(), self); action.triggered.connect(lambda _checked=False, t=theme: self.set_theme(t)); theme_menu.addAction(action)
        scale_menu = settings_menu.addMenu("UI Scale")
        for scale in (0.85, 1.0, 1.15, 1.30, 1.50):
            action = QAction(f"{scale:.2f}x", self); action.triggered.connect(lambda _checked=False, s=scale: self.set_ui_scale(s)); scale_menu.addAction(action)
        autosave = QAction("Autosave Layout", self); autosave.setCheckable(True); autosave.setChecked(bool(self.settings.get("ui", {}).get("autosave_layout", True))); autosave.triggered.connect(lambda checked: self._set_ui_flag("autosave_layout", checked)); settings_menu.addAction(autosave)
        help_menu = self.menuBar().addMenu("Help"); help_menu.addAction(self.act_about)

    def _build_toolbar(self) -> None:
        toolbar = QToolBar("Main", self); toolbar.setMovable(True); self.addToolBar(toolbar)
        for action in (self.act_pause, self.act_reset, self.act_step, self.act_overlay, self.act_classroom, self.act_export_png, self.act_diagnostics): toolbar.addAction(action)

    def _make_dock(self, title: str, widget: QWidget, area: Qt.DockWidgetArea) -> QDockWidget:
        dock = QDockWidget(title, self); dock.setWidget(widget); dock.setObjectName(title.replace(" ", "_").lower())
        dock.setAllowedAreas(Qt.DockWidgetArea.LeftDockWidgetArea | Qt.DockWidgetArea.RightDockWidgetArea | Qt.DockWidgetArea.BottomDockWidgetArea)
        self.addDockWidget(area, dock); self.view_menu.addAction(dock.toggleViewAction()); return dock

    def _build_docks(self) -> None:
        self.inputs_dock = self._make_dock("Inputs", self._build_inputs_panel(), Qt.DockWidgetArea.RightDockWidgetArea)
        self.results_dock = self._make_dock("Results", self._build_results_panel(), Qt.DockWidgetArea.RightDockWidgetArea)
        self.statistics_dock = self._make_dock("Statistics", self._build_statistics_panel(), Qt.DockWidgetArea.RightDockWidgetArea)
        self.automation_dock = self._make_dock("Automation", self._build_automation_panel(), Qt.DockWidgetArea.RightDockWidgetArea)
        self.shapes_dock = self._make_dock("Shapes", self._build_shapes_panel(), Qt.DockWidgetArea.LeftDockWidgetArea)
        self.scenario_dock = self._make_dock("Scenario", self._build_scenario_panel(), Qt.DockWidgetArea.LeftDockWidgetArea)
        self.lesson_dock = self._make_dock("Lesson Notes", self._build_lesson_panel(), Qt.DockWidgetArea.BottomDockWidgetArea)
        self.logs_dock = self._make_dock("Logs", self._build_logs_panel(), Qt.DockWidgetArea.BottomDockWidgetArea)
        self.tabifyDockWidget(self.inputs_dock, self.results_dock); self.tabifyDockWidget(self.results_dock, self.statistics_dock); self.tabifyDockWidget(self.statistics_dock, self.automation_dock)
        self.tabifyDockWidget(self.scenario_dock, self.shapes_dock); self.tabifyDockWidget(self.logs_dock, self.lesson_dock); self.inputs_dock.raise_()

    def _build_inputs_panel(self) -> QWidget:
        content = QWidget(); form = QFormLayout(content); form.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow); sim = self.settings["simulation"]
        self._add_spin(form, "FPS", 1, 240, int(sim["fps"]), lambda v: self._update_sim_value("fps", int(v), restart_timer=True))
        self._add_double(form, "Circle speed px/s", 0, 5000, float(sim["circle_speed_px_s"]), lambda v: self._set_circle_speed(v))
        self._add_double(form, "Target speed px/s", -5000, 5000, float(sim["target_speed_px_s"]), lambda v: self._set_target_speed(v))
        self._add_double(form, "Circle radius", 1, 100, float(sim["circle_radius"]), lambda v: self.simulation.set_circle_radius(v))
        self._add_double(form, "Target width", 1, 2000, float(sim["target_width"]), lambda v: self.simulation.set_target_size(v, self.settings["simulation"]["target_height"]))
        self._add_double(form, "Target height", 1, 2000, float(sim["target_height"]), lambda v: self.simulation.set_target_size(self.settings["simulation"]["target_width"], v))
        self._add_double(form, "Wind px/s", -5000, 5000, float(sim.get("wind_px_s", 0.0)), lambda v: self._update_sim_value("wind_px_s", float(v)))
        self._add_spin(form, "Spawn attempts/frame", 0, 1000, int(sim["spawn_attempts_per_frame"]), lambda v: self.simulation.set_spawn_attempts(v))
        self._add_double(form, "Spawn probability", 0, 1, float(sim["spawn_probability"]), lambda v: self.simulation.set_spawn_probability(v), decimals=3, step=0.025)
        self._add_spin(form, "Max active circles", 1, 200000, int(sim["max_active_circles"]), lambda v: self._update_sim_value("max_active_circles", int(v)))
        mode = QComboBox(); mode.addItems(["continuous_swept_interval", "sampled_custom_shape_prediction", "swept_interval", "top_or_bottom", "og_spawn_snapshot"]); mode.setCurrentText(str(sim.get("prediction_mode", "continuous_swept_interval"))); mode.currentTextChanged.connect(lambda text: self.simulation.set_prediction_mode(text)); form.addRow("Prediction mode", mode)
        actual = QCheckBox("Track actual overlap"); actual.setChecked(bool(sim.get("enable_actual_collision_tracking", False))); actual.toggled.connect(lambda checked: self._update_sim_value("enable_actual_collision_tracking", bool(checked))); form.addRow("Actual collision", actual)
        for key, label in (("show_hud", "Show HUD"), ("show_prediction_overlay", "Show prediction overlay")):
            box = QCheckBox(label); box.setChecked(bool(self.settings["visuals"].get(key, False))); box.toggled.connect(lambda checked, k=key: self._set_visual(k, bool(checked))); form.addRow(label, box)
        return self._scroll_wrap(content)

    def _build_results_panel(self) -> QWidget:
        widget = QWidget(); form = QFormLayout(widget)
        keys = ["frames", "elapsed_time_s", "active_circles", "spawned", "expired", "predicted_collisions", "predicted_safe", "current_predicted_collisions", "current_predicted_safe", "actual_collisions", "false_positive_candidates", "false_negative_candidates", "target_x", "custom_shape_count"]
        for key in keys:
            label = QLabel("0"); self.result_labels[key] = label; form.addRow(key.replace("_", " ").title(), label)
        return self._scroll_wrap(widget)

    def _build_statistics_panel(self) -> QWidget:
        widget = QWidget(); layout = QVBoxLayout(widget); form = QFormLayout()
        for key in ["hit_rate_percent", "prediction_accuracy_percent", "actual_collisions", "actual_misses", "false_positive_candidates", "false_negative_candidates"]:
            label = QLabel("0"); self.stats_labels[key] = label; form.addRow(key.replace("_", " ").title(), label)
        layout.addLayout(form)
        self.shape_stats_table = QTableWidget(0, 4); self.shape_stats_table.setHorizontalHeaderLabels(["Shape", "Hits", "Last hit s", "Contact s"]); layout.addWidget(self.shape_stats_table)
        explain = QPushButton("Explain Hit Rate"); explain.clicked.connect(lambda: QMessageBox.information(self, "Hit Rate", explain_statistic("hit_rate_percent"))); layout.addWidget(explain)
        reset = QPushButton("Reset Statistics"); reset.clicked.connect(self.reset_statistics); layout.addWidget(reset)
        export = QPushButton("Export Statistics CSV"); export.clicked.connect(self.export_statistics_dialog); layout.addWidget(export)
        return widget

    def _build_automation_panel(self) -> QWidget:
        widget = QWidget(); layout = QVBoxLayout(widget)
        enable_all = QCheckBox("Enable all automation"); enable_all.setChecked(bool(self.settings.get("automation", {}).get("enable_all", True))); enable_all.toggled.connect(lambda checked: self.settings.setdefault("automation", {}).__setitem__("enable_all", bool(checked))); layout.addWidget(enable_all)
        row = QHBoxLayout(); self.automation_channel_combo = QComboBox(); self.automation_channel_combo.currentIndexChanged.connect(self._load_selected_automation_channel); row.addWidget(self.automation_channel_combo)
        add = QPushButton("Add"); add.clicked.connect(self.add_automation_channel); row.addWidget(add)
        dup = QPushButton("Duplicate"); dup.clicked.connect(self.duplicate_automation_channel); row.addWidget(dup)
        rem = QPushButton("Remove"); rem.clicked.connect(self.remove_automation_channel); row.addWidget(rem); layout.addLayout(row)
        form = QFormLayout(); self.automation_controls["enabled"] = QCheckBox("Enabled"); self.automation_controls["enabled"].toggled.connect(lambda v: self._update_channel_field("enabled", bool(v))); form.addRow("Channel", self.automation_controls["enabled"])
        self.automation_controls["label"] = QLineEdit(); self.automation_controls["label"].editingFinished.connect(lambda: self._update_channel_field("label", self.automation_controls["label"].text())); form.addRow("Label", self.automation_controls["label"])
        target = QComboBox(); target.addItems(AUTOMATABLE_TARGETS); target.currentTextChanged.connect(lambda v: self._update_channel_field("target_path", v)); self.automation_controls["target_path"] = target; form.addRow("Target variable", target)
        waveform = QComboBox(); waveform.addItems(WAVEFORMS); waveform.currentTextChanged.connect(lambda v: self._update_channel_field("waveform", v)); self.automation_controls["waveform"] = waveform; form.addRow("Waveform", waveform)
        for key, label, lo, hi, step, dec in [("base_value", "Base", -5000, 5000, 10, 3), ("amplitude", "Amplitude", 0, 5000, 5, 3), ("frequency_hz", "Frequency Hz", 0, 20, 0.05, 4), ("phase_deg", "Phase deg", -360, 360, 5, 2), ("duty_cycle", "Duty cycle", 0, 1, 0.05, 3), ("min_value", "Clamp min", -5000, 5000, 10, 3), ("max_value", "Clamp max", -5000, 5000, 10, 3)]:
            box = QDoubleSpinBox(); box.setRange(lo, hi); box.setDecimals(dec); box.setSingleStep(step); box.valueChanged.connect(lambda v, k=key: self._update_channel_field(k, float(v))); self.automation_controls[key] = box; form.addRow(label, box)
        clamp = QCheckBox("Clamp output"); clamp.toggled.connect(lambda v: self._update_channel_field("clamp_enabled", bool(v))); self.automation_controls["clamp_enabled"] = clamp; form.addRow("Clamp", clamp)
        self.current_value_label = QLabel("Current effective value: --"); layout.addLayout(form); layout.addWidget(self.current_value_label); layout.addStretch(1)
        self.refresh_automation_combo(); return self._scroll_wrap(widget)

    def _build_shapes_panel(self) -> QWidget:
        widget = QWidget(); layout = QVBoxLayout(widget); row = QHBoxLayout()
        for text, cb in [("Add Rect", self.add_rectangle_shape), ("Add Circle", self.add_circle_shape), ("Draw Polygon", self.canvas.start_polygon), ("Cancel", self.canvas.cancel_polygon), ("Delete Selected", self.delete_selected_shape)]:
            b = QPushButton(text); b.clicked.connect(cb); row.addWidget(b)
        layout.addLayout(row); self.shape_table = QTableWidget(0, 4); self.shape_table.setHorizontalHeaderLabels(["ID", "Label", "Kind", "Active"]); layout.addWidget(self.shape_table); self.refresh_shape_table(); return widget

    def _build_scenario_panel(self) -> QWidget:
        widget = QWidget(); layout = QVBoxLayout(widget)
        buttons = [("Pause / Resume", self.toggle_pause), ("Reset Simulation", self.reset_simulation), ("Reload Defaults", self.reload_defaults), ("Open Profile", self.open_profile_dialog), ("Save Profile", self.save_profile_current), ("Save Profile As", self.save_profile_as_dialog), ("Export Statistics CSV", self.export_statistics_dialog), ("Export PNG", self.export_png_dialog), ("Diagnostics", self.write_diagnostics)]
        for text, callback in buttons:
            button = QPushButton(text); button.clicked.connect(callback); layout.addWidget(button)
        layout.addStretch(1); return widget

    def _build_lesson_panel(self) -> QWidget:
        self.lesson_view = QTextEdit(); self.lesson_view.setPlainText(str(self.settings.get("education", {}).get("lesson_notes", "")))
        self.lesson_view.textChanged.connect(lambda: self.settings.setdefault("education", {}).__setitem__("lesson_notes", self.lesson_view.toPlainText()))
        return self.lesson_view

    def _build_logs_panel(self) -> QWidget:
        self.log_view = QTextEdit(); self.log_view.setReadOnly(True); self.log_view.setLineWrapMode(QTextEdit.LineWrapMode.NoWrap); return self.log_view

    def _scroll_wrap(self, content: QWidget) -> QWidget:
        scroll = QScrollArea(); scroll.setWidgetResizable(True); scroll.setWidget(content); wrapper = QWidget(); layout = QVBoxLayout(wrapper); layout.addWidget(scroll); return wrapper

    def _add_spin(self, form: QFormLayout, label: str, min_value: int, max_value: int, value: int, callback: Callable[[int], None]) -> QSpinBox:
        box = QSpinBox(); box.setRange(min_value, max_value); box.setValue(value); box.valueChanged.connect(callback); form.addRow(label, box); return box

    def _add_double(self, form: QFormLayout, label: str, min_value: float, max_value: float, value: float, callback: Callable[[float], None], decimals: int = 1, step: float = 10.0) -> QDoubleSpinBox:
        box = QDoubleSpinBox(); box.setRange(min_value, max_value); box.setDecimals(decimals); box.setSingleStep(step); box.setValue(value); box.valueChanged.connect(callback); form.addRow(label, box); return box

    def _restart_timer(self) -> None:
        fps = max(1, int(self.settings["simulation"].get("fps", 60))); self.timer.start(max(1, int(1000 / fps))); self.last_tick = time.perf_counter()

    def _on_timer(self) -> None:
        now = time.perf_counter(); dt = max(0.0, min(0.1, now - self.last_tick)); self.last_tick = now
        self.simulation.step(dt); self.canvas.update(); self._update_results(); self._update_automation_value_label()

    def _update_results(self) -> None:
        summary = self.simulation.state.summary()
        for key, label in self.result_labels.items(): label.setText(str(summary.get(key, "")))
        for key, label in self.stats_labels.items(): label.setText(str(summary.get(key, "")))
        self._update_shape_stats_table(summary)
        self.statusBar().showMessage(f"frames={summary['frames']} active={summary['active_circles']} hit_rate={summary.get('hit_rate_percent',0)}% shapes={summary.get('custom_shape_count',0)}", 1000)

    def _update_shape_stats_table(self, summary: dict) -> None:
        table = getattr(self, "shape_stats_table", None)
        if table is None: return
        per = summary.get("per_shape_stats", {})
        table.setRowCount(len(per) if isinstance(per, dict) else 0)
        for row, (sid, data) in enumerate(per.items() if isinstance(per, dict) else []):
            table.setItem(row, 0, QTableWidgetItem(str(data.get("label", sid))))
            table.setItem(row, 1, QTableWidgetItem(str(data.get("actual_hits", 0))))
            table.setItem(row, 2, QTableWidgetItem(str(data.get("last_hit_time_s", ""))))
            table.setItem(row, 3, QTableWidgetItem(f"{float(data.get('cumulative_contact_time_s',0.0)):.2f}"))

    def _set_circle_speed(self, value: float) -> None: self.simulation.set_circle_speed(value)
    def _set_target_speed(self, value: float) -> None: self.simulation.set_target_speed(value)
    def _update_sim_value(self, key: str, value: Any, restart_timer: bool = False) -> None:
        self.settings["simulation"][key] = value
        if restart_timer: self._restart_timer()
    def _set_visual(self, key: str, value: Any) -> None:
        self.settings["visuals"][key] = value
        if key == "show_prediction_overlay": self.act_overlay.setChecked(bool(value))
        self.canvas.update()
    def _set_ui_flag(self, key: str, value: Any) -> None: self.settings.setdefault("ui", {})[key] = value

    def toggle_pause(self) -> None: self.simulation.state.paused = not self.simulation.state.paused; self._log("Paused." if self.simulation.state.paused else "Resumed.")
    def reset_simulation(self) -> None: self.simulation.reset(); self.refresh_shape_table(); self._log("Simulation reset.")
    def step_one_frame(self) -> None: self.simulation.step(1.0 / max(1, int(self.settings["simulation"].get("fps", 60)))); self.canvas.update(); self._update_results()
    def reset_statistics(self) -> None:
        from .model import SimulationStats
        self.simulation.state.stats = SimulationStats(elapsed_time_s=self.simulation.time_s)
        self.simulation._ensure_shape_stats(self.simulation.state); self._update_results(); self._log("Statistics reset.")
    def toggle_overlay(self, checked: bool) -> None: self._set_visual("show_prediction_overlay", bool(checked))
    def toggle_help(self, checked: bool) -> None: self._set_visual("show_help", bool(checked))
    def toggle_classroom_mode(self, checked: bool) -> None:
        self.settings.setdefault("education", {})["classroom_mode"] = bool(checked); self.settings.setdefault("education", {})["show_grid"] = bool(checked); self.settings.setdefault("ui", {})["classroom_mode"] = bool(checked); self.canvas.update(); self._log("Classroom mode " + ("enabled." if checked else "disabled."))

    def reload_defaults(self) -> None:
        self.settings.clear(); self.settings.update(default_settings()); normalize_settings(self.settings); self.current_profile_path = None; self._replace_simulation(); self._log("Defaults reloaded.")
    def new_profile(self) -> None: self.reload_defaults(); self.settings["profile_name"] = "new_profile"; self._log("New profile started.")
    def _replace_simulation(self) -> None:
        self.simulation = RainSimulation(self.settings); self.canvas.simulation = self.simulation; self.canvas.settings = self.settings; self._restart_timer(); self.refresh_automation_combo(); self.refresh_shape_table(); self._update_results(); self.canvas.update()

    def open_profile_dialog(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, "Open Profile JSON", str(user_profiles_dir()), "JSON files (*.json);;All files (*)")
        if not path: return
        try:
            loaded = load_profile(path); self.settings.clear(); self.settings.update(loaded); normalize_settings(self.settings); self.current_profile_path = path; self.settings_path = path; self._replace_simulation(); self._log(f"Loaded profile: {path}")
        except Exception as exc: QMessageBox.critical(self, "Open Profile Failed", str(exc))
    def save_profile_current(self) -> None:
        if not self.current_profile_path: self.save_profile_as_dialog(); return
        try: self._sync_runtime_lists(); save_profile(self.settings, self.current_profile_path, name=str(self.settings.get("profile_name", "rain_profile"))); self._log(f"Saved profile: {self.current_profile_path}")
        except Exception as exc: QMessageBox.critical(self, "Save Profile Failed", str(exc))
    def save_profile_as_dialog(self) -> None:
        default = user_profiles_dir() / f"{self.settings.get('profile_name','rain_profile')}.profile.json"
        path, _ = QFileDialog.getSaveFileName(self, "Save Profile JSON", str(default), "JSON files (*.json);;All files (*)")
        if not path: return
        self.current_profile_path = path; self.settings_path = path; self.save_profile_current()
    def save_settings_current(self) -> None: self.save_profile_current()
    def save_settings_as_dialog(self) -> None: self.save_profile_as_dialog()

    def _sync_runtime_lists(self) -> None:
        self.settings.setdefault("automation", {})["channels"] = channels_to_dicts(self.simulation.automation_channels)
        self.settings["custom_shapes"] = shapes_to_dicts(self.simulation.state.custom_shapes)

    def add_automation_channel(self) -> None:
        target = "simulation.target_speed_px_s"; base = float(get_path(self.settings, target, 180.0)); ch = default_channel(target, len(self.simulation.automation_channels) + 1, base); self.simulation.automation_channels.append(ch); self._sync_runtime_lists(); self.refresh_automation_combo(select=len(self.simulation.automation_channels)-1); self._log(f"Automation channel added: {ch.label}")
    def duplicate_automation_channel(self) -> None:
        idx = self._selected_channel_index();
        if idx is None: return
        data = self.simulation.automation_channels[idx].to_dict(); data["id"] = f"auto_{len(self.simulation.automation_channels)+1}"; data["label"] = data["label"] + " Copy"; from .automation import AutomationChannel; self.simulation.automation_channels.append(AutomationChannel.from_dict(data)); self._sync_runtime_lists(); self.refresh_automation_combo(select=len(self.simulation.automation_channels)-1)
    def remove_automation_channel(self) -> None:
        idx = self._selected_channel_index();
        if idx is None: return
        removed = self.simulation.automation_channels.pop(idx); self._sync_runtime_lists(); self.refresh_automation_combo(); self._log(f"Automation channel removed: {removed.label}")
    def _selected_channel_index(self) -> Optional[int]:
        if self.automation_channel_combo is None: return None
        idx = self.automation_channel_combo.currentIndex(); return idx if 0 <= idx < len(self.simulation.automation_channels) else None
    def refresh_automation_combo(self, select: int = 0) -> None:
        if self.automation_channel_combo is None: return
        self.automation_channel_combo.blockSignals(True); self.automation_channel_combo.clear()
        for ch in self.simulation.automation_channels: self.automation_channel_combo.addItem(ch.label, ch.id)
        if self.simulation.automation_channels: self.automation_channel_combo.setCurrentIndex(max(0, min(select, len(self.simulation.automation_channels)-1)))
        self.automation_channel_combo.blockSignals(False); self._load_selected_automation_channel()
    def _load_selected_automation_channel(self) -> None:
        idx = self._selected_channel_index()
        for w in self.automation_controls.values(): w.blockSignals(True)
        if idx is not None:
            ch = self.simulation.automation_channels[idx]
            self.automation_controls["enabled"].setChecked(ch.enabled); self.automation_controls["label"].setText(ch.label); self.automation_controls["target_path"].setCurrentText(ch.target_path); self.automation_controls["waveform"].setCurrentText(ch.waveform)
            for key in ("base_value", "amplitude", "frequency_hz", "phase_deg", "duty_cycle", "min_value", "max_value"):
                val = getattr(ch, key); self.automation_controls[key].setValue(float(0.0 if val is None else val))
            self.automation_controls["clamp_enabled"].setChecked(ch.clamp_enabled)
        for w in self.automation_controls.values(): w.blockSignals(False)
        self._update_automation_value_label()
    def _update_channel_field(self, key: str, value: Any) -> None:
        idx = self._selected_channel_index()
        if idx is None: return
        setattr(self.simulation.automation_channels[idx], key, value); self._sync_runtime_lists()
        if key == "label": self.refresh_automation_combo(select=idx)
    def _update_automation_value_label(self) -> None:
        idx = self._selected_channel_index()
        if idx is None or not hasattr(self, "current_value_label"): return
        ch = self.simulation.automation_channels[idx]; self.current_value_label.setText(f"Current effective value: {ch.value_at(self.simulation.time_s):.3f}")

    def add_rectangle_shape(self) -> None:
        sid = next_shape_id(self.simulation.state.custom_shapes); shape = CustomShape(id=sid, label=f"Rectangle {sid.split('_')[-1]}", kind="rectangle", x=self.canvas.width()/2-40, y=self.canvas.height()/2, width=100, height=70); self.simulation.state.custom_shapes.append(shape); self.simulation.sync_shapes_to_settings(); self.refresh_shape_table(); self.canvas.update(); self._log(f"Rectangle added: {shape.label}")
    def add_circle_shape(self) -> None:
        sid = next_shape_id(self.simulation.state.custom_shapes); shape = CustomShape(id=sid, label=f"Circle {sid.split('_')[-1]}", kind="circle", x=self.canvas.width()/2, y=self.canvas.height()/2, radius=45); self.simulation.state.custom_shapes.append(shape); self.simulation.sync_shapes_to_settings(); self.refresh_shape_table(); self.canvas.update(); self._log(f"Circle added: {shape.label}")
    def delete_selected_shape(self) -> None:
        if self.shape_table is None: return
        row = self.shape_table.currentRow();
        if row < 0: return
        sid = self.shape_table.item(row, 0).text(); self.simulation.state.custom_shapes = [s for s in self.simulation.state.custom_shapes if s.id != sid]; self.simulation.sync_shapes_to_settings(); self.refresh_shape_table(); self.canvas.update(); self._log(f"Shape deleted: {sid}")
    def refresh_shape_table(self) -> None:
        if self.shape_table is None: return
        shapes = self.simulation.state.custom_shapes; self.shape_table.setRowCount(len(shapes))
        for r, shape in enumerate(shapes):
            for c, value in enumerate([shape.id, shape.label, shape.kind, "yes" if shape.active else "no"]): self.shape_table.setItem(r, c, QTableWidgetItem(str(value)))

    def export_csv_dialog(self) -> None:
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S"); default_path = runtime_dir() / "exports" / f"rain_snapshot_{stamp}.csv"; path, _ = QFileDialog.getSaveFileName(self, "Export Particle CSV", str(default_path), "CSV files (*.csv);;All files (*)")
        if path: self.export_csv(Path(path))
    def export_csv(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True); state = self.simulation.state
        with path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f); writer.writerow(["frame", state.stats.frames]); writer.writerow(["target_x", state.target.x]); writer.writerow([]); writer.writerow(["x", "y", "radius", "speed_px_s", "predicted_collision", "prediction_reason", "predicted_impact_time_s", "actual_collision", "hit_shape_ids"])
            for c in state.circles: writer.writerow([c.x, c.y, c.radius, c.speed_px_s, c.predicted_collision, c.prediction_reason, c.predicted_impact_time_s, c.actual_collision, ";".join(sorted(c.hit_shape_ids))])
        self._log(f"CSV exported: {path}")
    def export_statistics_dialog(self) -> None:
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S"); default_path = runtime_dir() / "exports" / f"rain_statistics_{stamp}.csv"; path, _ = QFileDialog.getSaveFileName(self, "Export Statistics CSV", str(default_path), "CSV files (*.csv);;All files (*)")
        if path: export_statistics_csv(path, self.simulation.state.summary()); self._log(f"Statistics CSV exported: {path}")
    def export_png_dialog(self) -> None:
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S"); default_path = screenshots_dir() / f"rain_problem_{stamp}.png"; path, _ = QFileDialog.getSaveFileName(self, "Export PNG Screenshot", str(default_path), "PNG files (*.png);;All files (*)")
        if path: self.export_png(Path(path))
    def export_png(self, path: Path) -> None: path.parent.mkdir(parents=True, exist_ok=True); self.canvas.grab().save(str(path), "PNG"); self._log(f"PNG exported: {path}")
    def write_diagnostics(self) -> None: path = generate_diagnostic_report(self.settings_path); self._log(f"Diagnostic report written: {path}"); QMessageBox.information(self, "Diagnostics", f"Diagnostic report written:\n{path}")
    def set_theme(self, theme: str) -> None: self.settings.setdefault("ui", {})["theme"] = theme; self._apply_theme(theme); self._log(f"Theme set to {theme}.")
    def _apply_theme(self, theme: str) -> None:
        if theme == "dark": self.setStyleSheet("""QMainWindow, QWidget { background: #202124; color: #f1f3f4; } QDockWidget::title { background: #303134; padding: 4px; } QLineEdit, QTextEdit, QSpinBox, QDoubleSpinBox, QComboBox, QTableWidget { background: #111; color: #f1f3f4; border: 1px solid #5f6368; } QPushButton { background: #303134; color: #f1f3f4; border: 1px solid #5f6368; padding: 5px; }""")
        else: self.setStyleSheet("")
    def set_ui_scale(self, scale: float) -> None: self.settings.setdefault("ui", {})["ui_scale"] = float(scale); font = self.font(); font.setPointSizeF(max(7.0, 9.0 * float(scale))); self.setFont(font); self.canvas.update(); self._log(f"UI scale set to {scale:.2f}x.")
    def restore_default_layout(self) -> None:
        for dock, area in [(self.inputs_dock, Qt.DockWidgetArea.RightDockWidgetArea), (self.results_dock, Qt.DockWidgetArea.RightDockWidgetArea), (self.statistics_dock, Qt.DockWidgetArea.RightDockWidgetArea), (self.automation_dock, Qt.DockWidgetArea.RightDockWidgetArea), (self.shapes_dock, Qt.DockWidgetArea.LeftDockWidgetArea), (self.scenario_dock, Qt.DockWidgetArea.LeftDockWidgetArea), (self.logs_dock, Qt.DockWidgetArea.BottomDockWidgetArea), (self.lesson_dock, Qt.DockWidgetArea.BottomDockWidgetArea)]: self.addDockWidget(area, dock); dock.show()
        self.resize(1250, 820); self._log("Dock layout restored.")
    def show_about(self) -> None: QMessageBox.about(self, "About Rain Problem", f"{APP_NAME} {__version__}\n\nDockable collision-prediction and classroom simulation lab formalized from the OG Pygame prototype.")
    def _restore_qsettings(self) -> None:
        self.resize(int(self.settings["window"].get("width", 1150)), int(self.settings["window"].get("height", 780)))
        if self.settings.get("ui", {}).get("autosave_layout", True):
            geometry = self.qt_settings.value("geometry"); state = self.qt_settings.value("windowState")
            if geometry is not None: self.restoreGeometry(geometry)
            if state is not None: self.restoreState(state)
    def closeEvent(self, event):  # type: ignore[no-untyped-def]
        self._sync_runtime_lists()
        if self.settings.get("ui", {}).get("autosave_layout", True): self.qt_settings.setValue("geometry", self.saveGeometry()); self.qt_settings.setValue("windowState", self.saveState()); self.qt_settings.setValue("theme", self.settings.get("ui", {}).get("theme", "system")); self.qt_settings.setValue("ui_scale", self.settings.get("ui", {}).get("ui_scale", 1.0))
        if self.settings.get("ui", {}).get("restore_last_session", True): autosave_last_session(self.settings)
        if self.settings.get("runtime", {}).get("autosave_settings", False): save_settings(self.settings, runtime_dir() / "settings" / "autosave_settings.json")
        self._log("GUI closing."); super().closeEvent(event)
    def keyPressEvent(self, event):  # type: ignore[no-untyped-def]
        key = event.key()
        if key == Qt.Key.Key_Escape: self.close()
        elif key == Qt.Key.Key_Space: self.toggle_pause()
        elif key == Qt.Key.Key_R: self.reset_simulation()
        elif key in (Qt.Key.Key_H, Qt.Key.Key_F1): self.settings["visuals"]["show_help"] = not self.settings["visuals"].get("show_help", False); self.act_help.setChecked(bool(self.settings["visuals"]["show_help"])); self.canvas.update()
        elif key == Qt.Key.Key_D: self.write_diagnostics()
        elif key == Qt.Key.Key_S: self.export_png(screenshots_dir() / f"rain_problem_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png")
        elif key == Qt.Key.Key_P: self.settings["visuals"]["show_prediction_overlay"] = not self.settings["visuals"].get("show_prediction_overlay", False); self.act_overlay.setChecked(bool(self.settings["visuals"]["show_prediction_overlay"])); self.canvas.update()
        elif key == Qt.Key.Key_O: self.reload_defaults()
        elif key == Qt.Key.Key_Plus or key == Qt.Key.Key_Equal: self._set_circle_speed(float(self.settings["simulation"]["circle_speed_px_s"]) + 30.0)
        elif key == Qt.Key.Key_Minus: self._set_circle_speed(float(self.settings["simulation"]["circle_speed_px_s"]) - 30.0)
        elif key == Qt.Key.Key_Left: self._set_target_speed(float(self.settings["simulation"]["target_speed_px_s"]) - 30.0)
        elif key == Qt.Key.Key_Right: self._set_target_speed(float(self.settings["simulation"]["target_speed_px_s"]) + 30.0)
        elif key == Qt.Key.Key_BracketLeft: self.simulation.set_spawn_attempts(int(self.settings["simulation"]["spawn_attempts_per_frame"]) - 1)
        elif key == Qt.Key.Key_BracketRight: self.simulation.set_spawn_attempts(int(self.settings["simulation"]["spawn_attempts_per_frame"]) + 1)
        else: super().keyPressEvent(event)
    def _log(self, message: str) -> None:
        line = f"{datetime.now().strftime('%H:%M:%S')}  {message}"
        if self.log_view is not None: self.log_view.append(line)
        print(line)


def run_qt_app(settings: dict, settings_path: Optional[str] = None) -> int:
    """Run the dockable PySide6 GUI."""
    try: QApplication.setHighDpiScaleFactorRoundingPolicy(Qt.HighDpiScaleFactorRoundingPolicy.PassThrough)
    except Exception: pass
    app = QApplication.instance() or QApplication(sys.argv[:1])
    app.setApplicationName(APP_NAME); app.setOrganizationName("AISOP")
    window = RainMainWindow(settings, settings_path=settings_path); window.show()
    return int(app.exec())
