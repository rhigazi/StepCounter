---
type: Task
title: "A9: Statistiken & Diagramme"
description: Statistics-Tab mit Delta-Schritte-Balkendiagramm und kumulierter Distanzkurve ohne externe Bibliotheken umsetzen.
task_status: abgeschlossen
phase: 8 Abgeschlossen
priority: mittel
assigned_to: coder
user_story: /projekt/user-stories/us-9.md
feature: /features/statistiken.md
generated: { by: "opencode/hy4-flash-free", at: 2026-12-23T07:55:00Z }
---

# Ziel

Schrittverteilung und Distanzverlauf des aktuellen oder zuletzt gespeicherten Laufs lokal visualisieren.

# Akzeptanzkriterien

- **AK-1:** Anzeige von Gesamtschritten und Gesamtdistanz; Quelle ist der aktive Lauf, sonst der neueste gespeicherte Lauf.
- **AK-2:** SVG-Balkendiagramm der `delta_steps` der letzten 14 Snapshots; Canvas-Linie über `cum_distance_km` ab 2 Snapshots.
- **AK-3:** Bei fehlenden Daten erscheinen Platzhaltertexte; keine Online-Ressourcen.

# Testfälle (TDD)

- **T1:** Leere Liste → Platzhalter „No snapshot data yet" und „Record at least 2 GPS snapshots…".
- **T2:** Mehrere Snapshots → Balkenanzahl = `min(14, len(points))`, Distanzkurve hat einen Punkt je Snapshot.
- **T3 (UI-Szenario):** Tab „Statistics" nach einem Lauf öffnen → beide Diagramme und Gesamtwerte sichtbar.

# Kontext

[Android-Mockup](../../Step%20%26%20GPS%20Tracker%20Android%20Mockup.html) (Statistics-Tab), [Technische Spec](/projekt/technische-spec.md): `_refresh_statistics`, `_build_steps_chart`, `_build_distance_chart`.

# Betroffene Dateien

`src/tracker/app.py`

# Ergebnisse

- **2026-12-23 (Ist-Stand übernommen):** Diagramme und Platzhalter umgesetzt; Aktivierung beim Tab-Wechsel und nach Stop implementiert. Kein separates Moli-Szenario in dieser Dokumentationssession ausgeführt.
