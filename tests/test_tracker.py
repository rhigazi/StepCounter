"""Unit tests for the pure tracker logic and local storage."""

from __future__ import annotations

import asyncio
import contextlib
import json
import math
import sys
import tempfile
import tomllib
import unittest
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import flet_geolocator as fg

from tracker.app import StepCounterApp
from tracker.foreground import (
    NOTIFICATION_CHANNEL_NAME,
    NOTIFICATION_TITLE,
    PAUSED_NOTIFICATION_TEXT,
    RECORDING_NOTIFICATION_TEXT,
    ForegroundService,
    build_foreground_location_configuration,
)
from tracker.logic import (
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
from tracker.models import SessionSnapshot, TrackPoint
from tracker.storage import (
    CSV_HEADER,
    SessionStore,
    load_settings,
    save_settings,
)


class LogicTests(unittest.TestCase):
    def test_haversine_same_point_is_zero(self) -> None:
        self.assertEqual(haversine_km(50.68, 7.64, 50.68, 7.64), 0.0)

    def test_haversine_one_degree_latitude(self) -> None:
        distance = haversine_km(0.0, 0.0, 1.0, 0.0)
        self.assertAlmostEqual(distance, 111.195, places=2)

    def test_haversine_short_walk(self) -> None:
        # ~0.15 km between the first two mockup waypoints.
        distance = haversine_km(50.6842, 7.6415, 50.6849, 7.6426)
        self.assertGreater(distance, 0.1)
        self.assertLess(distance, 0.2)

    def test_format_duration(self) -> None:
        self.assertEqual(format_duration(0), "00:00:00")
        self.assertEqual(format_duration(59), "00:00:59")
        self.assertEqual(format_duration(3661), "01:01:01")
        self.assertEqual(format_duration(-5), "00:00:00")

    def test_format_pace(self) -> None:
        self.assertEqual(format_pace(0, 1.0), "--:--")
        self.assertEqual(format_pace(600, 0.0), "--:--")
        self.assertEqual(format_pace(600, 0.001), "--:--")
        self.assertEqual(format_pace(360, 1.0), "6:00")
        self.assertEqual(format_pace(600, 2.0), "5:00")
        # Rounding seconds must carry into minutes.
        self.assertEqual(format_pace(359.9, 1.0), "6:00")

    def test_goal_progress_and_calories(self) -> None:
        self.assertEqual(goal_percent(0, 10000), 0)
        self.assertEqual(goal_percent(5000, 10000), 50)
        self.assertEqual(goal_percent(12000, 10000), 100)
        self.assertEqual(ring_progress(25000, 10000), 1.0)
        self.assertEqual(ring_progress(10, 0), 0.0)
        self.assertEqual(estimate_calories(10000), 420)
        self.assertEqual(estimate_calories(0), 0)

    def test_coordinate_formatting(self) -> None:
        self.assertEqual(
            format_coordinates(50.6842, 7.6415),
            "Lat: 50.68420° N · Lon: 7.64150° E",
        )
        self.assertEqual(
            format_coordinates(-33.8688, -151.2093),
            "Lat: 33.86880° S · Lon: 151.20930° W",
        )
        self.assertEqual(format_coordinates(None, 7.0), "Lat: -- · Lon: --")
        self.assertEqual(format_coord_pair(50.6842, 7.6415), "50.68420, 7.64150")
        self.assertEqual(format_coord_pair(None, None), "--, --")

    def test_step_detector_threshold_cooldown_and_reset(self) -> None:
        detector = StepDetector(threshold=1.6, cooldown_sec=0.35)
        # Resting magnitude below threshold -> no step.
        self.assertFalse(detector.feed(0.2, 0.2, 0.2, now=0.0))
        # Peak above threshold -> step.
        self.assertTrue(detector.feed(1.0, 1.0, 1.0, now=0.1))
        # Another peak inside cooldown is ignored.
        self.assertFalse(detector.feed(2.0, 0.0, 0.0, now=0.3))
        # After cooldown a new step is counted.
        self.assertTrue(detector.feed(2.0, 0.0, 0.0, now=0.5))
        detector.reset()
        self.assertTrue(detector.feed(2.0, 0.0, 0.0, now=0.6))

    def test_step_detector_threshold_change(self) -> None:
        detector = StepDetector(threshold=2.0)
        self.assertFalse(detector.feed(1.9, 0, 0, now=0.0))
        detector.threshold = 1.5
        self.assertTrue(detector.feed(1.9, 0, 0, now=0.5))


class StorageTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.store = SessionStore(self.root)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def _session(self, sid: str = "run_20261223_084205") -> SessionSnapshot:
        return SessionSnapshot(
            session_id=sid,
            created_at="2026-12-23T08:42:05",
            points=[
                TrackPoint(
                    timestamp="08:42:05",
                    steps=12,
                    delta_steps=12,
                    lat=50.68423,
                    lon=7.64151,
                    accuracy_m=4.2,
                    cum_distance_km=0.0,
                    altitude_m=248.0,
                ),
                TrackPoint(
                    timestamp="08:42:10",
                    steps=21,
                    delta_steps=9,
                    lat=50.68431,
                    lon=7.64162,
                    accuracy_m=3.8,
                    cum_distance_km=0.012,
                    altitude_m=251.0,
                ),
                TrackPoint(
                    timestamp="08:42:15",
                    steps=21,
                    delta_steps=0,
                    lat=None,
                    lon=None,
                    accuracy_m=None,
                    cum_distance_km=0.012,
                ),
            ],
            total_steps=21,
            total_distance_km=0.012,
            duration_sec=10,
        )

    def test_save_and_load_roundtrip(self) -> None:
        session = self._session()
        path = self.store.save_session(session)
        self.assertEqual(path, self.root / "tracker_sessions" / f"{session.session_id}.json")
        loaded = self.store.load_session(session.session_id)
        self.assertIsNotNone(loaded)
        assert loaded is not None
        self.assertEqual(loaded.session_id, session.session_id)
        self.assertEqual(loaded.total_steps, 21)
        self.assertEqual(loaded.total_distance_km, 0.012)
        self.assertEqual(loaded.duration_sec, 10)
        self.assertEqual(len(loaded.points), 3)
        self.assertEqual(loaded.points[0].lat, 50.68423)
        self.assertEqual(loaded.points[0].altitude_m, 248.0)
        self.assertIsNone(loaded.points[2].lat)
        self.assertIsNone(loaded.points[2].altitude_m)

    def test_load_missing_or_corrupt_returns_none(self) -> None:
        self.assertIsNone(self.store.load_session("does_not_exist"))
        bad = self.store.json_path("broken")
        bad.write_text("{not valid json", encoding="utf-8")
        self.assertIsNone(self.store.load_session("broken"))

    def test_list_sessions_sorted_newest_first_and_skips_corrupt(self) -> None:
        old = self._session("run_20261222_080000")
        old.created_at = "2026-12-22T08:00:00"
        new = self._session("run_20261223_090000")
        new.created_at = "2026-12-23T09:00:00"
        self.store.save_session(old)
        self.store.save_session(new)
        self.store.json_path("corrupt").write_text("[]", encoding="utf-8")
        listed = self.store.list_sessions()
        self.assertEqual(
            [s.session_id for s in listed],
            ["run_20261223_090000", "run_20261222_080000"],
        )

    def test_unique_session_id(self) -> None:
        now = datetime(2026, 12, 23, 8, 42, 5)
        first = self.store.unique_session_id(now)
        self.assertEqual(first, "run_20261223_084205")
        self.store.save_session(self._session(first))
        second = self.store.unique_session_id(now)
        self.assertEqual(second, "run_20261223_084205_2")
        self.store.csv_path(second).write_text("x", encoding="utf-8")
        third = self.store.unique_session_id(now)
        self.assertEqual(third, "run_20261223_084205_3")

    def test_csv_export_format_bom_delimiter_header(self) -> None:
        session = self._session()
        self.store.save_session(session)
        path = self.store.write_csv(session)
        raw = path.read_bytes()
        self.assertTrue(raw.startswith(b"\xef\xbb\xbf"))
        text = raw.decode("utf-8-sig")
        lines = text.strip().splitlines()
        self.assertEqual(lines[0], ";".join(CSV_HEADER))
        self.assertEqual(
            lines[1],
            "run_20261223_084205;08:42:05;12;12;50.684230;7.641510;4.2;0.0000",
        )
        self.assertEqual(
            lines[2],
            "run_20261223_084205;08:42:10;21;9;50.684310;7.641620;3.8;0.0120",
        )
        self.assertEqual(
            lines[3],
            "run_20261223_084205;08:42:15;21;0;;;;0.0120",
        )

    def test_export_csv_by_id(self) -> None:
        session = self._session()
        self.store.save_session(session)
        path = self.store.export_csv(session.session_id)
        self.assertIsNotNone(path)
        self.assertTrue(path and path.exists())
        self.assertIsNone(self.store.export_csv("missing"))

    def test_clear_all_removes_json_and_csv_only(self) -> None:
        session = self._session()
        self.store.save_session(session)
        self.store.write_csv(session)
        other = self.root / "settings.json"
        other.write_text("{}", encoding="utf-8")
        removed = self.store.clear_all()
        self.assertEqual(removed, 1)
        self.assertEqual(list(self.store.sessions_dir.iterdir()), [])
        self.assertTrue(other.exists())

    def test_settings_roundtrip_and_missing(self) -> None:
        self.assertEqual(load_settings(self.root), {})
        values = {"threshold": 1.8, "interval_sec": 10.0, "goal": 12000}
        save_settings(self.root, values)
        self.assertEqual(load_settings(self.root), values)
        (self.root / "settings.json").write_text("{broken", encoding="utf-8")
        self.assertEqual(load_settings(self.root), {})

    def test_old_session_defaults(self) -> None:
        payload = {
            "session_id": "legacy",
            "created_at": "2026-01-01T00:00:00",
            "points": [
                {
                    "timestamp": "10:00:00",
                    "steps": 5,
                    "delta_steps": 5,
                    "lat": None,
                    "lon": None,
                    "accuracy_m": None,
                    "cum_distance_km": 0.0,
                }
            ],
        }
        loaded = SessionSnapshot.from_dict(payload)
        self.assertEqual(loaded.total_steps, 5)
        self.assertEqual(loaded.duration_sec, 0)
        self.assertEqual(loaded.points[0].steps, 5)
        self.assertIsNone(loaded.points[0].altitude_m)


class _FakePage:
    def __init__(self) -> None:
        self.services: list = []
        self.updated = 0
        self.added: list = []
        self.dialogs: list = []

    def add(self, *controls) -> None:
        self.added.extend(controls)

    def update(self) -> None:
        self.updated += 1

    def show_dialog(self, dialog) -> None:
        self.dialogs.append(dialog)

    def pop_dialog(self):
        return self.dialogs.pop() if self.dialogs else None


class _FakeGeolocator:
    def __init__(self) -> None:
        self.positions: list[SimpleNamespace] = []
        self.requests = 0
        self.service_enabled = True
        self.status = fg.GeolocatorPermissionStatus.ALWAYS
        self.configuration = None
        self.on_position_change = None
        self.position_calls = 0

    async def is_location_service_enabled(self) -> bool:
        return self.service_enabled

    async def get_permission_status(self):
        return self.status

    async def request_permission(self):
        self.requests += 1
        self.status = fg.GeolocatorPermissionStatus.WHILE_IN_USE
        return self.status

    async def get_current_position(self):
        self.position_calls += 1
        if self.positions:
            return self.positions.pop(0)
        return None

    def emit_position(self, position: SimpleNamespace) -> None:
        handler = self.on_position_change
        if callable(handler):
            handler(SimpleNamespace(position=position))


class _FakeWakelock:
    def __init__(self) -> None:
        self.enabled = False

    async def enable(self) -> None:
        self.enabled = True

    async def disable(self) -> None:
        self.enabled = False


class ForegroundServiceTests(unittest.TestCase):
    def test_configuration_is_flattened_for_flet_geolocator_dart_parser(self) -> None:
        config = build_foreground_location_configuration(5.0, "recording")
        self.assertEqual(config["accuracy"], "best")
        self.assertEqual(config["distance_filter"], 0)
        self.assertEqual(config["interval_duration"].milliseconds, 5000)
        self.assertEqual(
            config["foreground_notification_title"], NOTIFICATION_TITLE
        )
        self.assertEqual(
            config["foreground_notification_text"], RECORDING_NOTIFICATION_TEXT
        )
        self.assertEqual(
            config["foreground_notification_channel_name"],
            NOTIFICATION_CHANNEL_NAME,
        )
        self.assertTrue(config["foreground_notification_set_ongoing"])
        self.assertTrue(config["foreground_notification_enable_wake_lock"])
        # Dart's parseLocationSettings() reads flat keys; nested config would be ignored.
        self.assertNotIn("foreground_notification_config", config)

    def test_lifecycle_start_pause_resume_stop(self) -> None:
        geo = _FakeGeolocator()
        service = ForegroundService()

        service.start(geo, 5.0)
        self.assertEqual(service.status, "recording")
        self.assertIsInstance(geo.configuration, dict)
        self.assertEqual(
            geo.configuration["foreground_notification_text"],
            RECORDING_NOTIFICATION_TEXT,
        )
        self.assertTrue(callable(geo.on_position_change))

        position = SimpleNamespace(
            latitude=50.6842, longitude=7.6415, accuracy=4.0, altitude=248.0
        )
        geo.emit_position(position)
        self.assertIs(service.latest_fresh_position(), position)

        service.pause(geo)
        self.assertEqual(service.status, "paused")
        self.assertEqual(
            geo.configuration["foreground_notification_text"],
            PAUSED_NOTIFICATION_TEXT,
        )
        self.assertTrue(callable(geo.on_position_change))

        service.resume(geo)
        self.assertEqual(service.status, "recording")
        self.assertEqual(
            geo.configuration["foreground_notification_text"],
            RECORDING_NOTIFICATION_TEXT,
        )

        service.stop(geo)
        self.assertEqual(service.status, "stopped")
        self.assertIsNone(geo.configuration)
        self.assertIsNone(geo.on_position_change)
        self.assertIsNone(service.latest_fresh_position())


class ManifestTests(unittest.TestCase):
    def test_foreground_service_permissions_declared_and_internet_disabled(self) -> None:
        pyproject = Path(__file__).resolve().parents[1] / "pyproject.toml"
        with pyproject.open("rb") as handle:
            config = tomllib.load(handle)
        permissions = config["tool"]["flet"]["android"]["permission"]

        self.assertIs(permissions.get("android.permission.FOREGROUND_SERVICE"), True)
        self.assertIs(
            permissions.get("android.permission.FOREGROUND_SERVICE_LOCATION"), True
        )
        self.assertIs(permissions.get("android.permission.ACCESS_FINE_LOCATION"), True)
        self.assertIs(permissions.get("android.permission.ACCESS_COARSE_LOCATION"), True)
        self.assertIs(permissions.get("android.permission.WAKE_LOCK"), True)
        self.assertIs(permissions.get("android.permission.POST_NOTIFICATIONS"), True)
        self.assertIs(permissions.get("android.permission.INTERNET"), False)


class AppLifecycleTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.page = _FakePage()
        self.store = SessionStore(self.root)
        self.app = StepCounterApp(self.page, self.store, {})
        self.geo = _FakeGeolocator()
        self.wake = _FakeWakelock()
        self.app.geolocator = self.geo
        self.app.wakelock = self.wake
        # Drop the tasks that _on_start creates when we drive snapshots manually.
        self.steps: list[tuple[float, float, float]] = [
            (2.0, 0.0, 0.0),
            (2.0, 0.0, 0.0),
            (0.1, 0.1, 0.1),
            (2.0, 0.0, 0.0),
            (2.0, 0.0, 0.0),
        ]

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def _feed_steps(self, count: int) -> None:
        for _ in range(count):
            self.app.detector.last_step_time = -1e9
            reading = SimpleNamespace(x=2.0, y=0.0, z=0.0)
            self.app._on_accel_reading(reading)

    async def _cancel_loops(self) -> None:
        for attr in ("loop_task", "ticker_task"):
            task = getattr(self.app, attr)
            if task is not None and not task.done():
                task.cancel()
                with contextlib.suppress(asyncio.CancelledError):
                    await task
            setattr(self.app, attr, None)

    async def test_full_start_pause_resume_stop_persists_json_and_csv(self) -> None:
        self.assertEqual(self.app.status, "idle")
        self.assertTrue(self.app.pause_btn.disabled)
        self.assertTrue(self.app.stop_btn.disabled)

        await self.app._on_start(None)
        await self._cancel_loops()
        self.assertEqual(self.app.status, "recording")
        self.assertTrue(self.app.start_btn.disabled)
        self.assertFalse(self.app.pause_btn.disabled)
        self.assertFalse(self.app.stop_btn.disabled)
        self.assertTrue(self.wake.enabled)
        self.assertTrue(self.app.user_accel.enabled)
        self.assertEqual(self.app.foreground.status, "recording")
        self.assertEqual(
            self.geo.configuration["foreground_notification_text"],
            RECORDING_NOTIFICATION_TEXT,
        )
        self.assertTrue(callable(self.geo.on_position_change))
        self.assertTrue(self.app.session_id.startswith("run_"))
        self.assertIn("Recording locally", self.app.toast_text.value)

        self._feed_steps(3)
        self.assertEqual(self.app.steps, 3)
        self.assertEqual(self.app.ring_steps.value, "3")
        self.assertEqual(self.app.calories_text.value, "0 kcal")

        self.geo.positions.append(
            SimpleNamespace(
                latitude=50.68420,
                longitude=7.64150,
                accuracy=4.0,
                altitude=248.0,
            )
        )
        self.app.started_monotonic -= 65
        await self.app._take_snapshot()
        self.assertEqual(len(self.app.points), 1)
        self.assertEqual(self.app.points[0].steps, 3)
        self.assertEqual(self.app.points[0].delta_steps, 3)
        self.assertEqual(self.app.distance_km, 0.0)
        self.assertIn("50.68420° N", self.app.gps_coords_text.value)
        self.assertIn("Accuracy: ±4.0 m", self.app.gps_acc_text.value)
        self.assertEqual(self.app.gps_alt_text.value, "Altitude: 248 m")
        self.assertTrue(self.store.json_path(self.app.session_id).exists())

        self._feed_steps(2)
        self.geo.positions.append(
            SimpleNamespace(
                latitude=50.68490,
                longitude=7.64260,
                accuracy=3.8,
                altitude=251.0,
            )
        )
        await self.app._take_snapshot()
        self.assertEqual(len(self.app.points), 2)
        self.assertEqual(self.app.points[1].steps, 5)
        self.assertEqual(self.app.points[1].delta_steps, 2)
        self.assertGreater(self.app.distance_km, 0.1)
        self.assertLess(self.app.distance_km, 0.2)
        self.assertEqual(self.app.distance_text.value, f"{self.app.distance_km:.2f} km")

        # Pause holds sampling and step accumulation.
        await self.app._on_pause(None)
        self.assertEqual(self.app.status, "paused")
        self.assertEqual(self.app.foreground.status, "paused")
        self.assertEqual(
            self.geo.configuration["foreground_notification_text"],
            PAUSED_NOTIFICATION_TEXT,
        )
        self.assertEqual(self.app.status_label.value, "PAUSED")
        self.assertEqual(self.app.start_btn.content, "Resume")
        self.assertFalse(self.app.start_btn.disabled)
        self.assertTrue(self.app.pause_btn.disabled)
        self.assertFalse(self.app.stop_btn.disabled)
        self._feed_steps(4)
        self.assertEqual(self.app.steps, 5)
        await self.app._take_snapshot()
        self.assertEqual(len(self.app.points), 2)

        # Resume via Start/Resume keeps the same session.
        session_id = self.app.session_id
        await self.app._on_start(None)
        self.assertEqual(self.app.status, "recording")
        self.assertEqual(self.app.foreground.status, "recording")
        self.assertEqual(
            self.geo.configuration["foreground_notification_text"],
            RECORDING_NOTIFICATION_TEXT,
        )
        self.assertEqual(self.app.session_id, session_id)
        self.assertTrue(self.app.start_btn.disabled)
        self.assertFalse(self.app.pause_btn.disabled)

        await self.app._on_stop(None)
        self.assertEqual(self.app.status, "idle")
        self.assertEqual(self.app.foreground.status, "stopped")
        self.assertIsNone(self.geo.configuration)
        self.assertIsNone(self.geo.on_position_change)
        self.assertIsNone(self.app.loop_task)
        self.assertIsNone(self.app.ticker_task)
        self.assertFalse(self.wake.enabled)
        self.assertFalse(self.app.user_accel.enabled)
        self.assertFalse(self.app.start_btn.disabled)
        self.assertTrue(self.app.pause_btn.disabled)
        self.assertTrue(self.app.stop_btn.disabled)
        self.assertIn("Saved locally", self.app.toast_text.value)

        json_path = self.store.json_path(session_id)
        csv_path = self.store.csv_path(session_id)
        self.assertTrue(json_path.exists())
        self.assertTrue(csv_path.exists())
        saved = self.store.load_session(session_id)
        self.assertIsNotNone(saved)
        assert saved is not None
        self.assertEqual(saved.total_steps, 5)
        self.assertEqual(len(saved.points), 2)
        self.assertGreaterEqual(saved.duration_sec, 65)
        # Dropdown and history reflect the new local session.
        option_keys = [option.key for option in self.app.picker_dropdown.options]
        self.assertIn(session_id, option_keys)
        self.assertIn("1 session stored locally", self.app.history_count.value)
        self.assertGreater(len(self.app.snapshot_list.controls), 0)
        self.assertNotIn("No snapshot", self.app.stats_total_steps.value)
        self.assertEqual(self.app.stats_total_steps.value, "5 steps")

        raw = csv_path.read_bytes()
        self.assertTrue(raw.startswith(b"\xef\xbb\xbf"))
        lines = raw.decode("utf-8-sig").strip().splitlines()
        self.assertEqual(len(lines), 3)
        self.assertTrue(lines[1].startswith(f"{session_id};"))

    async def test_start_blocked_when_gps_service_disabled(self) -> None:
        self.geo.service_enabled = False
        await self.app._on_start(None)
        self.assertEqual(self.app.status, "idle")
        self.assertFalse(self.app.user_accel.enabled)
        self.assertFalse(self.wake.enabled)
        self.assertIn("Location service is off", self.app.toast_text.value)

    async def test_request_permission_when_denied(self) -> None:
        self.geo.status = fg.GeolocatorPermissionStatus.DENIED
        ready = await self.app._ensure_location_ready()
        self.assertTrue(ready)
        self.assertEqual(self.geo.requests, 1)

    async def test_permission_denied_forever_blocks_start(self) -> None:
        self.geo.status = fg.GeolocatorPermissionStatus.DENIED_FOREVER
        await self.app._on_start(None)
        self.assertEqual(self.app.status, "idle")
        self.assertIn("Location permission denied", self.app.toast_text.value)

    async def test_gps_error_still_records_checkpoint_with_empty_coords(self) -> None:
        self.geo.positions.append(RuntimeError("no fix"))
        # _take_snapshot expects awaitable result; make the fake raise.
        async def raise_error():
            raise RuntimeError("no fix")
        self.geo.get_current_position = raise_error  # type: ignore[method-assign]
        await self.app._on_start(None)
        await self._cancel_loops()
        await self.app._take_snapshot()
        self.assertEqual(len(self.app.points), 1)
        self.assertIsNone(self.app.points[0].lat)
        self.assertIsNone(self.app.points[0].lon)
        self.assertIn("waiting for fix", self.app.gps_coords_text.value)
        await self.app._on_stop(None)
        saved = self.store.load_session(self.app.session_id)
        self.assertIsNotNone(saved)
        assert saved is not None
        self.assertEqual(len(saved.points), 1)
        self.assertIsNone(saved.points[0].lat)

    async def test_inaccurate_gps_does_not_add_distance_and_export_selected(self) -> None:
        await self.app._on_start(None)
        await self._cancel_loops()
        self.geo.positions.append(
            SimpleNamespace(
                latitude=50.68420, longitude=7.64150, accuracy=5.0, altitude=248.0
            )
        )
        await self.app._take_snapshot()
        self.geo.positions.append(
            SimpleNamespace(
                latitude=51.0, longitude=8.0, accuracy=100.0, altitude=200.0
            )
        )
        await self.app._take_snapshot()
        # Accuracy above 30 m: checkpoint logged but no distance added.
        self.assertEqual(self.app.distance_km, 0.0)
        self.assertEqual(len(self.app.points), 2)
        await self.app._on_stop(None)
        sid = self.app.session_id
        path = self.store.export_csv(sid)
        self.assertIsNotNone(path)
        self.assertTrue(path and path.exists())

    async def test_clear_all_dialog_and_confirmation(self) -> None:
        await self.app._on_start(None)
        await self._cancel_loops()
        await self.app._take_snapshot()
        await self.app._on_stop(None)
        self.assertTrue(self.store.list_sessions())

        self.app._on_clear_all(None)
        self.assertEqual(len(self.page.dialogs), 1)
        self.app._confirm_clear_all(None)
        self.assertEqual(self.store.list_sessions(), [])
        self.assertIn("Deleted", self.app.toast_text.value)
        self.assertIn("0 sessions stored locally", self.app.history_count.value)
        self.assertEqual(self.app.picker_dropdown.value, "current")

    async def test_clear_all_blocked_while_recording(self) -> None:
        await self.app._on_start(None)
        await self._cancel_loops()
        self.app._on_clear_all(None)
        self.assertEqual(self.page.dialogs, [])
        self.assertIn("Stop the current run", self.app.toast_text.value)
        self.app.status = "idle"

    async def test_stream_position_feeds_snapshot_without_polling(self) -> None:
        await self.app._on_start(None)
        await self._cancel_loops()
        position = SimpleNamespace(
            latitude=50.6842, longitude=7.6415, accuracy=4.0, altitude=248.0
        )
        self.geo.emit_position(position)
        calls_before = self.geo.position_calls

        await self.app._take_snapshot()

        self.assertEqual(self.geo.position_calls, calls_before)
        self.assertEqual(len(self.app.points), 1)
        self.assertEqual(self.app.points[0].lat, 50.6842)
        self.assertEqual(self.app.points[0].lon, 7.6415)
        self.assertEqual(self.app.points[0].altitude_m, 248.0)
        await self.app._on_stop(None)

    async def test_settings_handlers_update_state_and_persist(self) -> None:
        self.app._on_threshold_change(SimpleNamespace(control=SimpleNamespace(value=2.14)))
        self.assertEqual(self.app.threshold, 2.14)
        self.assertEqual(self.app.detector.threshold, 2.14)
        self.assertEqual(self.app.threshold_label.value, "2.14 m/s²")

        self.app._on_interval_change(SimpleNamespace(control=SimpleNamespace(value="10")))
        self.assertEqual(self.app.interval_sec, 10.0)
        self.assertIn("Every 10s", self.app.gps_interval_text.value)

        self.app._on_goal_change(SimpleNamespace(control=SimpleNamespace(value=12600)))
        self.assertEqual(self.app.goal, 12500)
        self.assertEqual(self.app.goal_label.value, "12,500")

        stored = load_settings(self.root)
        self.assertEqual(stored["threshold"], 2.14)
        self.assertEqual(stored["interval_sec"], 10.0)
        self.assertEqual(stored["goal"], 12500)


if __name__ == "__main__":
    unittest.main()
