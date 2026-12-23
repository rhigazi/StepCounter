---
type: Task
title: "A6: Live-Dashboard"
description: Tracker-Tab mit Schritt-Ring, Metriken, GPS-Telemetrie, Aktionsbuttons, Navigation und Snapshot-Log nach Mockup bauen.
task_status: abgeschlossen
phase: 8 Abgeschlossen
priority: hoch
assigned_to: coder
user_story: /projekt/user-stories/us-5.md
feature: /features/live-dashboard.md
generated: { by: "opencode/hy4-flash-free", at: 2026-12-23T07:55:00Z }
---

# Ziel

Die Oberfläche des [Android-Mockups](../../Step%20%26%20GPS%20Tracker%20Android%20Mockup.html) in Flet umsetzen: alle Live-Werte und Snapshots jederzeit sichtbar.

# Akzeptanzkriterien

- **AK-1:** Vier Tabs (`tracker`, `history`, `statistics`, `settings`) über `ft.NavigationBar`; dunkle Material-3-Palette aus dem Mockup.
- **AK-2:** Schritt-Ring mit Zielfortschritt, Karten für Distanz, Dauer, Pace, Kalorien; GPS-Telemetrie mit Koordinaten, Genauigkeit, Höhe, Intervall.
- **AK-3:** Start/Pause/Stop-Buttons, Status-Badge, Toast-Banner, Session-Picker und Snapshot-Liste (neueste zuerst), nach Stop bleibt der Lauf sichtbar.

# Testfälle (TDD)

- **T1:** `format_duration`, `format_pace`, `estimate_calories`, `ring_progress`, `goal_percent`, `format_coordinates`, `format_coord_pair` liefern die erwarteten Strings/Grenzwerte.
- **T2 (UI-Szenario):** Start → Snapshot-Log füllt sich; Pause → Status `PAUSED`; Stop → Log bleibt sichtbar; Tab-Wechsel funktioniert.

# Kontext

[Android-Mockup](../../Step%20%26%20GPS%20Tracker%20Android%20Mockup.html), [Technische Spec](/projekt/technische-spec.md): UI-Aufbau und Formatierer.

# Betroffene Dateien

`src/tracker/app.py`, `src/tracker/logic.py`, `tests/test_tracker.py`

# Ergebnisse

- **2026-12-23 (Ist-Stand übernommen):** UI und Formatierer vollständig umgesetzt; Formatierungs- und Lifecycle-Tests (u. a. `test_format_duration`, `test_format_pace`, `test_goal_progress_and_calories`, `test_coordinate_formatting`) grün. UI-Szenario mit Moli-Browser wurde in dieser Dokumentationssession nicht erneut durchgespielt.
