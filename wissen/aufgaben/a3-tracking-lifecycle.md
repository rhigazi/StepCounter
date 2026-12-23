---
type: Task
title: "A3: Tracking-Lifecycle"
description: Zustandsmaschine idle/recording/paused mit GPS-Guard, Wakelock, Sensor-Lifecycle und Dauerzählung umsetzen.
task_status: abgeschlossen
phase: 8 Abgeschlossen
priority: hoch
assigned_to: coder
user_story: /projekt/user-stories/us-1.md
feature: /features/tracking-lifecycle.md
generated: { by: "opencode/hy4-flash-free", at: 2026-12-23T07:55:00Z }
---

# Ziel

Start, Pause, Resume und Stop einer Aufzeichnung mit korrekter Ressourcenverwaltung und verständlichen Fehlermeldungen bei fehlender GPS-Freigabe.

# Akzeptanzkriterien

- **AK-1:** Ohne aktiven Standortdienst oder bei `DENIED`/`DENIED_FOREVER` startet keine Aufzeichnung; Toast mit Handlungsanweisung.
- **AK-2:** `Start` erzeugt Session-ID/Zeitstempel, setzt Zähler + `StepDetector` zurück, aktiviert `Wakelock` + `UserAccelerometer`, startet `_sample_loop` und `_ticker_loop`.
- **AK-3:** `Pause`/`Resume` erhalten denselben Lauf; Pausendauer wird nicht zur `duration_sec` gezählt.
- **AK-4:** `Stop` bricht beide Tasks ab, deaktiviert Sensor/Wakelock und speichert JSON + CSV nur bei vorhandenen Snapshots.

# Testfälle (TDD)

- **T1:** Start → Pause → Resume → Stop erzeugt genau eine JSON- und eine CSV-Datei mit konsistenter Dauer.
- **T2:** `is_location_service_enabled() == False` → kein Start, Status bleibt `idle`.
- **T3:** `get_permission_status() == DENIED`, danach `request_permission() == DENIED_FOREVER` → kein Start.
- **T4:** Stop ohne Snapshots → keine Dateien, Toast „No snapshots recorded".

# Kontext

[Technische Spec](/projekt/technische-spec.md): Architektur, Schnittstellen. Services müssen in `page.services` gehalten werden (PDF: „Retain all Flet service instances").

# Betroffene Dateien

`src/tracker/app.py`, `tests/test_tracker.py`

# Ergebnisse

- **2026-12-23 (Ist-Stand übernommen):** Lifecycle und GPS-Guard umgesetzt; `test_full_start_pause_resume_stop_persists_json_and_csv`, `test_start_blocked_when_gps_service_disabled`, `test_request_permission_when_denied`, `test_permission_denied_forever_blocks_start` und `test_gps_error_still_records_checkpoint_with_empty_coords` grün.
