---
type: User Story
title: US-4: Zurückgelegte Distanz per Haversine berechnen
description: Kumulierte Gangdistanz aus aufeinanderfolgenden GPS-Fixes mit Genauigkeitsfilter.
story_status: umgesetzt
priority: hoch
---

# Story

Als Nutzer möchte ich die zurückgelegte Strecke in Kilometern sehen, damit ich den Erfolg meines Laufs neben der Schrittzahl einschätzen kann.

# Akzeptanzkriterien

- Die Distanz zwischen aufeinanderfolgenden gültigen GPS-Fixes wird per Haversine-Formel (R = 6371 km) berechnet und aufsummiert.
- Fixes mit `accuracy_m > 30 m` oder ohne Genauigkeitsangabe werden für die Distanz ignoriert; `last_valid_gps` bleibt unverändert.
- `cum_distance_km` wird je Snapshot, in der Live-Anzeige und in der Session-Zusammenfassung ausgewiesen.

# Technische Hinweise

[Technische Spec](/projekt/technische-spec.md): `haversine_km`, `DEFAULT_MAX_ACCURACY_M`. Aufgabe: [A5](/aufgaben/a5-gps-sampling-und-distanz.md).
