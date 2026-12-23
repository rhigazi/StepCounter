---
type: User Story
title: US-6: Läufe lokal speichern und nach Neustart ansehen
description: Atomare JSON-Persistenz pro Lauf im privaten App-Dokumentverzeichnis.
story_status: umgesetzt
priority: hoch
---

# Story

Als Nutzer möchte ich, dass abgeschlossene und laufende Läufe nur auf meinem Telefon gespeichert werden und auch nach dem Schließen der App erhalten bleiben, damit ich meine Historie nicht verliere.

# Akzeptanzkriterien

- Jeder Snapshot wird atomar in `<App-Dokumente>/tracker_sessions/<session_id>.json` geschrieben (Desktop-Fallback `./tracker_data/`).
- `SessionSnapshot` enthält `session_id`, `created_at`, `total_steps`, `total_distance_km`, `duration_sec` und `points`.
- Nach App-Neustart listet `list_sessions()` alle gültigen JSON-Dateien neueste zuerst; korrupte Dateien werden übersprungen.
- IDs `run_YYYYMMDD_HHMMSS` sind eindeutig (Kollisionsuffix `_2`, `_3`, …).

# Technische Hinweise

[Technische Spec](/projekt/technische-spec.md): Datenmodell, `SessionStore`. Aufgabe: [A2](/aufgaben/a2-datenmodell-und-speicherung.md).
