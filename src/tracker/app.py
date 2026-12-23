"""Flet UI for the offline-first Step & GPS Tracker Android app.

All sensor data, sessions and exports stay on the device:
* steps: ``UserAccelerometer`` peak detection with cooldown
* position: ``flet-geolocator`` periodic sampling
* storage: app documents directory (``tracker_sessions/*.json|.csv``)
"""

from __future__ import annotations

import asyncio
import contextlib
import json
import math
import time
from datetime import datetime
from pathlib import Path

import flet as ft
import flet_geolocator as fg

from .foreground import ForegroundService
from .logic import (
    DEFAULT_GOAL_STEPS,
    DEFAULT_MAX_ACCURACY_M,
    DEFAULT_SAMPLE_INTERVAL_SEC,
    DEFAULT_STEP_THRESHOLD,
    StepDetector,
    estimate_calories,
    format_coord_pair,
    format_coordinates,
    format_duration,
    format_pace,
    goal_percent,
    haversine_km,
    ring_progress,
)
from .models import SessionSnapshot, TrackPoint
from .storage import SessionStore, load_settings, save_settings

# Palette from the HTML mockup (dark Material 3).
BG = "#0b0f14"
HEADER_BG = "#0e141b"
CARD = "#131a22"
CARD_ELEVATED = "#1a232e"
BORDER = "#1e293b"
TRACK = "#1f2a37"
TEXT = "#f1f5f9"
MUTED = "#94a3b8"
DIM = "#64748b"
GREEN = "#10b981"
CYAN = "#06b6d4"
AMBER = "#f59e0b"
ORANGE = "#fb923c"
ROSE = "#f43f5e"

TABS = ["tracker", "history", "statistics", "settings"]

INTERVAL_OPTIONS: list[tuple[int, str]] = [
    (2, "Every 2 seconds (Fast)"),
    (5, "Every 5 seconds (Recommended)"),
    (10, "Every 10 seconds (Battery Saver)"),
    (15, "Every 15 seconds"),
    (30, "Every 30 seconds"),
]

CHART_WIDTH = 284
CHART_HEIGHT = 140


def _clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def _card(
    content: ft.Control,
    padding: int = 14,
    border_color: str = BORDER,
    **kwargs: object,
) -> ft.Container:
    return ft.Container(
        bgcolor=CARD,
        border=ft.Border.all(1, border_color),
        border_radius=18,
        padding=padding,
        content=content,
        **kwargs,
    )


def _button_style(bg: str, fg: str, radius: int = 14) -> ft.ButtonStyle:
    return ft.ButtonStyle(
        bgcolor={
            ft.ControlState.DEFAULT: bg,
            ft.ControlState.DISABLED: ft.Colors.with_opacity(0.35, bg),
        },
        color={
            ft.ControlState.DEFAULT: fg,
            ft.ControlState.DISABLED: ft.Colors.with_opacity(0.5, fg),
        },
        shape=ft.RoundedRectangleBorder(radius=radius),
        padding=ft.Padding.symmetric(vertical=13, horizontal=8),
        elevation=0,
    )


def _small_link_style(color: str = GREEN) -> ft.ButtonStyle:
    return ft.ButtonStyle(
        color=color,
        padding=ft.Padding.symmetric(horizontal=8, vertical=6),
        shape=ft.RoundedRectangleBorder(radius=10),
    )


