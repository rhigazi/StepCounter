---
type: Task
title: "A2: Datenmodell & lokale Speicherung"
description: TrackPoint, SessionSnapshot und SessionStore mit atomarer JSON-Speicherung, Settings und Clear All implementieren.
task_status: abgeschlossen
phase: 8 Abgeschlossen
priority: hoch
assigned_to: coder
user_story: /projekt/user-stories/us-6.md
feature: /features/lokale-persistenz.md
generated: { by: "opencode/hy4-flash-free", at: 2026-12-23T07:55:00Z }
---

# Ziel

Alle Aufzeichnungen ausschließlich lokal, robust gegen Abbrüche und korrupte Dateien speichern und über App-Neustarts hinweg verfügbar machen.

# Akzeptanzkriterien

- **AK-1:** `TrackPoint` enthält `timestamp`, `steps`, `delta_steps`, `lat`, `lon`, `accuracy_m`, `cum_distance_km`, `altitude_m`; `from_dict()` toleriert fehlende/leere Werte und alte Sessions.
- **AK-2:** `SessionSnapshot` serialisiert `session_id`, `created_at`, `total_steps`, `total_distance_km`, `duration_sec`, `points`.
- **AK-3:** `SessionStore` schreibt atomar (tmp + `replace`), erzeugt eindeutige IDs `run_YYYYMMDD_HHMMSS` (`_2`, …), listet Sessions neueste zuerst und überspringt korrupte JSON.
- **AK-4:** `load_settings`/`save_settings` speichern `{threshold, interval_sec, goal}` in `settings.json`; `clear_all()` entfernt JSON-, CSV- und tmp-Dateien.

# Testfälle (TDD)

- **T1:** `save_session` → `load_session` liefert identische Felder; `session_json` ist gültiges JSON.
- **T2:** Fehlende/corrupt-Datei → `load_session` liefert `None`, `list_sessions` überspringt sie.
- **T3:** Zwei Aufrufe von `unique_session_id(now)` mit gleichem Zeitpunkt liefern unterschiedliche IDs.
- **T4:** `save_settings` → `load_settings` Roundtrip; bei fehlender Datei `{}`.
- **T5:** `clear_all()` entfernt nur Dateien im `tracker_sessions`-Ordner und liefert die Anzahl gelöschter JSON-Dateien.

# Kontext

[Technische Spec](/projekt/technische-spec.md): Datenmodell, `SessionStore`. Speicherort: `ft.StoragePaths().get_application_documents_directory()`, Desktop-Fallback `./tracker_data/`.

# Betroffene Dateien

`src/tracker/models.py`, `src/tracker/storage.py`, `tests/test_tracker.py`

# Ergebnisse

- **2026-12-23 (Ist-Stand übernommen):** Modelle und Store vollständig umgesetzt; `StorageTests` (10 Tests) und `test_old_session_defaults` grün im Gesamtlauf (27/27 OK).
