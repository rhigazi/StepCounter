---
type: Specification
title: Technische Spec — Step & GPS Tracker
description: Architektur, Technologien, Datenmodell, Schnittstellen, Build-/Start-/Test-Befehle und nicht-funktionale Anforderungen des umgesetzten Flet-Trackers.
tags: [projekt, spezifikation, architektur, flet, android]
status: aktuell
priority: hoch
generated: { by: "opencode/hy4-flash-free", at: 2026-12-23T07:55:00Z }
sources:
  - id: pyproject
    title: pyproject.toml
    path: "../../../pyproject.toml"
  - id: app
    title: src/tracker/app.py
    path: "../../../src/tracker/app.py"
  - id: logic
    title: src/tracker/logic.py
    path: "../../../src/tracker/logic.py"
  - id: models
    title: src/tracker/models.py
    path: "../../../src/tracker/models.py"
  - id: storage
    title: src/tracker/storage.py
    path: "../../../src/tracker/storage.py"
  - id: readme
    title: README.md
    path: "../../../README.md"
  - id: notebook
    title: StepCounter.ipynb
    path: "../../../StepCounter.ipynb"
---

# Überblick

Offline-First-Anwendung in Python/Flet für Android zur Aufzeichnung von Schritten und GPS-Positionen. Einzige Datenquelle sind Gerätesensoren (`UserAccelerometer`, `Geolocator`); alle Ausgaben bleiben im privaten App-Speicher. Die UI bildet das [Android-Mockup](../../../Step%20%26%20GPS%20Tracker%20Android%20Mockup.html) nach (dunkle Material-3-Palette, vier Tabs: `tracker`, `history`, `statistics`, `settings`).

# Architektur

```text
src/main.py                 ft.run(main) → StepCounterApp.create(page)
src/tracker/
├── app.py                  StepCounterApp: UI, Zustandsmaschine, Sensor-/Sampling-Loops
├── foreground.py           Android-Foreground-Service-Lifecycle über Geolocator-Stream
├── logic.py                UI-freie Logik: StepDetector, Haversine, Formatierung, Metriken
├── models.py               TrackPoint, SessionSnapshot (JSON-Serialisierung/Validierung)
└── storage.py              SessionStore (JSON/CSV, atomare Writes), load/save_settings
```

- **Zustandsmaschine in `StepCounterApp`:** `status` ∈ `idle | recording | paused`. `Start` setzt Session-ID (`run_YYYYMMDD_HHMMSS`), Zähler und `detector` zurück, prüft GPS-Berechtigung/Dienst, aktiviert `Wakelock` + `UserAccelerometer`, startet den Android-Foreground-Service (`ForegroundService.start`) und `_sample_loop()` sowie `_ticker_loop()` (0,25 s Dauer-Update). `Pause` hält Sampling und Schrittzählung an und setzt die Benachrichtigung auf „pausiert"; `Resume` (Start-Button) setzt denselben Lauf fort, verrechnet die Pausenzeit und stellt die Aufzeichnungs-Benachrichtigung wieder her, `Stop` beendet den Foreground-Service, wartet auf abgebrochene Tasks und finalisiert JSON + CSV.
- **Schrittzählung:** `UserAccelerometer` mit 100 ms Intervall → `_on_accel_reading()` → `StepDetector.feed(x, y, z)`. detektiert einen Schritt bei Betrag `√(x²+y²+z²) > threshold` und Abstand ≥ `cooldown_sec` zum letzten Schritt (Default 1,6 m/s², 0,35 s).
- **Sampling:** `_sample_loop()` ruft im konfigurierten Intervall `_take_snapshot()` auf; GPS-Fehler sind nicht-fatal (Snapshot mit leeren Koordinaten). `_ticker_loop()` aktualisiert die Dauer unabhängig vom GPS-Intervall.
- **Persistenz:** Jeder Snapshot wird atomar als JSON gespeichert (`tmp` + `replace`), sodass ein abgebrochener Prozess keine halbe Datei hinterlässt. `Stop` schreibt zusätzlich die CSV.
- **Services werden in `page.services` gehalten** (`Geolocator`, `Wakelock`, `UserAccelerometer`, `Clipboard`, `StoragePaths`), damit sie nicht vorzeitig disposed werden. Der `ForegroundService` nutzt denselben `Geolocator`-Positionsstream (`on_position_change`) als Android-Foreground-Service.

# Technologien & Werkzeuge

