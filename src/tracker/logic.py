"""Pure, UI-independent tracker logic (easy to unit test)."""

from __future__ import annotations

import math
import time
from dataclasses import dataclass, field

EARTH_RADIUS_KM = 6371.0

DEFAULT_STEP_THRESHOLD = 1.6
DEFAULT_STEP_COOLDOWN_SEC = 0.35
DEFAULT_SAMPLE_INTERVAL_SEC = 5.0
DEFAULT_MAX_ACCURACY_M = 30.0
DEFAULT_GOAL_STEPS = 10_000


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Great-circle distance between two WGS84 coordinates in kilometres."""
    p1 = math.radians(lat1)
    p2 = math.radians(lat2)
    d_lat = math.radians(lat2 - lat1)
    d_lon = math.radians(lon2 - lon1)
    a = (
        math.sin(d_lat / 2) ** 2
        + math.cos(p1) * math.cos(p2) * math.sin(d_lon / 2) ** 2
    )
    return 2 * EARTH_RADIUS_KM * math.asin(math.sqrt(a))


def format_duration(seconds: float | int) -> str:
    """Format seconds as HH:MM:SS (hours are not capped at 24)."""
    total = max(0, int(seconds))
    hours, remainder = divmod(total, 3600)
    minutes, secs = divmod(remainder, 60)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}"


def format_pace(duration_sec: float | int, distance_km: float) -> str:
    """Average pace in min/km, or '--:--' when there is not enough data."""
    if duration_sec <= 0 or distance_km <= 0.01:
        return "--:--"
    pace_min_per_km = (duration_sec / 60.0) / distance_km
    minutes = int(pace_min_per_km)
    seconds = int(round((pace_min_per_km - minutes) * 60))
    if seconds >= 60:
        minutes += 1
        seconds = 0
    return f"{minutes}:{seconds:02d}"


def estimate_calories(steps: int) -> int:
    """Rough walking calorie estimate used by the mockup (0.042 kcal/step)."""
    return round(max(0, int(steps)) * 0.042)


def ring_progress(steps: int, goal: int) -> float:
    """Clamped 0..1 progress of steps towards the daily goal."""
    if goal <= 0:
        return 0.0
    return max(0.0, min(1.0, steps / goal))


def goal_percent(steps: int, goal: int) -> int:
    """Integer percentage (clamped to 100) for display."""
    return int(round(ring_progress(steps, goal) * 100))


def _hemisphere(value: float, positive: str, negative: str) -> str:
    return positive if value >= 0 else negative


def format_coordinates(lat: float | None, lon: float | None) -> str:
    """Format coordinates like the mockup, e.g. 'Lat: 50.68420° N · Lon: 7.64150° E'."""
    if lat is None or lon is None:
        return "Lat: -- · Lon: --"
    lat_hemi = _hemisphere(lat, "N", "S")
    lon_hemi = _hemisphere(lon, "E", "W")
    return f"Lat: {abs(lat):.5f}° {lat_hemi} · Lon: {abs(lon):.5f}° {lon_hemi}"


def format_coord_pair(lat: float | None, lon: float | None) -> str:
    """Short coordinate pair for snapshot rows."""
    if lat is None or lon is None:
        return "--, --"
    return f"{lat:.5f}, {lon:.5f}"


@dataclass
class StepDetector:
    """Peak/threshold step detector with a cooldown against double counting.

    Feed it gravity-filtered ``UserAccelerometer`` readings. A step is counted
    when the acceleration magnitude exceeds ``threshold`` and at least
    ``cooldown_sec`` has passed since the previous detected step.
    """

    threshold: float = DEFAULT_STEP_THRESHOLD
    cooldown_sec: float = DEFAULT_STEP_COOLDOWN_SEC
    last_step_time: float = field(default_factory=lambda: -math.inf)

    def reset(self) -> None:
        self.last_step_time = -math.inf

    def feed(
        self,
        x: float,
        y: float,
        z: float,
        now: float | None = None,
    ) -> bool:
        """Return True when this reading represents a new step."""
        current = time.monotonic() if now is None else now
        magnitude_sq = x * x + y * y + z * z
        threshold = max(0.0, float(self.threshold))
        if magnitude_sq > threshold * threshold and (
            current - self.last_step_time
        ) >= self.cooldown_sec:
            self.last_step_time = current
            return True
        return False
