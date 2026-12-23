---
type: Task
title: "A13: Native Hintergrundzuverlässigkeit"
description: Android-Foreground-Service für zuverlässige GPS-/Sensor-Aufzeichnung bei gesperrtem Display evaluieren und umsetzen.
task_status: offen
phase: 2 Planung
priority: mittel
assigned_to: coder
user_story: /projekt/user-stories/us-11.md
feature: /features/native-foreground-service.md
generated: { by: "opencode/hy4-flash-free", at: 2026-12-23T07:55:00Z }
freigabe: true
---

# Ziel

Die Aufzeichnung auch bei längerem Lauf mit ausgeschaltetem Bildschirm und aktiver Akku-Optimierung ohne Snapshot-Lücken fortsetzen.

# Akzeptanzkriterien

- **AK-1:** Während `recording` läuft ein sichtbarer Android-Foreground-Service (Benachrichtigung); bei `Pause` wird er angepasst, bei `Stop` zuverlässig beendet.
- **AK-2:** Bei gesperrtem Display bleibt die Snapshot-Folge über einen definierten Testzeitraum (> 30 min) lückenlos.
- **AK-3:** Keine Netzwerk-/Cloud-Abhängigkeit; `FOREGROUND_SERVICE` und ggf. `FOREGROUND_SERVICE_LOCATION` werden in `pyproject.toml` deklariert; bestehende JSON-/CSV-Formate bleiben unverändert.
- **AK-4:** Bewusst offen: Die Entscheidung für eine konkrete Plugin-/Platform-Channel-Architektur trifft der `planner` in der Planungsphase (keine neue Abhängigkeit ohne Ansage).

# Testfälle (TDD)

- **T1:** Service-Lifecycle-Unit-Test: `start` → Benachrichtigung aktiv, `pause` → Status `paused`, `stop` → Dienst beendet, keine hängenden Tasks.
- **T2:** Integration auf realem Android-Gerät: 30-min-Lauf mit gesperrtem Display, benachbarte Snapshot-Zeitstempel innerhalb `interval_sec + Toleranz`.
- **T3:** Manifest-Test: deklarierte Foreground-Service-Permissions vorhanden, `INTERNET` weiterhin `false`.

# Kontext

[Flet Sensor Overview](../../Flet%20Sensor%20Overview.pdf): „Background execution" und „Screen-off vs. Wakelock"; [README.md](../../README.md): „Bekannte Grenzen / Hinweise"; [Technische Spec](/projekt/technische-spec.md). Der aktuelle MVP nutzt `Wakelock` + Akku-Einstellung „Uneingeschränkt".

# Betroffene Dateien

`pyproject.toml`, `src/tracker/app.py`, ggf. neue Android-/Plugin-Module, `tests/test_tracker.py`, `README.md`, [Technische Spec](/projekt/technische-spec.md)

# Ergebnisse

*Noch nicht umgesetzt.*