| Zweck | Technologie |
|---|---|
| UI & Packaging | `flet==1.1.4`, Dark Theme, Material-3-Farben aus dem Mockup |
| GPS / Berechtigungen / Hintergrund | `flet-geolocator==1.1.4` (`Geolocator`-Positionsstream mit `foregroundNotificationConfig`, `GeolocatorPermissionStatus`) |
| Bewegungssensor | `ft.UserAccelerometer`, `ft.UserAccelerometerReadingEvent`, `ft.SensorErrorEvent` |
| Bildschirm/CPU wach halten | Android-Foreground-Service via Geolocator-Stream (Notification + PARTIAL_WAKE_LOCK), zusätzlich `ft.Wakelock` (best effort) |
| Lokaler Speicher | `ft.StoragePaths().get_application_documents_directory()`, `pathlib`, `json`, `csv` |
| Tests | `unittest` (31 Tests, `tests/test_tracker.py`), UI-freie Logik + Lifecycle mit Fake-Services inkl. Foreground-Service und Manifest |
| Build | `flet build apk`, alternativ Google Colab über `StepCounter.ipynb` (JDK 17, `flet[all]==1.1.4`) |

# Build-, Start- & Test-Befehle

```bash
# Abhängigkeiten
uv sync

# Tests (31 Tests, ~0,4 s)
PYTHONPATH=src python3 -m unittest discover -s tests -v
# bzw. uv run python -m unittest discover -s tests -v

# Lokales UI-Preview (Desktop/Web, mit flet-desktop bzw. flet-web)
uv run flet run src/main.py
uv run flet run src/main.py --web --port 8550

# Android-Release-APK (Ergebnis: build/apk/stepcounter.apk)
uv run flet build apk          # bzw. flet build apk --verbose --yes in Colab
```

Hinweis: Bei deaktiviertem `INTERNET` funktioniert `flet run --android` (Hot Reload über USB) nicht; für USB-Debugging die Permission temporär auf `true` setzen und für den Release-Build wieder deaktivieren. In Colab wird das Repository über ein `GITHUB_TOKEN`-Secret geklont, JDK 17 installiert und `build/apk/stepcounter.apk` heruntergeladen. Ein gebautes APK liegt im Arbeitsstand unter `build/apk/stepcounter.apk` (144,9 MB, SHA1-Datei vorhanden).

# Datenmodell

## `TrackPoint` (`src/tracker/models.py`)

| Feld | Typ | Bedeutung |
|---|---|---|
| `timestamp` | `str` | Uhrzeit des Snapshots (`%H:%M:%S`) |
| `steps` | `int` | kumulierte Schritte seit Start |
| `delta_steps` | `int` | Schritte seit dem vorherigen Snapshot |
| `lat`, `lon` | `float \| None` | GPS-Koordinaten (können bei fehlendem Fix leer sein) |
| `accuracy_m` | `float \| None` | GPS-Genauigkeit in Metern |
| `cum_distance_km` | `float` | kumulierte Haversine-Distanz in km |
| `altitude_m` | `float \| None` | Höhe in Metern (JSON + Telemetrie, nicht in CSV-Spalten) |

`from_dict()` übernimmt Default-Werte für ältere Sessions und toleriert fehlerhafte/leere Zahlenfelder.

## `SessionSnapshot` (`src/tracker/models.py`)

`session_id` (`run_YYYYMMDD_HHMMSS`, bei Kollision `_2`, `_3`, …), `created_at` (ISO-8601-Sekunden), `points: list[TrackPoint]`, `total_steps`, `total_distance_km`, `duration_sec`.

## Dateiformate (`src/tracker/storage.py`)

- `<Speicher>/tracker_sessions/<session_id>.json` — `SessionSnapshot.to_dict()` (indent=2, UTF-8, atomar geschrieben).
- `<Speicher>/tracker_sessions/<session_id>.csv` — UTF-8 mit BOM (`\xef\xbb\xbf`), Trennzeichen `;`, Header:
  `session_id;timestamp;steps;delta_steps;lat;lon;accuracy_m;cum_distance_km`
  Koordinaten 6 Nachkommastellen, Genauigkeit 1, Distanz 4; fehlende GPS-Werte werden als leeres Feld geschrieben.
- `<Speicher>/settings.json` — `{ "threshold": float, "interval_sec": float, "goal": int }`, atomar geschrieben; bei Fehler bleibt die Aufzeichnung funktionsfähig.

## Default-Parameter (`src/tracker/logic.py`)

`DEFAULT_STEP_THRESHOLD = 1.6`, `DEFAULT_STEP_COOLDOWN_SEC = 0.35`, `DEFAULT_SAMPLE_INTERVAL_SEC = 5.0`, `DEFAULT_MAX_ACCURACY_M = 30.0`, `DEFAULT_GOAL_STEPS = 10_000`, `EARTH_RADIUS_KM = 6371.0`. Kalibrierbereiche: Schwelle 0,8–3,2 m/s², Intervall 2–30 s (UI-Optionen 2/5/10/15/30 s), Tagesziel 2.000–25.000 in 500er-Schritten.

# Schnittstellen

## Android-Manifest (`pyproject.toml`, `[tool.flet.android.permission]`)

`ACCESS_FINE_LOCATION = true`, `ACCESS_COARSE_LOCATION = true`, `WAKE_LOCK = true`, `FOREGROUND_SERVICE = true`, `FOREGROUND_SERVICE_LOCATION = true`, `POST_NOTIFICATIONS = true`, `INTERNET = false`. App-Metadaten: `org = "local.personal"`, `product = "StepCounter"`.

