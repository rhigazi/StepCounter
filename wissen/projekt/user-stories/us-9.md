---
type: User Story
title: US-9: Statistiken pro Lauf ansehen
description: Statistics-Tab mit Balkendiagramm der Delta-Schritte und kumulierter Distanzkurve.
story_status: umgesetzt
priority: mittel
---

# Story

Als Nutzer möchte ich die Verteilung meiner Schritte und den Streckenverlauf grafisch sehen, damit ich das Tempo eines Laufs einschätzen kann.

# Akzeptanzkriterien

- Statistics zeigt Gesamtschritte und Gesamtdistanz des aktuellen Laufs (oder des zuletzt gespeicherten Laufs, falls kein Lauf aktiv ist).
- Balkendiagramm: `delta_steps` der letzten 14 Snapshots; Distanzkurve: kumulierte `cum_distance_km` über alle Snapshots.
- Ohne Daten erscheinen verständliche Platzhalter; ab < 2 Snapshots wird die Kurve nicht gezeichnet.

# Technische Hinweise

[Technische Spec](/projekt/technische-spec.md): `_refresh_statistics`, `_build_steps_chart`, `_build_distance_chart`. Aufgabe: [A9](/aufgaben/a9-statistiken.md).
