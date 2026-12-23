---
type: Task
title: "A15: Offline-Kartenansicht"
description: Kartendarstellung des aufgezeichneten Wegs ausschließlich mit lokal gecachten Tiles oder rein vektorieller Zeichnung umsetzen.
task_status: offen
phase: 2 Planung
priority: niedrig
assigned_to: coder
user_story: /projekt/user-stories/us-12.md
feature: /features/offline-kartenansicht.md
generated: { by: "opencode/hy4-flash-free", at: 2026-12-23T07:55:00Z }
---

# Ziel

Den Weg eines Laufs visuell auf einer Karte darstellen, ohne dass zur Laufzeit irgendeine Netzwerk-/Tile-Anfrage entsteht.

# Akzeptanzkriterien

- **AK-1:** Die Ansicht zeichnet die GPS-Punkte aus `SessionSnapshot.points` als Linie/Pfade; Kartenuntergrund kommt ausschließlich aus lokal mitgelieferten/gecachten Daten oder entfällt zugunsten einer reinen Vektoransicht.
- **AK-2:** `android.permission.INTERNET` bleibt `false`; zur Laufzeit finden keine HTTP-Anfragen statt (Netzwerk-Sperre/Proxy-Test).
- **AK-3:** Bestehende Tabs, JSON-/CSV-Formate und 27 Tests bleiben unverändert; die Ansicht ist optional zuschaltbar.

# Testfälle (TDD)

- **T1:** Umwandlung `(lat, lon)` → lokale Canvas-/SVG-Koordinaten für eine bekannte Punktmenge liefert deterministische, im sichtbaren Bereich liegende Koordinaten.
- **T2:** Ohne GPS-Punkte erscheint ein Platzhalter; mit ≥ 2 Punkten wird eine Polyline gezeichnet.
- **T3:** Manifest-Test: `INTERNET == false`, keine externen Tile-URLs im Code.

# Kontext

[Flet Sensor Overview](../../Flet%20Sensor%20Overview.pdf): „Map tiles caveat — tile requests do hit a tile server's IP log unless you use pre-cached/offline tiles"; [README.md](../../README.md): „Kein Karten-View".

# Betroffene Dateien

`src/tracker/app.py`, ggf. lokale Tile-/Vektor-Ressourcen, `pyproject.toml`, `tests/test_tracker.py`, `README.md`, [Technische Spec](/projekt/technische-spec.md)

# Ergebnisse

*Noch nicht umgesetzt.*
