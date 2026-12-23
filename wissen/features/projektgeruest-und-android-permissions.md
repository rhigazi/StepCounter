---
type: Feature
title: Projektgerüst, Abhängigkeiten & Android-Permissions
description: Flet-Projektstruktur, gepinnte Abhängigkeiten, Android-Manifest-Berechtigungen mit deaktiviertem INTERNET und Einstiegspunkt.
tags: [features, android, flet, offline-first]
status: umgesetzt
priority: hoch
generated: { by: "opencode/hy4-flash-free", at: 2026-12-23T07:55:00Z }
sources:
  - id: pyproject
    title: pyproject.toml
    path: "../../pyproject.toml"
  - id: main
    title: src/main.py
    path: "../../src/main.py"
---

# Ziel

Ein lauffähiges Flet-Projekt für Android mit exakt den benötigten Berechtigungen und ohne Netzwerkrecht als technische Offline-Garantie.

# Umsetzung

- `pyproject.toml`: `stepcounter` 0.1.0, Python ≥ 3.11, `flet==1.1.4`, `flet-geolocator==1.1.4`, Dev-Gruppe `flet-cli==1.1.4`; `[tool.flet]` `org = "local.personal"`, `product = "StepCounter"`, `[tool.flet.app] path = "src"`.
- `[tool.flet.android.permission]`: `ACCESS_FINE_LOCATION = true`, `ACCESS_COARSE_LOCATION = true`, `WAKE_LOCK = true`, `INTERNET = false`.
- `src/main.py` startet `ft.run(main)`; `StepCounterApp.create()` konfiguriert Dark-Theme, löst `ft.StoragePaths()` auf und übergibt `SessionStore` + `settings.json`.

# Akzeptanzkriterien

- `INTERNET` ist im Manifest explizit `false`; es gibt keine HTTP-/Tile-Anfragen.
- Android-Position und Wakelock sind deklariert; Paket-ID ist `local.personal.stepcounter`.
- Einstiegspunkt startet die App sowohl auf Android als auch im Desktop-/Web-Preview.

# Zugehörige Aufgaben

- [A1: Projektgerüst, Abhängigkeiten & Android-Permissions](/aufgaben/a1-projektgeruest-und-permissions.md)
