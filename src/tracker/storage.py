"""Local-only persistence: JSON sessions, UTF-8 BOM CSV exports, settings."""

from __future__ import annotations

import csv
import io
import json
from datetime import datetime
from pathlib import Path
from typing import Any

from .models import SessionSnapshot

CSV_HEADER = [
    "session_id",
    "timestamp",
    "steps",
    "delta_steps",
    "lat",
    "lon",
    "accuracy_m",
    "cum_distance_km",
]

SETTINGS_FILENAME = "settings.json"


class SessionStore:
    """Stores each session under ``<root>/tracker_sessions/``.

    JSON files are written atomically (temp file + replace) so a crash or
    killed app never leaves a half-written session behind.
    """

    def __init__(self, storage_root: str | Path) -> None:
        self.root = Path(storage_root)
        self.sessions_dir = self.root / "tracker_sessions"
        self.sessions_dir.mkdir(parents=True, exist_ok=True)

    # -- paths -----------------------------------------------------------
    def json_path(self, session_id: str) -> Path:
        return self.sessions_dir / f"{session_id}.json"

    def csv_path(self, session_id: str) -> Path:
        return self.sessions_dir / f"{session_id}.csv"

    @staticmethod
    def _atomic_write(path: Path, data: bytes) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_name(f".{path.name}.tmp")
        tmp.write_bytes(data)
        tmp.replace(path)

    def unique_session_id(self, now: datetime | None = None) -> str:
        """Create a filesystem-safe, sortable ``run_YYYYMMDD_HHMMSS`` id."""
        base = (now or datetime.now()).strftime("run_%Y%m%d_%H%M%S")
        candidate = base
        suffix = 2
        while (
            self.json_path(candidate).exists()
            or self.csv_path(candidate).exists()
        ):
            candidate = f"{base}_{suffix}"
            suffix += 1
        return candidate

    # -- JSON sessions ---------------------------------------------------
    def save_session(self, session: SessionSnapshot) -> Path:
        path = self.json_path(session.session_id)
        payload = json.dumps(
            session.to_dict(), indent=2, ensure_ascii=False
        ).encode("utf-8")
        self._atomic_write(path, payload)
        return path

    def load_session(self, session_id: str) -> SessionSnapshot | None:
        path = self.json_path(session_id)
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
            return SessionSnapshot.from_dict(payload)
        except (OSError, ValueError, TypeError, json.JSONDecodeError):
            return None

    def session_json(self, session: SessionSnapshot) -> str:
        return json.dumps(session.to_dict(), indent=2, ensure_ascii=False)

    def list_sessions(self) -> list[SessionSnapshot]:
        sessions: list[SessionSnapshot] = []
        for path in sorted(self.sessions_dir.glob("*.json")):
            session = self.load_session(path.stem)
            if session is not None:
                if not session.session_id:
                    session.session_id = path.stem
                sessions.append(session)
        sessions.sort(
            key=lambda item: (item.created_at or "", item.session_id),
            reverse=True,
        )
        return sessions

    # -- CSV export ------------------------------------------------------
    def write_csv(self, session: SessionSnapshot) -> Path:
        buf = io.StringIO()
        writer = csv.writer(buf, delimiter=";", lineterminator="\n")
        writer.writerow(CSV_HEADER)
        for point in session.points:
            writer.writerow(
                [
                    session.session_id,
                    point.timestamp,
                    point.steps,
                    point.delta_steps,
                    "" if point.lat is None else f"{point.lat:.6f}",
                    "" if point.lon is None else f"{point.lon:.6f}",
                    ""
                    if point.accuracy_m is None
                    else f"{point.accuracy_m:.1f}",
                    f"{point.cum_distance_km:.4f}",
                ]
            )
        # UTF-8 BOM makes Excel/LibreOffice detect UTF-8 reliably.
        data = b"\xef\xbb\xbf" + buf.getvalue().encode("utf-8")
        path = self.csv_path(session.session_id)
        self._atomic_write(path, data)
        return path

    def export_csv(self, session_id: str) -> Path | None:
        session = self.load_session(session_id)
        if session is None:
            return None
        return self.write_csv(session)

    def clear_all(self) -> int:
        """Delete all local session JSON/CSV files; return deleted JSON count."""
        removed = 0
        for path in list(self.sessions_dir.glob("*.json")):
            try:
                path.unlink()
                removed += 1
            except OSError:
                pass
        for pattern in ("*.csv", "*.tmp", ".*.tmp"):
            for path in list(self.sessions_dir.glob(pattern)):
                try:
                    path.unlink()
                except OSError:
                    pass
        return removed


def load_settings(storage_root: str | Path) -> dict[str, Any]:
    path = Path(storage_root) / SETTINGS_FILENAME
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError, json.JSONDecodeError):
        return {}


def save_settings(storage_root: str | Path, settings: dict[str, Any]) -> None:
    path = Path(storage_root) / SETTINGS_FILENAME
    path.parent.mkdir(parents=True, exist_ok=True)
    data = json.dumps(settings, indent=2, ensure_ascii=False).encode("utf-8")
    tmp = path.with_name(f".{path.name}.tmp")
    tmp.write_bytes(data)
    tmp.replace(path)
