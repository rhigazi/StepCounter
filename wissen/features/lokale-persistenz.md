---
type: Feature
title: Datenmodell & lokale JSON-Persistenz
description: TrackPoint und SessionSnapshot mit Validierung sowie atomare JSON-Speicherung je Lauf im privaten App-Verzeichnis.
tags: [features, speicherung, json, offline-first]
status: umgesetzt
priority: hoch
generated: { by: "opencode/hy4-flash-free", at: 2026-12-23T07:55:00Z }
sources:
  - id: models
    title: src/tracker/models.py
    path: "../../src/tracker/models.py"
  - id: storage
    title: src/tracker/storage.py
    path: "../../src/tracker/storage.py"
---

# Ziel

Jede Aufzeichnung zuverlässig und ausschließlich lokal speichern, sodass Läufe App-Neustarts überleben und fehlerhafte Dateien die App nicht beschädigen.

# Umsetzung

- `TrackPoint` (9 Felder inkl. `altitude_m`) und `SessionSnapshot` (6 Felder inkl. `points`) mit `to_dict()`/`from_dict()` und toleranter Konvertierung optionaler Zahlen.
- `SessionStore` unter `<App-Dokumente>/tracker_sessions/` (Desktop-Fallback `./tracker_data/`): `save_session`, `load_session`, `list_sessions` (neueste zuerst, korrupte Dateien übersprungen), `unique_session_id` (`run_YYYYMMDD_HHMMSS` + Kollisionssuffix).
- Atomare Writes über temporäre Datei + `replace` bei jedem Snapshot; `clear_all()` entfernt JSON, CSV und temporäre Dateien.

# Akzeptanzkriterien

- JSON-Roundtrip ohne Datenverlust; Default-Werte für ältere Sessions; eindeutige IDs.
- Absturz während des Schreibens hinterlässt keine halbe Session-Datei.
- Kein Zugriff auf Cloud, Netzwerk oder geteilten externen Speicher.

# Zugehörige User Stories & Aufgaben

- [US-6: Läufe lokal speichern und nach Neustart ansehen](/projekt/user-stories/us-6.md)
- [A2: Datenmodell & lokale Speicherung](/aufgaben/a2-datenmodell-und-speicherung.md)
