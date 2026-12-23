"""Data models shared by storage and UI."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


def _optional_float(value: Any) -> float | None:
    if value is None or value == "":
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


@dataclass
class TrackPoint:
    """One periodic snapshot taken while tracking."""

    timestamp: str
    steps: int
    delta_steps: int
    lat: float | None = None
    lon: float | None = None
    accuracy_m: float | None = None
    cum_distance_km: float = 0.0
    altitude_m: float | None = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "TrackPoint":
        if not isinstance(data, dict):
            raise ValueError("TrackPoint must be a JSON object")
        return cls(
            timestamp=str(data.get("timestamp", "")),
            steps=int(data.get("steps", 0) or 0),
            delta_steps=int(data.get("delta_steps", 0) or 0),
            lat=_optional_float(data.get("lat")),
            lon=_optional_float(data.get("lon")),
            accuracy_m=_optional_float(data.get("accuracy_m")),
            cum_distance_km=_optional_float(data.get("cum_distance_km")) or 0.0,
            altitude_m=_optional_float(data.get("altitude_m")),
        )

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class SessionSnapshot:
    """A recorded run consisting of periodic GPS/step snapshots."""

    session_id: str
    created_at: str
    points: list[TrackPoint] = field(default_factory=list)
    total_steps: int = 0
    total_distance_km: float = 0.0
    duration_sec: int = 0

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "SessionSnapshot":
        if not isinstance(data, dict):
            raise ValueError("Session must be a JSON object")
        raw_points = data.get("points") or []
        if not isinstance(raw_points, list):
            raise ValueError("Session 'points' must be a list")
        points = [
            TrackPoint.from_dict(point)
            for point in raw_points
            if isinstance(point, dict)
        ]
        last = points[-1] if points else None
        total_steps_raw = data.get("total_steps")
        total_distance_raw = data.get("total_distance_km")
        return cls(
            session_id=str(data.get("session_id", "")),
            created_at=str(data.get("created_at", "")),
            points=points,
            total_steps=int(total_steps_raw)
            if total_steps_raw is not None
            else (last.steps if last else 0),
            total_distance_km=float(total_distance_raw)
            if total_distance_raw is not None
            else (last.cum_distance_km if last else 0.0),
            duration_sec=int(data.get("duration_sec", 0) or 0),
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "session_id": self.session_id,
            "created_at": self.created_at,
            "total_steps": self.total_steps,
            "total_distance_km": self.total_distance_km,
            "duration_sec": self.duration_sec,
            "points": [point.to_dict() for point in self.points],
        }