## Geräte-/Plattform-API

- `_ensure_location_ready()`: prüft `is_location_service_enabled()`, `get_permission_status()` / `request_permission()`; bei `DENIED` oder `DENIED_FOREVER` wird der Start mit klarer Meldung blockiert. Bei Ausnahme (z. B. Desktop-Preview) erfolgt Fallback „Tracking steps only".
- `ForegroundService` (`src/tracker/foreground.py`): baut die flache `flet-geolocator`-Konfiguration (`foreground_notification_title/text/channel_name`, `set_ongoing`, `enable_wake_lock`, `interval_duration`) und setzt `Geolocator.configuration`/`on_position_change` bei `start`, `pause`, `resume`, `stop`. Der Positionsstream startet damit Android's Foreground-Service (`foregroundServiceType="location"`), `pause` ändert nur den Benachrichtigungstext, `stop` entfernt Handler+Konfiguration und beendet den Dienst.
- `_take_snapshot()` nutzt bevorzugt einen frischen Stream-Fix (`latest_fresh_position()`, Alter ≤ 1,5 Intervalle) und fällt sonst auf `get_current_position()` zurück.
- `get_current_position()` liefert `latitude`, `longitude`, `accuracy`, `altitude`; Fixes mit `accuracy > 30 m` oder `accuracy is None` werden für die Distanzsumme ignoriert, aber im Snapshot dokumentiert.
- Haversine: `2 · R · asin(√a)` zwischen aufeinanderfolgenden gültigen Fixes; `last_valid_gps` wird nur bei gültigem Fix aktualisiert.
- Metriken (`logic.py`): `format_duration` (HH:MM:SS), `format_pace` (min/km, `--:--` unter 0,01 km), `estimate_calories` (`0,042 kcal/Schritt`), `ring_progress`/`goal_percent` (Ziel 10.000, anpassbar), `format_coordinates`, `format_coord_pair`.

## Export / UI-Aktionen

- Session-CSV einzeln (`_on_export_session_csv`), alle CSV (`_on_export_all_csv`), JSON-Vorschau (`_on_inspect_session`), JSON in Zwischenablage (`_on_copy_json`), `Clear All` mit modalem Bestätigungsdialog (nur im `idle`-Zustand).
- Dateien werden ausschließlich lokal geschrieben; zum Transfer auf den PC dienen USB/MTP oder `adb` (`run-as <applicationId>` bei debugfähigem Build).

# Nicht-funktionale Anforderungen

- **Datenschutz / Offline:** kein Netzwerkzugriff, keine Cloud, keine Accounts, keine Telemetrie, keine Karten-Tiles; `INTERNET` im Manifest deaktiviert.
- **Robustheit:** atomare Dateischreibvorgänge; korrupte/fehlende JSON-Dateien werden übersprungen statt die App zu brechen; GPS- und Sensorfehler sind nicht-fatal; leere Sessions erzeugen keine Dateien.
- **Akku / Zuverlässigkeit:** Während `recording`/`paused` läuft ein sichtbarer Android-Foreground-Service über den `flet-geolocator`-Positionsstream (dauerhafte Benachrichtigung, `pause` passt den Text an, `stop` beendet ihn); zusätzlich `Wakelock` und Hinweis auf Android-Akku-Einstellung „Uneingeschränkt". Android 13+ benötigt die Benachrichtigungs-Berechtigung (`POST_NOTIFICATIONS`).
- **Bedienbarkeit:** große Buttons, dunkles Theme, Pause/Resume ohne Datenverlust, Status-Toasts bei Fehlern und Erfolgen.
- **Testbarkeit:** reine Logik UI-unabhängig in `logic.py`; `test_tracker.py` deckt Logik, Storage, CSV, Lifecycle, Foreground-Service-Lifecycle, Stream-Fix und Manifest-Permissions ab (31 Tests grün).

# Bekannte Grenzen

- Der Langzeitnachweis für den Foreground-Service (30 Minuten mit gesperrtem Display, T2) ist geräteabhängig und steht noch aus; der Dienst wird durch `flet-geolocator`/Android bei Prozess-Kill oder entzogener Benachrichtigungsberechtigung (Android 13+) begrenzt.
- `UserAccelerometer`-Peak-Zählung ist genäherungsbasiert (Tasche/Halterung beeinflusst Genauigkeit); kein Hardware-`TYPE_STEP_COUNTER`.
- Kein Karten-View (Online-Tiles würden die Offline-Garantie verletzen); Statistics zeigt nur Diagramme.
- CSV enthält bewusst keine Höhenspalte (Höhe nur in JSON und GPS-Telemetrie).
- Export landet im privaten App-Verzeichnis, nicht automatisch in Android „Downloads" oder im Teilen-Dialog.

Diese Punkte sind als [Offene Features](/features.md) für die systematische Weiterentwicklung erfasst.
