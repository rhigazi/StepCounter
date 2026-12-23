---
type: User Story
title: US-2: Schritte erkennen und Schwellwert kalibrieren
description: Schrittzählung aus UserAccelerometer-Messwerten mit Schwellwert und Cooldown.
story_status: umgesetzt
priority: hoch
---

# Story

Als Nutzer möchte ich, dass die App meine Schritte automatisch zählt und den Empfindlichkeits-Schwellwert an Tasche oder Armband anpassen kann, damit die Zählung ohne externes Gerät funktioniert.

# Akzeptanzkriterien

- `UserAccelerometer` liefert Messwerte mit 100 ms Intervall; ein Schritt wird bei Magnitude > Schwellwert (Default 1,6 m/s²) und Cooldown ≥ 0,35 s gezählt.
- Der Schwellwert ist zur Laufzeit im Bereich 0,8–3,2 m/s² einstellbar und wird sofort auf den Detektor angewendet.
- Sensorfehler (`SensorErrorEvent`) werden als Warnung angezeigt, ohne die Aufzeichnung zu beenden.
- Kumulierte Schritte (`steps`) und Delta seit letztem Snapshot (`delta_steps`) werden in jedem Snapshot mitgeführt.

# Technische Hinweise

[Technische Spec](/projekt/technische-spec.md): `StepDetector`, `DEFAULT_STEP_THRESHOLD`, `DEFAULT_STEP_COOLDOWN_SEC`. Aufgabe: [A4](/aufgaben/a4-schritterkennung.md).
