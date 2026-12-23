---
type: Feature
title: Hardware-Schrittzähler (TYPE_STEP_COUNTER)
description: Dokumentierte Folgeoption: Ersetzung oder Ergänzung der UserAccelerometer-Peak-Erkennung durch Androids OS-Step-Counter.
tags: [features, android, sensoren, offen]
status: offen
priority: mittel
generated: { by: "opencode/hy4-flash-free", at: 2026-12-23T07:55:00Z }
sources:
  - id: pdf
    title: Flet Sensor Overview (Step accuracy on Android)
    path: "../../Flet Sensor Overview.pdf"
  - id: readme
    title: README.md (Hinweis zu UserAccelerometer)
    path: "../../README.md"
---

# Ziel

Die Schrittgenauigkeit verbessern, indem Androids hardwaregestützter `TYPE_STEP_COUNTER` statt der beschleunigungsbasierten Peak-Erkennung verwendet wird.

# Umsetzung

*Noch nicht umgesetzt.* Der PDF-Vertrag weist ausdrücklich darauf hin, dass Flet keinen OS-Pedometer-Service bereitstellt und dafür eine native Flutter-/Flet-Erweiterung bzw. ein Platform-Channel nötig ist; `ACTIVITY_RECOGNITION` wäre auf Android 10+ zu deklarieren.

# Akzeptanzkriterien (Vorschlag für die Planung)

- Schrittzählung nutzt `TYPE_STEP_COUNTER` mit korrekter Differenzbildung gegenüber dem Startwert des Laufs.
- `ACTIVITY_RECOGNITION`-Berechtigung wird zur Laufzeit angefragt; Fallback auf `StepDetector` bei fehlender Hardwareunterstützung.
- Bestehendes `TrackPoint`-Format und CSV-Export bleiben kompatibel.

# Zugehörige User Stories & Aufgaben

- [US-2: Schritte erkennen und Schwellwert kalibrieren](/projekt/user-stories/us-2.md)
- [A14: Hardware-Schrittzähler](/aufgaben/a14-os-schrittzaehler.md)
