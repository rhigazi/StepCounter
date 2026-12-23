---
type: Feature
title: GPS-Telemetrie & Haversine-Distanz
description: Periodische GPS-Fixes mit Genauigkeits-, Höhen- und Distanzberechnung bei fehlertoleranter Aufzeichnung.
tags: [features, gps, distanz, haversine]
status: umgesetzt
priority: hoch
generated: { by: "opencode/hy4-flash-free", at: 2026-12-23T07:55:00Z }
sources:
  - id: logic
    title: src/tracker/logic.py
    path: "../../src/tracker/logic.py"
  - id: app
    title: src/tracker/app.py
    path: "../../src/tracker/app.py"
---

# Ziel

Position, Genauigkeit, Höhe und zurückgelegte Strecke periodisch erfassen und auch bei ungenauen oder ausbleibenden GPS-Fixes brauchbare Snapshots liefern.

# Umsetzung

- `_take_snapshot()` ruft `geolocator.get_current_position()`; speichert `lat`, `lon`, `accuracy_m`, `altitude_m` im `TrackPoint` und aktualisiert die Telemetrie-Anzeige.
- `haversine_km()` (R = 6371 km) summiert die Distanz nur zwischen gültigen aufeinanderfolgenden Fixes; `accuracy is None` oder `accuracy > DEFAULT_MAX_ACCURACY_M` (30 m) werden für `last_valid_gps` ignoriert.
- GPS-Ausnahmen werden abgefangen: Snapshot mit leeren Koordinaten plus Statusmeldung „GPS: waiting for fix…".

# Akzeptanzkriterien

- Snapshots enthalten Koordinaten, Genauigkeit, Höhe, Schritte, Delta und kumulierte Distanz.
- Ungenaue Fixes (> 30 m) erhöhen die Distanz nicht; GPS-Fehler führen nicht zum Abbruch.

# Zugehörige User Stories & Aufgaben

- [US-3: GPS-Position und Genauigkeit periodisch erfassen](/projekt/user-stories/us-3.md)
- [US-4: Zurückgelegte Distanz per Haversine berechnen](/projekt/user-stories/us-4.md)
- [A5: GPS-Sampling & Haversine-Distanz](/aufgaben/a5-gps-sampling-und-distanz.md)
