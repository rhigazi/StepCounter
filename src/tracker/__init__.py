"""Offline-first Step & GPS Tracker domain package."""

from .logic import (
    DEFAULT_GOAL_STEPS,
    DEFAULT_MAX_ACCURACY_M,
    DEFAULT_SAMPLE_INTERVAL_SEC,
    DEFAULT_STEP_THRESHOLD,
    StepDetector,
    estimate_calories,
    format_coordinates,
    format_coord_pair,
    format_duration,
    format_pace,
    goal_percent,
    haversine_km,
    ring_progress,
)
from .models import SessionSnapshot, TrackPoint
from .storage import (
    CSV_HEADER,
    SessionStore,
    load_settings,
    save_settings,
)

__all__ = [
    "CSV_HEADER",
    "DEFAULT_GOAL_STEPS",
    "DEFAULT_MAX_ACCURACY_M",
    "DEFAULT_SAMPLE_INTERVAL_SEC",
    "DEFAULT_STEP_THRESHOLD",
    "SessionSnapshot",
    "SessionStore",
    "StepDetector",
    "TrackPoint",
    "estimate_calories",
    "format_coordinates",
    "format_coord_pair",
    "format_duration",
    "format_pace",
    "goal_percent",
    "haversine_km",
    "load_settings",
    "ring_progress",
    "save_settings",
]