class StepCounterApp:
    """Owns UI controls, sensor services and the recording state machine."""

    def __init__(
        self,
        page: ft.Page,
        store: SessionStore,
        settings: dict,
    ) -> None:
        self.page = page
        self.store = store

        # Settings (persisted locally in settings.json next to the sessions).
        self.threshold = _clamp(
            self._safe_float(settings.get("threshold"), DEFAULT_STEP_THRESHOLD),
            0.8,
            3.2,
        )
        allowed_intervals = [value for value, _ in INTERVAL_OPTIONS]
        raw_interval = self._safe_float(
            settings.get("interval_sec"), DEFAULT_SAMPLE_INTERVAL_SEC
        )
        self.interval_sec = (
            raw_interval if raw_interval in allowed_intervals else 5.0
        )
        self.goal = int(
            _clamp(
                self._safe_float(settings.get("goal"), DEFAULT_GOAL_STEPS),
                2000,
                25000,
            )
        )
        self.goal = int(round(self.goal / 500) * 500)

        # Recording state.
        self.status = "idle"  # idle | recording | paused
        self.steps = 0
        self.distance_km = 0.0
        self.duration_sec = 0
        self.session_id = ""
        self.created_at = ""
        self.points: list[TrackPoint] = []
        self.last_logged_steps = 0
        self.last_valid_gps: tuple[float, float] | None = None
        self.started_monotonic = 0.0
        self.paused_started = 0.0
        self.paused_total = 0.0
        self.loop_task: asyncio.Task | None = None
        self.ticker_task: asyncio.Task | None = None
        self.detector = StepDetector(threshold=self.threshold)

        # UI state.
        self.active_tab = "tracker"
        self.selected_json_sid: str | None = None
        self._history_sessions: list[SessionSnapshot] = []
        self._last_sensor_error = ""

        # Hardware services (kept alive in page.services).
        self.geolocator = fg.Geolocator()
        self.wakelock = ft.Wakelock()
        self.foreground = ForegroundService()
        self.clipboard = ft.Clipboard()
        self.user_accel = ft.UserAccelerometer(
            interval=ft.Duration(milliseconds=100),
            enabled=False,
            on_reading=self._on_accel_reading,
            on_error=self._on_sensor_error,
        )

        self._build_ui()
        self.page.services.extend(
            [self.geolocator, self.wakelock, self.user_accel, self.clipboard]
        )

        # Initial data render before attaching the root view.
        self._refresh_picker()
        self._refresh_history()
        self._refresh_statistics()
        self._update_metrics_ui()
        self._update_status_ui()

        self.page.add(ft.SafeArea(expand=True, content=self.root))

    # ------------------------------------------------------------------
    # Factory: resolve local app storage then create the UI
    # ------------------------------------------------------------------
    @classmethod
    async def create(cls, page: ft.Page) -> "StepCounterApp":
        page.title = "Step & GPS Tracker"
        page.theme_mode = ft.ThemeMode.DARK
        page.bgcolor = BG
        page.padding = 0
        page.spacing = 0
        page.theme = ft.Theme(
            color_scheme=ft.ColorScheme(
                primary=GREEN,
                on_primary=BG,
                secondary=CYAN,
                on_secondary=BG,
                surface=BG,
                on_surface=TEXT,
                on_surface_variant=MUTED,
                surface_container=CARD,
                outline=BORDER,
                error=ROSE,
                on_error="#ffffff",
            )
        )

        paths = ft.StoragePaths()
        page.services.append(paths)
        storage_root: Path | None = None
        try:
            docs = await paths.get_application_documents_directory()
            if docs:
                storage_root = Path(docs)
        except Exception:
            storage_root = None
        if storage_root is None:
            # Desktop/web development fallback; Android uses the app's
            # private documents directory resolved above.
            storage_root = Path.cwd() / "tracker_data"

        store = SessionStore(storage_root)
        settings = load_settings(store.root)
        return cls(page, store, settings)

    @staticmethod
    def _safe_float(value: object, default: float) -> float:
        try:
            return float(value)  # type: ignore[arg-type]
        except (TypeError, ValueError):
            return default

    # ------------------------------------------------------------------
    # UI construction
    # ------------------------------------------------------------------
    def _build_ui(self) -> None:
        self.status_dot = ft.Container(
            width=8, height=8, border_radius=4, bgcolor=DIM
        )
        self.status_label = ft.Text(
            "IDLE", size=10, weight=ft.FontWeight.W_600, color=MUTED
        )

        header = ft.Container(
            bgcolor=HEADER_BG,
            padding=ft.Padding.only(left=16, right=10, top=10, bottom=10),
            content=ft.Row(
                spacing=10,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Container(
                        width=40,
                        height=40,
                        border_radius=12,
                        bgcolor=ft.Colors.with_opacity(0.15, GREEN),
                        alignment=ft.Alignment.CENTER,
                        content=ft.Icon(
                            ft.Icons.DIRECTIONS_WALK, color=GREEN, size=22
                        ),
                    ),
                    ft.Column(
                        spacing=2,
                        expand=True,
                        controls=[
                            ft.Text(
                                "Step & GPS Tracker",
                                size=16,
                                weight=ft.FontWeight.BOLD,
                                color=TEXT,
                            ),
                            ft.Row(
                                spacing=6,
                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                controls=[self.status_dot, self.status_label],
                            ),
                        ],
                    ),
                    ft.IconButton(
                        icon=ft.Icons.SETTINGS,
                        icon_color="#cbd5e1",
                        bgcolor=CARD_ELEVATED,
                        icon_size=18,
                        tooltip="Open Settings",
                        on_click=lambda e: self._quick_settings(),
                        style=ft.ButtonStyle(
                            shape=ft.RoundedRectangleBorder(radius=12)
                        ),
                    ),
                ],
            ),
        )

        self.toast_text = ft.Text("", size=12, color="#a7f3d0", expand=True)
        self.toast_banner = ft.Container(
            visible=False,
            margin=ft.Padding.only(left=14, right=14, top=8, bottom=0),
            padding=ft.Padding.symmetric(horizontal=12, vertical=6),
            bgcolor=ft.Colors.with_opacity(0.14, GREEN),
            border=ft.Border.all(1, GREEN),
            border_radius=12,
            content=ft.Row(
                spacing=6,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    self.toast_text,
                    ft.IconButton(
                        icon=ft.Icons.CLOSE,
                        icon_color="#a7f3d0",
                        icon_size=14,
                        tooltip="Dismiss",
                        on_click=self._hide_toast,
                        style=ft.ButtonStyle(
                            padding=ft.Padding.all(4),
                            shape=ft.RoundedRectangleBorder(radius=10),
                        ),
                    ),
                ],
            ),
        )

        self.views: dict[str, ft.Column] = {
            "tracker": self._build_tracker_view(),
            "history": self._build_history_view(),
            "statistics": self._build_statistics_view(),
            "settings": self._build_settings_view(),
        }

        self.content_host = ft.Container(
            expand=True, content=self.views[self.active_tab]
        )

        self.nav_bar = ft.NavigationBar(
            selected_index=0,
            bgcolor=HEADER_BG,
            indicator_color=ft.Colors.with_opacity(0.18, GREEN),
            label_behavior=ft.NavigationBarLabelBehavior.ALWAYS_SHOW,
            height=70,
            elevation=0,
            on_change=self._on_nav_change,
            destinations=[
                ft.NavigationBarDestination(
                    icon=ft.Icons.DIRECTIONS_WALK, label="Tracker"
                ),
                ft.NavigationBarDestination(
                    icon=ft.Icons.HISTORY, label="History"
                ),
                ft.NavigationBarDestination(
                    icon=ft.Icons.BAR_CHART, label="Statistics"
                ),
                ft.NavigationBarDestination(
                    icon=ft.Icons.SETTINGS, label="Settings"
                ),
            ],
        )

        self.root = ft.Column(
            expand=True,
            spacing=0,
            controls=[
                header,
                self.toast_banner,
                self.content_host,
                self.nav_bar,
            ],
        )

    def _build_tracker_view(self) -> ft.Column:
        # Step progress ring card.
        self.ring = ft.ProgressRing(
            value=0.0,
            width=176,
            height=176,
            stroke_width=11,
            color=GREEN,
            bgcolor=TRACK,
        )
        self.ring_steps = ft.Text(
            "0", size=34, weight=ft.FontWeight.BOLD, color=TEXT
        )
        self.ring_goal = ft.Text(
            f"Goal: {self.goal:,} · 0%",
            size=11,
            weight=ft.FontWeight.W_500,
            color=GREEN,
        )
        ring_center = ft.Container(
            width=176,
            height=176,
            alignment=ft.Alignment.CENTER,
            content=ft.Column(
                spacing=1,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                alignment=ft.MainAxisAlignment.CENTER,
                controls=[
                    self.ring_steps,
                    ft.Text(
                        "STEPS",
                        size=10,
                        weight=ft.FontWeight.W_600,
                        color=MUTED,
                    ),
                    self.ring_goal,
                ],
            ),
        )
        ring_card = _card(
            padding=18,
            content=ft.Row(
                alignment=ft.MainAxisAlignment.CENTER,
                controls=[
                    ft.Stack(
                        width=176,
                        height=176,
                        alignment=ft.Alignment.CENTER,
                        controls=[self.ring, ring_center],
                    )
                ],
            ),
        )

        # 2x2 summary cards.
        distance_card, self.distance_text = self._metric_card(
            "Distance", ft.Icons.NORTH_EAST, GREEN, "0.00 km"
        )
        duration_card, self.duration_text = self._metric_card(
            "Duration", ft.Icons.TIMER, CYAN, "00:00:00"
        )
        pace_card, self.pace_text = self._metric_card(
            "Avg. Pace", ft.Icons.SPEED, AMBER, "--:-- min/km"
        )
        calories_card, self.calories_text = self._metric_card(
            "Calories",
            ft.Icons.LOCAL_FIRE_DEPARTMENT,
            ORANGE,
            "0 kcal",
        )

        gps_dot = ft.Container(
            width=8, height=8, border_radius=4, bgcolor=GREEN
        )
        self.gps_acc_text = ft.Text("Accuracy: ±-- m", size=11, color=MUTED)
        self.gps_coords_text = ft.Text(
            "Lat: -- · Lon: --",
            size=14,
            weight=ft.FontWeight.W_600,
            color=TEXT,
        )
        self.gps_alt_text = ft.Text("Altitude: -- m", size=11, color=MUTED)
        self.gps_interval_text = ft.Text(
            f"Interval: Every {int(round(self.interval_sec))}s",
            size=11,
            color=MUTED,
        )
        gps_card = _card(
            content=ft.Column(
                spacing=6,
                controls=[
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            ft.Row(
                                spacing=6,
                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                controls=[
                                    gps_dot,
                                    ft.Text(
                                        "GPS TELEMETRY",
                                        size=11,
                                        weight=ft.FontWeight.BOLD,
                                        color=GREEN,
                                    ),
                                ],
                            ),
                            self.gps_acc_text,
                        ],
                    ),
                    self.gps_coords_text,
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[self.gps_alt_text, self.gps_interval_text],
                    ),
                ],
            )
        )

        # Start / Pause / Stop controls.
        self.start_btn = ft.FilledButton(
            content="Start",
            icon=ft.Icons.PLAY_ARROW,
            expand=True,
            height=50,
            on_click=self._on_start,
            style=_button_style(GREEN, BG),
        )
        self.pause_btn = ft.FilledButton(
            content="Pause",
            icon=ft.Icons.PAUSE,
            expand=True,
            height=50,
            disabled=True,
            on_click=self._on_pause,
            style=_button_style(AMBER, BG),
        )
        self.stop_btn = ft.FilledButton(
            content="Stop",
            icon=ft.Icons.STOP,
            expand=True,
            height=50,
            disabled=True,
            on_click=self._on_stop,
            style=_button_style(ROSE, "#ffffff"),
        )
        controls_row = ft.Row(
            spacing=8,
            controls=[self.start_btn, self.pause_btn, self.stop_btn],
        )

        # Snapshot log card.
        self.picker_dropdown = ft.Dropdown(
            value="current",
            width=188,
            options=[
                ft.DropdownOption(
                    key="current", text="Current / Last Run"
                )
            ],
            on_select=self._on_picker_change,
            text_size=11,
            bgcolor=BG,
            border=ft.OutlineInputBorder(
                side=ft.BorderSide(1, BORDER), border_radius=12
            ),
            dense=True,
            filled=True,
            content_padding=ft.Padding.symmetric(horizontal=10, vertical=8),
        )
        self.snapshot_list = ft.ListView(spacing=6, padding=0, expand=True)
        snapshot_card = _card(
            content=ft.Column(
                spacing=10,
                controls=[
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            ft.Text(
                                "SNAPSHOT LOG",
                                size=12,
                                weight=ft.FontWeight.BOLD,
                                color="#cbd5e1",
                            ),
                            self.picker_dropdown,
                        ],
                    ),
                    ft.Container(height=230, content=self.snapshot_list),
                ],
            )
        )

        return ft.Column(
            expand=True,
            scroll=ft.ScrollMode.AUTO,
            spacing=12,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            controls=[
                ring_card,
                ft.Row(spacing=10, controls=[distance_card, duration_card]),
                ft.Row(spacing=10, controls=[pace_card, calories_card]),
                gps_card,
                controls_row,
                snapshot_card,
            ],
        )

    def _metric_card(
        self, label: str, icon: str, icon_color: str, initial: str
    ) -> tuple[ft.Container, ft.Text]:
        value = ft.Text(
            initial, size=18, weight=ft.FontWeight.BOLD, color=TEXT
        )
        card = ft.Container(
            expand=True,
            bgcolor=CARD,
            border=ft.Border.all(1, BORDER),
            border_radius=16,
            padding=12,
            content=ft.Column(
                spacing=5,
                controls=[
                    ft.Row(
                        spacing=6,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            ft.Icon(icon, color=icon_color, size=14),
                            ft.Text(label, size=11, color=MUTED),
                        ],
                    ),
                    value,
                ],
            ),
        )
        return card, value

    def _build_history_view(self) -> ft.Column:
        self.history_count = ft.Text(
            "0 sessions stored locally", size=11, color=MUTED
        )
        history_header = _card(
            content=ft.Row(
                spacing=8,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Column(
                        spacing=2,
                        expand=True,
                        controls=[
                            ft.Text(
                                "Saved Sessions",
                                size=14,
                                weight=ft.FontWeight.BOLD,
                                color=TEXT,
                            ),
                            self.history_count,
                        ],
                    ),
                    ft.OutlinedButton(
                        content="Export all",
                        icon=ft.Icons.FILE_DOWNLOAD,
                        on_click=self._on_export_all_csv,
                        style=ft.ButtonStyle(
                            color=GREEN,
                            side=ft.BorderSide(1, GREEN),
                            shape=ft.RoundedRectangleBorder(radius=12),
                            padding=ft.Padding.symmetric(
                                horizontal=10, vertical=8
                            ),
                        ),
                    ),
                ],
            )
        )

        self.history_list = ft.Column(spacing=10, controls=[])

        self.inspector_text = ft.Text(
            "", size=10, color="#6ee7b7", selectable=True
        )
        self.inspector = _card(
            visible=False,
            content=ft.Column(
                spacing=8,
                controls=[
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            ft.Text(
                                "Session JSON Preview",
                                size=12,
                                weight=ft.FontWeight.BOLD,
                                color="#e2e8f0",
                            ),
                            ft.Row(
                                spacing=0,
                                controls=[
                                    ft.TextButton(
                                        content="Copy",
                                        icon=ft.Icons.CONTENT_COPY,
                                        on_click=self._on_copy_json,
                                        style=_small_link_style(GREEN),
                                    ),
                                    ft.TextButton(
                                        content="Close",
                                        on_click=self._on_close_inspector,
                                        style=_small_link_style(CYAN),
                                    ),
                                ],
                            ),
                        ],
                    ),
                    ft.Container(
                        bgcolor=BG,
                        border=ft.Border.all(1, BORDER),
                        border_radius=12,
                        padding=10,
                        height=220,
                        content=ft.Column(
                            scroll=ft.ScrollMode.AUTO,
                            controls=[self.inspector_text],
                        ),
                    ),
                    ft.Text(
                        "Preview only. Use CSV for spreadsheet export.",
                        size=10,
                        color=DIM,
                    ),
                ],
            ),
        )

        return ft.Column(
            expand=True,
            scroll=ft.ScrollMode.AUTO,
            spacing=12,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            controls=[history_header, self.history_list, self.inspector],
        )

    def _build_statistics_view(self) -> ft.Column:
        self.stats_total_steps = ft.Text(
            "0 steps", size=12, weight=ft.FontWeight.BOLD, color=GREEN
        )
        self.stats_total_dist = ft.Text(
            "0.00 km", size=12, weight=ft.FontWeight.BOLD, color=CYAN
        )
        self.steps_chart_host = ft.Container(
            height=160,
            alignment=ft.Alignment.CENTER,
            content=self._build_steps_chart([]),
        )
        self.distance_chart_host = ft.Container(
            height=160,
            alignment=ft.Alignment.CENTER,
            content=self._build_distance_chart([]),
        )

        steps_card = _card(
            content=ft.Column(
                spacing=10,
                controls=[
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.START,
                        controls=[
                            ft.Column(
                                spacing=2,
                                expand=True,
                                controls=[
                                    ft.Text(
                                        "Steps per Snapshot",
                                        size=14,
                                        weight=ft.FontWeight.BOLD,
                                        color=TEXT,
                                    ),
                                    ft.Text(
                                        "Delta steps recorded at each GPS checkpoint",
                                        size=11,
                                        color=MUTED,
                                    ),
                                ],
                            ),
                            self.stats_total_steps,
                        ],
                    ),
                    ft.Container(
                        bgcolor=BG,
                        border=ft.Border.all(1, BORDER),
                        border_radius=12,
                        padding=10,
                        content=self.steps_chart_host,
                    ),
                ],
            )
        )

        distance_card = _card(
            content=ft.Column(
                spacing=10,
                controls=[
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.START,
                        controls=[
                            ft.Column(
                                spacing=2,
                                expand=True,
                                controls=[
                                    ft.Text(
                                        "Cumulative Distance",
                                        size=14,
                                        weight=ft.FontWeight.BOLD,
                                        color=TEXT,
                                    ),
                                    ft.Text(
                                        "Haversine track progression (km)",
                                        size=11,
                                        color=MUTED,
                                    ),
                                ],
                            ),
                            self.stats_total_dist,
                        ],
                    ),
                    ft.Container(
                        bgcolor=BG,
                        border=ft.Border.all(1, BORDER),
                        border_radius=12,
                        padding=10,
                        content=self.distance_chart_host,
                    ),
                ],
            )
        )

        return ft.Column(
            expand=True,
            scroll=ft.ScrollMode.AUTO,
            spacing=12,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            controls=[steps_card, distance_card],
        )

    def _build_settings_view(self) -> ft.Column:
        self.threshold_label = ft.Text(
            f"{self.threshold:.2f} m/s²",
            size=12,
            weight=ft.FontWeight.BOLD,
            color=GREEN,
        )
        self.threshold_slider = ft.Slider(
            min=0.8,
            max=3.2,
            divisions=24,
            value=self.threshold,
            on_change=self._on_threshold_change,
            active_color=GREEN,
            inactive_color=TRACK,
            thumb_color=GREEN,
        )

        self.interval_dropdown = ft.Dropdown(
            value=str(int(self.interval_sec)),
            options=[
                ft.DropdownOption(key=str(value), text=label)
                for value, label in INTERVAL_OPTIONS
            ],
            on_select=self._on_interval_change,
            text_size=12,
            bgcolor=BG,
            border=ft.OutlineInputBorder(
                side=ft.BorderSide(1, BORDER), border_radius=12
            ),
            dense=True,
            filled=True,
            content_padding=ft.Padding.symmetric(
                horizontal=12, vertical=10
            ),
        )

        self.goal_label = ft.Text(
            f"{self.goal:,}",
            size=12,
            weight=ft.FontWeight.BOLD,
            color=CYAN,
        )
        self.goal_slider = ft.Slider(
            min=2000,
            max=25000,
            divisions=46,
            value=self.goal,
            on_change=self._on_goal_change,
            active_color=CYAN,
            inactive_color=TRACK,
            thumb_color=CYAN,
        )

        calibration_card = _card(
            padding=16,
            content=ft.Column(
                spacing=12,
                horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                controls=[
                    ft.Text(
                        "Sensor & Tracking Calibration",
                        size=14,
                        weight=ft.FontWeight.BOLD,
                        color=TEXT,
                    ),
                    ft.Column(
                        spacing=2,
                        controls=[
                            ft.Row(
                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                controls=[
                                    ft.Text(
                                        "UserAccelerometer Threshold",
                                        size=12,
                                        weight=ft.FontWeight.W_500,
                                        color="#cbd5e1",
                                    ),
                                    self.threshold_label,
                                ],
                            ),
                            self.threshold_slider,
                            ft.Text(
                                "Lower = more sensitive (pocket), higher = fewer false positives.",
                                size=10,
                                color=MUTED,
                            ),
                        ],
                    ),
                    ft.Column(
                        spacing=4,
                        controls=[
                            ft.Text(
                                "Snapshot Sampling Interval",
                                size=12,
                                weight=ft.FontWeight.W_500,
                                color="#cbd5e1",
                            ),
                            self.interval_dropdown,
                        ],
                    ),
                    ft.Column(
                        spacing=2,
                        controls=[
                            ft.Row(
                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                controls=[
                                    ft.Text(
                                        "Daily Step Goal",
                                        size=12,
                                        weight=ft.FontWeight.W_500,
                                        color="#cbd5e1",
                                    ),
                                    self.goal_label,
                                ],
                            ),
                            self.goal_slider,
                        ],
                    ),
                ],
            ),
        )

        storage_card = _card(
            padding=16,
            border_color=ft.Colors.with_opacity(0.4, ROSE),
            content=ft.Column(
                spacing=10,
                horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                controls=[
                    ft.Text(
                        "STORAGE",
                        size=11,
                        weight=ft.FontWeight.BOLD,
                        color=ROSE,
                    ),
                    ft.Text(
                        "All sessions, settings and CSV exports stay on this "
                        "device. Nothing is sent to a cloud, account or server.",
                        size=11,
                        color=MUTED,
                    ),
                    ft.Text(
                        f"Local folder: {self.store.sessions_dir}",
                        size=10,
                        color=DIM,
                        selectable=True,
                    ),
                    ft.FilledButton(
                        content="Clear All Saved Sessions",
                        icon=ft.Icons.DELETE_OUTLINE,
                        on_click=self._on_clear_all,
                        style=_button_style(ROSE, "#ffffff"),
                    ),
                ],
            ),
        )

        return ft.Column(
            expand=True,
            scroll=ft.ScrollMode.AUTO,
            spacing=12,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            controls=[calibration_card, storage_card],
        )

    # ------------------------------------------------------------------
    # Chart builders (native Flet controls, no external chart package)
    # ------------------------------------------------------------------
    def _build_steps_chart(
        self, points: list[TrackPoint]
    ) -> ft.Control:
        if not points:
            return ft.Container(
                height=140,
                alignment=ft.Alignment.CENTER,
                content=ft.Text(
                    "No snapshot data yet", size=12, color=DIM
                ),
            )
        data = points[-14:]
        max_delta = max(1, max(point.delta_steps for point in data))
        bars: list[ft.Control] = []
        for point in data:
            height = max(4, int((point.delta_steps / max_delta) * 108))
            bars.append(
                ft.Container(
                    expand=True,
                    height=height,
                    bgcolor=GREEN,
                    border_radius=4,
                    tooltip=f"{point.timestamp} · +{point.delta_steps} steps",
                )
            )
        return ft.Column(
            spacing=6,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            controls=[
                ft.Container(
                    height=118,
                    alignment=ft.Alignment.BOTTOM_CENTER,
                    content=ft.Row(
                        spacing=5,
                        vertical_alignment=ft.CrossAxisAlignment.END,
                        controls=bars,
                    ),
                ),
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        ft.Text(
                            data[0].timestamp, size=9, color=DIM
                        ),
                        ft.Text(
                            f"Last {len(data)} checkpoints",
                            size=9,
                            color=DIM,
                        ),
                        ft.Text(
                            data[-1].timestamp, size=9, color=DIM
                        ),
                    ],
                ),
            ],
        )

    def _build_distance_chart(
        self, points: list[TrackPoint]
    ) -> ft.Control:
        if len(points) < 2:
            return ft.Container(
                height=140,
                alignment=ft.Alignment.CENTER,
                content=ft.Text(
                    "Record at least 2 GPS snapshots for distance curve",
                    size=12,
                    color=DIM,
                    text_align=ft.TextAlign.CENTER,
                ),
            )
        data = points[-60:]
        width = CHART_WIDTH
        height = CHART_HEIGHT
        pad_x = 12
        pad_y = 16
        plot_w = width - 2 * pad_x
        plot_h = height - 2 * pad_y
        max_km = max(0.05, max(p.cum_distance_km for p in data))

        coords: list[tuple[float, float]] = []
        for index, point in enumerate(data):
            x = pad_x + (index / (len(data) - 1)) * plot_w
            y = pad_y + plot_h - (point.cum_distance_km / max_km) * plot_h
            coords.append((x, y))

        controls: list[ft.Control] = []
        for (x1, y1), (x2, y2) in zip(coords, coords[1:]):
            dx = x2 - x1
            dy = y2 - y1
            length = math.hypot(dx, dy)
            if length < 0.01:
                continue
            angle = math.atan2(dy, dx)
            mid_x = (x1 + x2) / 2
            mid_y = (y1 + y2) / 2
            controls.append(
                ft.Container(
                    left=mid_x - length / 2,
                    top=mid_y - 1.25,
                    width=length,
                    height=2.5,
                    bgcolor=CYAN,
                    border_radius=2,
                    rotate=ft.Rotate(angle=angle),
                )
            )
        for x, y in coords:
            controls.append(
                ft.Container(
                    left=x - 2.5,
                    top=y - 2.5,
                    width=5,
                    height=5,
                    bgcolor=CYAN,
                    border_radius=3,
                )
            )

        return ft.Column(
            spacing=6,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            controls=[
                ft.Container(
                    height=height,
                    alignment=ft.Alignment.CENTER,
                    content=ft.Stack(
                        width=width,
                        height=height,
                        controls=controls,
                    ),
                ),
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        ft.Text(
                            data[0].timestamp, size=9, color=DIM
                        ),
                        ft.Text(
                            f"max {max_km:.2f} km", size=9, color=DIM
                        ),
                        ft.Text(
                            data[-1].timestamp, size=9, color=DIM
                        ),
                    ],
                ),
            ],
        )

    # ------------------------------------------------------------------
    # UI state updates
    # ------------------------------------------------------------------
    def _update_metrics_ui(self) -> None:
        self.ring.value = ring_progress(self.steps, self.goal)
        self.ring_steps.value = f"{self.steps:,}"
        self.ring_goal.value = (
            f"Goal: {self.goal:,} · {goal_percent(self.steps, self.goal)}%"
        )
        self.distance_text.value = f"{self.distance_km:.2f} km"
        self.duration_text.value = format_duration(self.duration_sec)
        self.pace_text.value = (
            f"{format_pace(self.duration_sec, self.distance_km)} min/km"
        )
        self.calories_text.value = f"{estimate_calories(self.steps)} kcal"
        self.gps_interval_text.value = (
            f"Interval: Every {int(round(self.interval_sec))}s"
        )

    def _update_status_ui(self) -> None:
        if self.status == "recording":
            self.status_dot.bgcolor = GREEN
            self.status_label.value = "RECORDING LIVE"
            self.status_label.color = GREEN
            self.start_btn.content = "Start"
            self.start_btn.disabled = True
            self.pause_btn.content = "Pause"
            self.pause_btn.disabled = False
            self.stop_btn.disabled = False
        elif self.status == "paused":
            self.status_dot.bgcolor = AMBER
            self.status_label.value = "PAUSED"
            self.status_label.color = AMBER
            self.start_btn.content = "Resume"
            self.start_btn.disabled = False
            self.pause_btn.content = "Pause"
            self.pause_btn.disabled = True
            self.stop_btn.disabled = False
        else:
            self.status_dot.bgcolor = DIM
            self.status_label.value = "IDLE"
            self.status_label.color = MUTED
            self.start_btn.content = "Start"
            self.start_btn.disabled = False
            self.pause_btn.content = "Pause"
            self.pause_btn.disabled = True
            self.stop_btn.disabled = True

    def _reset_gps_ui(self) -> None:
        self.gps_coords_text.value = "Lat: -- · Lon: --"
        self.gps_acc_text.value = "Accuracy: ±-- m"
        self.gps_alt_text.value = "Altitude: -- m"

    def _show_toast(self, message: str, color: str = GREEN) -> None:
        self.toast_text.value = message
        self.toast_text.color = color
        self.toast_banner.bgcolor = ft.Colors.with_opacity(0.14, color)
        self.toast_banner.border = ft.Border.all(1, color)
        self.toast_banner.visible = True
        self.page.update()

    def _hide_toast(self, e: ft.Event | None = None) -> None:
        self.toast_banner.visible = False
        self.page.update()

    # ------------------------------------------------------------------
    # Snapshot rendering / session picker
    # ------------------------------------------------------------------
    def _snapshot_placeholder(self) -> ft.Control:
        return ft.Container(
            height=180,
            alignment=ft.Alignment.CENTER,
            content=ft.Text(
                "Press Start to record periodic GPS & step snapshots.",
                size=12,
                color=DIM,
                text_align=ft.TextAlign.CENTER,
            ),
        )

    def _render_snapshots(self, points: list[TrackPoint]) -> None:
        if not points:
            self.snapshot_list.controls = [self._snapshot_placeholder()]
            return
        rows: list[ft.Control] = []
        for point in reversed(points[-60:]):
            accuracy = (
                f"±{point.accuracy_m:.0f} m"
                if point.accuracy_m is not None
                else "±-- m"
            )
            rows.append(
                ft.Container(
                    bgcolor=BG,
                    border=ft.Border.all(1, BORDER),
                    border_radius=10,
                    padding=ft.Padding.symmetric(
                        horizontal=10, vertical=7
                    ),
                    content=ft.Row(
                        spacing=8,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            ft.Row(
                                spacing=8,
                                expand=True,
                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                controls=[
                                    ft.Text(
                                        point.timestamp,
                                        size=10,
                                        color=DIM,
                                    ),
                                    ft.Column(
                                        spacing=1,
                                        expand=True,
                                        controls=[
                                            ft.Text(
                                                f"{point.steps:,} steps · {accuracy}",
                                                size=11,
                                                weight=ft.FontWeight.W_600,
                                                color=TEXT,
                                                max_lines=1,
                                                overflow=ft.TextOverflow.ELLIPSIS,
                                            ),
                                            ft.Text(
                                                format_coord_pair(
                                                    point.lat, point.lon
                                                ),
                                                size=10,
                                                color=MUTED,
                                                max_lines=1,
                                                overflow=ft.TextOverflow.ELLIPSIS,
                                            ),
                                        ],
                                    ),
                                ],
                            ),
                            ft.Text(
                                f"+{point.delta_steps}",
                                size=11,
                                weight=ft.FontWeight.W_600,
                                color=GREEN,
                            ),
                        ],
                    ),
                )
            )
        self.snapshot_list.controls = rows

    def _render_selected_snapshots(self) -> None:
        value = self.picker_dropdown.value
        if value in (None, "current"):
            self._render_snapshots(self.points)
            return
        session = self.store.load_session(value)
        self._render_snapshots(session.points if session else [])

    def _refresh_picker(self, select: str | None = None) -> None:
        sessions = self.store.list_sessions()
        options = [
            ft.DropdownOption(key="current", text="Current / Last Run")
        ]
        keys = ["current"]
        for session in sessions:
            keys.append(session.session_id)
            options.append(
                ft.DropdownOption(
                    key=session.session_id,
                    text=f"{self._short_session_label(session)} · {session.total_steps:,} steps",
                )
            )
        self.picker_dropdown.options = options
        if select and select in keys:
            self.picker_dropdown.value = select
        elif self.picker_dropdown.value not in keys:
            self.picker_dropdown.value = "current"
        self._render_selected_snapshots()

    @staticmethod
    def _short_session_label(session: SessionSnapshot) -> str:
        try:
            created = datetime.fromisoformat(session.created_at)
            return created.strftime("Run %d.%m %H:%M")
        except (TypeError, ValueError):
            return session.session_id

    @staticmethod
    def _session_label(session: SessionSnapshot) -> str:
        try:
            created = datetime.fromisoformat(session.created_at)
            return created.strftime("Run %d.%m.%Y · %H:%M")
        except (TypeError, ValueError):
            return session.session_id

    def _on_picker_change(self, e: ft.Event) -> None:
        self._render_selected_snapshots()
        self.page.update()

    # ------------------------------------------------------------------
    # History / export handlers
    # ------------------------------------------------------------------
    def _refresh_history(self) -> None:
        sessions = self.store.list_sessions()
        self._history_sessions = sessions
        count = len(sessions)
        self.history_count.value = (
            f"{count} session{'s' if count != 1 else ''} stored locally"
        )
        if not sessions:
            self.history_list.controls = [
                ft.Container(
                    bgcolor=CARD,
                    border=ft.Border.all(1, BORDER),
                    border_radius=18,
                    padding=24,
                    alignment=ft.Alignment.CENTER,
                    content=ft.Text(
                        "No completed sessions yet. Start and stop a walk on the Tracker tab.",
                        size=12,
                        color=MUTED,
                        text_align=ft.TextAlign.CENTER,
                    ),
                )
            ]
            self.inspector.visible = False
            self.selected_json_sid = None
            return

        self.history_list.controls = [
            self._session_card(session) for session in sessions
        ]
        if self.selected_json_sid and not any(
            session.session_id == self.selected_json_sid
            for session in sessions
        ):
            self.selected_json_sid = None
            self.inspector.visible = False

    def _session_card(self, session: SessionSnapshot) -> ft.Container:
        label = self._session_label(session)
        meta = (
            f"{session.total_steps:,} steps · "
            f"{session.total_distance_km:.2f} km · "
            f"{format_duration(session.duration_sec)}"
        )
        return ft.Container(
            bgcolor=CARD,
            border=ft.Border.all(1, BORDER),
            border_radius=16,
            padding=14,
            content=ft.Column(
                spacing=8,
                controls=[
                    ft.Row(
                        spacing=8,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            ft.Column(
                                spacing=2,
                                expand=True,
                                controls=[
                                    ft.Text(
                                        label,
                                        size=12,
                                        weight=ft.FontWeight.BOLD,
                                        color=TEXT,
                                    ),
                                    ft.Text(meta, size=11, color=MUTED),
                                ],
                            ),
                            ft.Row(
                                spacing=0,
                                controls=[
                                    ft.TextButton(
                                        content="CSV",
                                        icon=ft.Icons.FILE_DOWNLOAD,
                                        on_click=lambda e, s=session: self._on_export_session_csv(
                                            s
                                        ),
                                        style=_small_link_style(GREEN),
                                    ),
                                    ft.TextButton(
                                        content="JSON",
                                        icon=ft.Icons.DATA_OBJECT,
                                        on_click=lambda e, s=session: self._on_inspect_session(
                                            s
                                        ),
                                        style=_small_link_style(CYAN),
                                    ),
                                ],
                            ),
                        ],
                    ),
                    ft.Text(
                        f"{len(session.points)} GPS checkpoints · {session.session_id}",
                        size=10,
                        color=DIM,
                    ),
                ],
            ),
        )

    def _on_inspect_session(self, session: SessionSnapshot) -> None:
        fresh = self.store.load_session(session.session_id) or session
        self.selected_json_sid = fresh.session_id
        self.inspector_text.value = self.store.session_json(fresh)
        self.inspector.visible = True
        self.page.update()

    def _on_close_inspector(self, e: ft.Event) -> None:
        self.selected_json_sid = None
        self.inspector.visible = False
        self.page.update()

    def _on_copy_json(self, e: ft.Event) -> None:
        if not self.selected_json_sid:
            return
        session = self.store.load_session(self.selected_json_sid)
        if session is None:
            self._show_toast("Selected session no longer exists.", AMBER)
            return
        try:
            self.clipboard.set(self.store.session_json(session))
        except Exception as ex:
            self._show_toast(f"Copy failed: {ex}", ROSE)
            return
        self._show_toast("Session JSON copied to clipboard.", CYAN)

    def _on_export_session_csv(self, session: SessionSnapshot) -> None:
        fresh = self.store.load_session(session.session_id)
        if fresh is None:
            self._show_toast("Selected session no longer exists.", AMBER)
            return
        try:
            path = self.store.write_csv(fresh)
        except OSError as ex:
            self._show_toast(f"CSV export failed: {ex}", ROSE)
            return
        self._show_toast(f"CSV saved locally: {path.name}")

    def _on_export_all_csv(self, e: ft.Event) -> None:
        sessions = self.store.list_sessions()
        if not sessions:
            self._show_toast("No saved sessions to export.", AMBER)
            return
        written = 0
        try:
            for session in sessions:
                self.store.write_csv(session)
                written += 1
        except OSError as ex:
            self._show_toast(f"CSV export failed after {written}: {ex}", ROSE)
            return
        self._show_toast(
            f"{written} CSV file{'s' if written != 1 else ''} saved to {self.store.sessions_dir}"
        )

    def _on_clear_all(self, e: ft.Event) -> None:
        if self.status != "idle":
            self._show_toast(
                "Stop the current run before clearing saved sessions.",
                AMBER,
            )
            return
        dialog = ft.AlertDialog(
            modal=True,
            title=ft.Text("Clear all saved sessions?"),
            content=ft.Text(
                "This permanently deletes all locally stored session JSON "
                "files and CSV exports on this device."
            ),
            actions=[
                ft.TextButton(
                    content="Cancel",
                    on_click=lambda e: self.page.pop_dialog(),
                ),
                ft.FilledButton(
                    content="Delete All",
                    on_click=self._confirm_clear_all,
                    style=_button_style(ROSE, "#ffffff", radius=10),
                ),
            ],
        )
        self.page.show_dialog(dialog)

    def _confirm_clear_all(self, e: ft.Event) -> None:
        self.page.pop_dialog()
        removed = self.store.clear_all()
        self.selected_json_sid = None
        self.inspector.visible = False
        self._refresh_picker(select="current")
        self._refresh_history()
        self._refresh_statistics()
        self._show_toast(
            f"Deleted {removed} saved session{'s' if removed != 1 else ''}.",
            AMBER,
        )

    # ------------------------------------------------------------------
    # Statistics
    # ------------------------------------------------------------------
    def _refresh_statistics(self) -> None:
        sessions = self.store.list_sessions()
        if self.points:
            points = self.points
            distance = self.distance_km
        elif sessions:
            points = sessions[0].points
            distance = sessions[0].total_distance_km
        else:
            points = []
            distance = 0.0
        self.stats_total_steps.value = (
            f"{points[-1].steps if points else 0:,} steps"
        )
        self.stats_total_dist.value = f"{distance:.2f} km"
        self.steps_chart_host.content = self._build_steps_chart(points)
        self.distance_chart_host.content = self._build_distance_chart(points)

    # ------------------------------------------------------------------
    # Navigation
    # ------------------------------------------------------------------
    def _quick_settings(self) -> None:
        self._activate_tab("settings")
        self.page.update()

    def _on_nav_change(self, e: ft.Event) -> None:
        index = int(self.nav_bar.selected_index)
        self._activate_tab(TABS[index])
        self.page.update()

    def _activate_tab(self, name: str) -> None:
        if name not in self.views:
            return
        self.active_tab = name
        self.nav_bar.selected_index = TABS.index(name)
        self.content_host.content = self.views[name]
        if name == "history":
            self._refresh_history()
        elif name == "statistics":
            self._refresh_statistics()

    # ------------------------------------------------------------------
    # Settings handlers
    # ------------------------------------------------------------------
    def _persist_settings(self) -> None:
        try:
            save_settings(
                self.store.root,
                {
                    "threshold": self.threshold,
                    "interval_sec": self.interval_sec,
                    "goal": self.goal,
                },
            )
        except OSError:
            # Settings persistence is a convenience; recording still works.
            pass

    def _on_threshold_change(self, e: ft.Event) -> None:
        self.threshold = round(_clamp(float(e.control.value), 0.8, 3.2), 2)
        self.detector.threshold = self.threshold
        self.threshold_label.value = f"{self.threshold:.2f} m/s²"
        self._persist_settings()
        self.page.update()

    def _on_interval_change(self, e: ft.Event) -> None:
        try:
            value = float(e.control.value)
        except (TypeError, ValueError):
            return
        self.interval_sec = _clamp(value, 2.0, 30.0)
        self._update_metrics_ui()
        self._persist_settings()
        self.page.update()

    def _on_goal_change(self, e: ft.Event) -> None:
        value = int(round(float(e.control.value) / 500) * 500)
        self.goal = int(_clamp(value, 2000, 25000))
        self.goal_label.value = f"{self.goal:,}"
        self._update_metrics_ui()
        self._persist_settings()
        self.page.update()

    # ------------------------------------------------------------------
    # Sensor callbacks
    # ------------------------------------------------------------------
    def _on_accel_reading(
        self, e: ft.UserAccelerometerReadingEvent
    ) -> None:
        if self.status != "recording":
            return
        if self.detector.feed(e.x, e.y, e.z):
            self.steps += 1
            self._update_metrics_ui()
            self.page.update()

    def _on_sensor_error(self, e: ft.SensorErrorEvent) -> None:
        message = getattr(e, "message", str(e))
        if message != self._last_sensor_error:
            self._last_sensor_error = message
            self._show_toast(f"Sensor warning: {message}", AMBER)

    # ------------------------------------------------------------------
    # Tracking lifecycle
    # ------------------------------------------------------------------
    async def _ensure_location_ready(self) -> bool:
        try:
            if not await self.geolocator.is_location_service_enabled():
                self._show_toast(
                    "Location service is off. Enable GPS in Android settings.",
                    AMBER,
                )
                return False
            permission = await self.geolocator.get_permission_status()
            if permission == fg.GeolocatorPermissionStatus.DENIED:
                permission = await self.geolocator.request_permission()
            if permission in (
                fg.GeolocatorPermissionStatus.DENIED,
                fg.GeolocatorPermissionStatus.DENIED_FOREVER,
            ):
                self._show_toast(
                    "Location permission denied. Enable it in Android Settings.",
                    ROSE,
                )
                return False
            return True
        except Exception as ex:
            # Desktop previews or devices without Play services: fall back to
            # step-only tracking with a clear status message.
            self._show_toast(
                f"GPS unavailable ({ex}). Tracking steps only.", AMBER
            )
            return True

    async def _on_start(self, e: ft.Event) -> None:
        if self.status == "paused":
            now = time.monotonic()
            self.paused_total += max(0.0, now - self.paused_started)
            self.status = "recording"
            self.foreground.resume(self.geolocator)
            self._update_status_ui()
            self.page.update()
            self._show_toast("Recording resumed.", GREEN)
            return
        if self.status != "idle":
            return

        if not await self._ensure_location_ready():
            return

        self.steps = 0
        self.distance_km = 0.0
        self.duration_sec = 0
        self.points = []
        self.last_logged_steps = 0
        self.last_valid_gps = None
        self.detector.threshold = self.threshold
        self.detector.reset()
        self.session_id = self.store.unique_session_id()
        self.created_at = datetime.now().isoformat(timespec="seconds")
        self.status = "recording"
        self.started_monotonic = time.monotonic()
        self.paused_started = 0.0
        self.paused_total = 0.0
        self.foreground.start(self.geolocator, self.interval_sec)

        self._reset_gps_ui()
        self._render_snapshots(self.points)
        self.picker_dropdown.value = "current"
        self._update_metrics_ui()
        self._update_status_ui()

        with contextlib.suppress(Exception):
            await self.wakelock.enable()
        self.user_accel.enabled = True
        self.page.update()

        self.loop_task = asyncio.create_task(self._sample_loop())
        self.ticker_task = asyncio.create_task(self._ticker_loop())
        self._show_toast(
            f"Recording locally → {self.session_id}", GREEN
        )

    async def _on_pause(self, e: ft.Event) -> None:
        if self.status != "recording":
            return
        self.status = "paused"
        self.paused_started = time.monotonic()
        self.foreground.pause(self.geolocator)
        self._update_status_ui()
        self.page.update()
        self._show_toast(
            "Paused. Snapshot sampling is on hold.", AMBER
        )

    async def _on_stop(self, e: ft.Event) -> None:
        if self.status == "idle":
            return
        if self.status == "recording":
            self.duration_sec = max(
                0,
                int(
                    time.monotonic()
                    - self.started_monotonic
                    - self.paused_total
                ),
            )
        self.status = "idle"

        tasks = [
            task
            for task in (self.loop_task, self.ticker_task)
            if task is not None and not task.done()
        ]
        for task in tasks:
            task.cancel()
        for task in tasks:
            with contextlib.suppress(asyncio.CancelledError, Exception):
                await task
        self.loop_task = None
        self.ticker_task = None

        self.user_accel.enabled = False
        self.foreground.stop(self.geolocator)
        with contextlib.suppress(Exception):
            await self.wakelock.disable()

        if self.points:
            session = self._current_session()
            try:
                self.store.save_session(session)
                csv_path = self.store.write_csv(session)
                message = f"Saved locally: {csv_path.name}"
                toast_color = GREEN
            except OSError as ex:
                message = f"Saving failed: {ex}"
                toast_color = ROSE
        else:
            message = "No snapshots recorded — nothing saved."
            toast_color = AMBER

        self._update_status_ui()
        self._update_metrics_ui()
        self._refresh_picker(select="current")
        self._refresh_history()
        self._refresh_statistics()
        self.page.update()
        self._show_toast(message, toast_color)

    def _current_session(self) -> SessionSnapshot:
        return SessionSnapshot(
            session_id=self.session_id,
            created_at=self.created_at,
            points=list(self.points),
            total_steps=self.steps,
            total_distance_km=round(self.distance_km, 4),
            duration_sec=self.duration_sec,
        )

    async def _ticker_loop(self) -> None:
        try:
            while self.status != "idle":
                if self.status == "recording":
                    elapsed = max(
                        0,
                        int(
                            time.monotonic()
                            - self.started_monotonic
                            - self.paused_total
                        ),
                    )
                    if elapsed != self.duration_sec:
                        self.duration_sec = elapsed
                        self._update_metrics_ui()
                        self.page.update()
                await asyncio.sleep(0.25)
        except asyncio.CancelledError:
            raise

    async def _sample_loop(self) -> None:
        try:
            while self.status != "idle":
                if self.status == "recording":
                    await self._take_snapshot()
                    if self.status == "idle":
                        break
                    await asyncio.sleep(max(1.0, self.interval_sec))
                else:
                    await asyncio.sleep(0.2)
        except asyncio.CancelledError:
            raise

    async def _take_snapshot(self) -> None:
        if self.status != "recording":
            return
        lat: float | None = None
        lon: float | None = None
        accuracy: float | None = None
        altitude: float | None = None

        try:
            position = self.foreground.latest_fresh_position()
            if position is None:
                position = await self.geolocator.get_current_position()
            if position is not None:
                lat = (
                    float(position.latitude)
                    if position.latitude is not None
                    else None
                )
                lon = (
                    float(position.longitude)
                    if position.longitude is not None
                    else None
                )
                accuracy = (
                    float(position.accuracy)
                    if position.accuracy is not None
                    else None
                )
                altitude = (
                    float(position.altitude)
                    if position.altitude is not None
                    else None
                )
                if lat is not None and lon is not None:
                    if accuracy is None or accuracy <= DEFAULT_MAX_ACCURACY_M:
                        if self.last_valid_gps is not None:
                            self.distance_km += haversine_km(
                                self.last_valid_gps[0],
                                self.last_valid_gps[1],
                                lat,
                                lon,
                            )
                        self.last_valid_gps = (lat, lon)
                    self.gps_coords_text.value = format_coordinates(
                        lat, lon
                    )
                    self.gps_acc_text.value = (
                        f"Accuracy: ±{accuracy:.1f} m"
                        if accuracy is not None
                        else "Accuracy: ±-- m"
                    )
                    self.gps_alt_text.value = (
                        f"Altitude: {altitude:.0f} m"
                        if altitude is not None
                        else "Altitude: -- m"
                    )
                else:
                    self.gps_coords_text.value = (
                        "GPS: waiting for a valid fix…"
                    )
        except asyncio.CancelledError:
            raise
        except Exception:
            # GPS errors are non-fatal: keep the step log alive with empty
            # coordinates for this checkpoint.
            self.gps_coords_text.value = "GPS: waiting for fix…"
            self.gps_acc_text.value = "Accuracy: ±-- m"
            self.gps_alt_text.value = "Altitude: -- m"

        if self.status != "recording":
            return

        delta = max(0, self.steps - self.last_logged_steps)
        self.last_logged_steps = self.steps
        point = TrackPoint(
            timestamp=datetime.now().strftime("%H:%M:%S"),
            steps=self.steps,
            delta_steps=delta,
            lat=lat,
            lon=lon,
            accuracy_m=accuracy,
            cum_distance_km=round(self.distance_km, 4),
            altitude_m=altitude,
        )
        self.points.append(point)
        self._update_metrics_ui()
        if self.picker_dropdown.value in (None, "current"):
            self._render_snapshots(self.points)

        try:
            self.store.save_session(self._current_session())
        except OSError as ex:
            self._show_toast(f"Local save failed: {ex}", ROSE)
        self.page.update()
