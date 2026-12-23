"""Android foreground-service lifecycle for reliable background tracking.

``flet-geolocator`` drives Android's location foreground service through a
position stream that is configured with ``foregroundNotificationConfig``.
The Dart side of ``flet-geolocator`` 1.1.4 reads that configuration from flat
keys, while its Python API nests it in a dataclass; this module builds the flat
mapping understood by the Dart parser and keeps the service in sync with the
recording state (start/resume -> recording notification, pause -> paused
notification, stop -> unsubscribe so the native service ends).
"""

from __future__ import annotations

import time
from typing import Any

import flet as ft

NOTIFICATION_CHANNEL_NAME = "StepCounter tracking"
NOTIFICATION_TITLE = "Step & GPS Tracker"
RECORDING_NOTIFICATION_TEXT = "Recording steps & GPS in background"
PAUSED_NOTIFICATION_TEXT = "Tracking paused - tap Resume to continue"

STATUS_STOPPED = "stopped"
STATUS_RECORDING = "recording"
STATUS_PAUSED = "paused"


def build_foreground_location_configuration(
    interval_sec: float,
    status: str,
) -> dict[str, Any]:
    """Return the flat location-stream settings that enable the Android service."""
    notification_text = (
        PAUSED_NOTIFICATION_TEXT
        if status == STATUS_PAUSED
        else RECORDING_NOTIFICATION_TEXT
    )
    seconds = max(1.0, float(interval_sec))
    return {
        "accuracy": "best",
        "distance_filter": 0,
        "interval_duration": ft.Duration(milliseconds=int(seconds * 1000)),
        "foreground_notification_title": NOTIFICATION_TITLE,
        "foreground_notification_text": notification_text,
        "foreground_notification_channel_name": NOTIFICATION_CHANNEL_NAME,
        "foreground_notification_set_ongoing": True,
        "foreground_notification_enable_wake_lock": True,
        "foreground_notification_enable_wifi_lock": False,
    }


class ForegroundService:
    """Keeps the geolocator position stream and its foreground service aligned.

    The controller creates no tasks of its own. Starting or resuming installs
    an ``on_position_change`` handler together with the foreground-notification
    configuration on the Flet ``Geolocator`` service; pausing swaps only the
    notification text; stopping clears handler and configuration so the Dart
    side cancels the stream subscription and Android stops the service.
    """

    def __init__(self) -> None:
        self.status = STATUS_STOPPED
        self.interval_sec = 5.0
        self.latest_position: Any = None
        self._latest_position_at = 0.0

    def start(self, geolocator: Any, interval_sec: float) -> None:
        self.interval_sec = max(1.0, float(interval_sec))
        self.status = STATUS_RECORDING
        self.latest_position = None
        self._latest_position_at = 0.0
        self._apply(geolocator, STATUS_RECORDING)

    def pause(self, geolocator: Any) -> None:
        if self.status == STATUS_STOPPED:
            return
        self.status = STATUS_PAUSED
        self._apply(geolocator, STATUS_PAUSED)

    def resume(self, geolocator: Any) -> None:
        if self.status != STATUS_PAUSED:
            return
        self.status = STATUS_RECORDING
        self._apply(geolocator, STATUS_RECORDING)

    def stop(self, geolocator: Any) -> None:
        self.status = STATUS_STOPPED
        self.latest_position = None
        self._latest_position_at = 0.0
        geolocator.on_position_change = None
        geolocator.configuration = None

    def latest_fresh_position(self) -> Any | None:
        """Return the newest stream fix if it is newer than ~1.5 intervals."""
        if self.latest_position is None:
            return None
        max_age = max(1.0, self.interval_sec * 1.5)
        if time.monotonic() - self._latest_position_at > max_age:
            return None
        return self.latest_position

    def _apply(self, geolocator: Any, status: str) -> None:
        geolocator.configuration = build_foreground_location_configuration(
            self.interval_sec, status
        )
        geolocator.on_position_change = self._on_position_change

    def _on_position_change(self, event: Any) -> None:
        position = getattr(event, "position", None)
        if position is None and hasattr(event, "latitude"):
            position = event
        if position is None:
            return
        self.latest_position = position
        self._latest_position_at = time.monotonic()
