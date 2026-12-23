---
type: Task
title: "A5: GPS-Sampling & Haversine-Distanz"
description: Periodische GPS-Snapshots mit Genauigkeitsfilter, Haversine-Distanzsumme und fehlertoleranter Telemetrie umsetzen.
task_status: abgeschlossen
phase: 8 Abgeschlossen
priority: hoch
assigned_to: coder
user_story: /projekt/user-stories/us-3.md
feature: /features/gps-telemetrie-und-distanz.md
generated: { by: "opencode/hy4-flash-free", at: 2026-12-23T07:55:00Z }
---

# Ziel

Position, Genauigkeit, Höhe und kumulierte Distanz in regelmäßigen Intervallen erfassen, ohne dass GPS-Störungen die Aufzeichnung abbrechen.

# Akzeptanzkriterien

- **AK-1:** `_take_snapshot()` speichert `lat`, `lon`, `accuracy_m`, `altitude_m`, `steps`, `delta_steps`, `cum_distance_km`, `timestamp` im `TrackPoint`.
- **AK-2:** `haversine_km()` mit R = 6371 km summiert nur Fixes mit `accuracy is None` oder `accuracy <= 30 m`; `last_valid_gps` wird nur bei gültigem Fix gesetzt.
- **AK-3:** GPS-Ausnahme oder fehlender Fix → Snapshot mit leeren Koordinaten, Statusmeldung, Loop läuft weiter.

# Testfälle (TDD)

- **T1:** `haversine_km(lat, lon, lat, lon) == 0`; bekannte kurze Strecke liefert erwarteten km-Wert.
- **T2:** Zwei GPS-Fixes mit `accuracy > 30 m` ändern `cum_distance_km` nicht, werden aber im Snapshot dokumentiert.
- **T3:** `get_current_position()` wirft Ausnahme → `TrackPoint` mit `lat=None, lon=None`, kein Abbruch.

# Kontext

[Technische Spec](/projekt/technische-spec.md): `haversine_km`, `DEFAULT_MAX_ACCURACY_M`, `get_current_position()`. [Flet Sensor Overview](../../Flet%20Sensor%20Overview.pdf): Accuracy-Filter 30 m, Haversine.

# Betroffene Dateien

`src/tracker/logic.py`, `src/tracker/app.py`, `tests/test_tracker.py`

# Ergebnisse

- **2026-12-23 (Ist-Stand übernommen):** Sampling, Filter und Telemetrie umgesetzt; `test_haversine_*`, `test_gps_error_still_records_checkpoint_with_empty_coords` und `test_inaccurate_gps_does_not_add_distance_and_export_selected` grün.
