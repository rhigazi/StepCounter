---
type: User Story
title: US-1: Aufzeichnung starten, pausieren, fortsetzen und stoppen
description: Lifecycle-Steuerung der Tracking-Session über Start/Pause/Resume/Stop mit GPS-Guard und Wakelock.
story_status: umgesetzt
priority: hoch
---

# Story

Als Nutzer möchte ich eine Aufzeichnung mit einem Startknopf beginnen, sie bei Bedarf pausieren und fortsetzen und sie mit Stop abschließen, damit ich nur die gewünschten Laufabschnitte erfasse.

# Akzeptanzkriterien

- `Start` prüft Android-Standortdienst und Berechtigung (`DENIED`/`DENIED_FOREVER` blockieren mit klarer Meldung), erzeugt eine eindeutige Session-ID, aktiviert `UserAccelerometer` und `Wakelock` und startet Sampling- und Dauer-Loop.
- `Pause` hält Schrittzählung und Snapshot-Sampling an, ohne den Lauf zu verwerfen; `Resume` über den Start-Button setzt denselben Lauf fort und zählt Pausenzeit nicht in die Dauer.
- `Stop` beendet beide Loops, deaktiviert Sensor und Wakelock und speichert bei vorhandenen Snapshots JSON + CSV; leere Läufe erzeugen keine Dateien.
- Ungenaue oder fehlende GPS-Dienste führen nicht zum Absturz (Fallback „Tracking steps only").

# Technische Hinweise

[Technische Spec](/projekt/technische-spec.md): Architektur (Zustandsmaschine), Schnittstellen (`_ensure_location_ready`, `_on_start`, `_on_pause`, `_on_stop`). Aufgabe: [A3](/aufgaben/a3-tracking-lifecycle.md).
