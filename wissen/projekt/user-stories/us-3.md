---
type: User Story
title: US-3: GPS-Position und Genauigkeit periodisch erfassen
description: Regelmäßige GPS-Snapshots mit Koordinaten, Genauigkeit und Höhe über flet-geolocator.
story_status: umgesetzt
priority: hoch
---

# Story

Als Nutzer möchte ich, dass in regelmäßigen Abständen meine GPS-Koordinaten erfasst werden, damit ich meinen Weg später nachvollziehen kann.

# Akzeptanzkriterien

- Im eingestellten Intervall wird `get_current_position()` aufgerufen und `lat`, `lon`, `accuracy_m`, `altitude_m` im Snapshot gespeichert.
- GPS-Fehler oder fehlender Fix sind nicht-fatal: der Snapshot wird mit leeren Koordinaten erfasst und die UI zeigt einen verständlichen Hinweis.
- Die GPS-Telemetrie zeigt Koordinaten, Genauigkeit (`±… m`), Höhe und Intervall live an.

# Technische Hinweise

[Technische Spec](/projekt/technische-spec.md): Schnittstellen (`get_current_position`), Datenmodell (`TrackPoint`). Aufgabe: [A5](/aufgaben/a5-gps-sampling-und-distanz.md).
