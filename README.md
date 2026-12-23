# Step & GPS Tracker (Offline-First, Android/Flet)

Persönlicher Bewegungs- und Schrittzähler für Android, gebaut mit **Python + Flet**.
Alle Daten bleiben lokal auf dem Gerät: **kein Cloud-Sync, kein Account, keine Telemetrie, kein Backend**.

## Funktionen

- **Start / Pause / Resume / Stop** über große, gut erreichbare Buttons
- **Schrittzählung** über `UserAccelerometer` (Schwellwert + 350 ms Cooldown gegen Doppelzählung)
- **GPS-Telemetrie** über `flet-geolocator`: Koordinaten, Genauigkeit, Höhe, Intervall
- **Hintergrundzuverlässigkeit**: Während der Aufzeichnung hält ein sichtbarer Android-Foreground-Service (Positionsstream von `flet-geolocator`, ohne neue Abhängigkeit) GPS und Aufzeichnung bei gesperrtem Display aktiv; `Pause` passt die Benachrichtigung an, `Stop` beendet den Dienst zuverlässig
- **Distanz** zwischen aufeinanderfolgenden GPS-Fixes per Haversine-Formel; ungenaue Fixes (> 30 m) werden für die Distanz ignoriert
- **Periodische Snapshots** mit Zeitstempel, Schritten, Delta-Schritten, Koordinaten, Genauigkeit und kumulierter Distanz
- **Lokale Speicherung** als JSON pro Lauf: `<App-Dokumente>/tracker_sessions/run_YYYYMMDD_HHMMSS.json`
- **CSV-Export** (UTF-8 BOM, `;`-Trennzeichen, Excel-/LibreOffice-freundlich): `<...>/tracker_sessions/<session_id>.csv`
- **History-Tab**: gespeicherte Läufe, JSON-Vorschau, CSV-Export pro Lauf, „Export all“, „Clear All“ mit Bestätigungsdialog
- **Statistics-Tab**: Balkendiagramm (Delta-Schritte pro Snapshot) und Distanzkurve
- **Settings-Tab**: Schwellwert, Sample-Intervall (2–30 s) und Tagesziel; Einstellungen werden lokal in `settings.json` gemerkt
- **Live-Anzeige** von Distanz, Dauer, Pace, Kalorien und Schritt-Ring (Ziel 10.000 Schritte, anpassbar)
- **Pause** setzt Sampling und Schrittaufzeichnung aus; **Resume** über den Start-Button setzt denselben Lauf fort

## Datenschutz / Offline

- Die Android-Berechtigung `android.permission.INTERNET` ist in `pyproject.toml` **explizit deaktiviert**.
- Es gibt keine HTTP-Aufrufe, keine Karten-Tiles, keine Abstimmung mit Servern.
- Gespeichert wird ausschließlich im privaten App-Dokumentverzeichnis (bzw. beim Desktop-Preview in `./tracker_data/`).
- Der CSV-Export landet ebenfalls lokal im App-Verzeichnis. Zum Herausholen auf den PC:
  - USB/MTP: Dateien aus dem App-Ordner kopieren (falls sichtbar), oder
  - per ADB bei Debug-fähigem Build: `adb shell run-as <applicationId> ls files/tracker_sessions` bzw. `adb exec-out run-as <applicationId> cat files/tracker_sessions/<datei>.csv > datei.csv`
  - oder in Android über „Dateien“/Teilen-Dialog, je nach Gerät und App-Konfiguration.

> Hinweis: Ist `INTERNET` deaktiviert, funktioniert `flet run --android` (Hot Reload über USB) ggf. nicht. Für Debugging den Eintrag in `pyproject.toml` kurzzeitig auf `true` setzen und für den finalen Build wieder entfernen/deaktivieren.

## Projektstruktur

```
StepCounter/
├── pyproject.toml          # Abhängigkeiten, Flet-Metadaten, Android-Berechtigungen
├── src/
│   ├── main.py             # Einstiegspunkt (ft.run)
│   └── tracker/
│       ├── app.py          # Flet-UI, Zustandsmaschine, Sensor-/GPS-Loop
│       ├── foreground.py   # Android-Foreground-Service-Lifecycle (Geolocator-Stream)
│       ├── logic.py        # Haversine, Pace, Kalorien, StepDetector (UI-frei)
│       ├── models.py       # TrackPoint, SessionSnapshot (JSON-Serialisierung)
│       └── storage.py      # JSON/CSV-Speicherung, Settings, Clear All
├── tests/
│   └── test_tracker.py     # Unit- + Lifecycle-Tests (31 Tests)
├── StepCounter.ipynb       # Google-Colab-Notebook: APK bauen und herunterladen
├── Flet Sensor Overview.pdf
└── Step & GPS Tracker Android Mockup.html
```

## Entwicklung

Voraussetzungen: Python 3.11+, [`uv`](https://docs.astral.sh/uv/).

```bash
uv sync                      # .venv anlegen, Abhängigkeiten installieren
uv run python -m unittest discover -s tests -v
```

Für ein lokales UI-Preview auf dem Rechner (nicht nötig für den Android-Build):

```bash
uv pip install flet-desktop  # oder: uv pip install flet-web und mit --web starten
uv run flet run src/main.py  # ggf. mit --web --port 8550
```

## Android-Build (persönlicher Sideload)

Voraussetzungen für `flet build apk`: Java 17+, Flutter/Android-Toolchain (Flet kann fehlende Teile beim ersten Build herunterladen; `flet doctor` prüft die Umgebung).

```bash
uv run flet build apk
# Ergebnis: build/apk/stepcounter.apk  -> aufs Telefon kopieren und installieren
```

Alternativ ohne lokale Toolchain: **`StepCounter.ipynb` in Google Colab** öffnen (Badge im Notebook) – installiert Flet 1.1.4, klont das Repo, baut das APK und lädt es herunter. Flet provisioniert JDK 17 und Android-SDK beim ersten Build selbst. Benötigt ein Colab-Secret `GITHUB_TOKEN`.

Falls der Build nach der App-ID / Signatur fragt: Die Werte kommen aus `pyproject.toml` (`org = "local.personal"`, `product = "StepCounter"`, Paket-ID `local.personal.stepcounter`).

Nach der Installation auf dem Telefon:

1. Standortberechtigung beim ersten Start erlauben („Beim Verwenden der App“).
2. Für zuverlässige Aufzeichnung bei gesperrtem Bildschirm: **Einstellungen → Apps → StepCounter → Akku → Uneingeschränkt**. Während der Aufzeichnung läuft ein sichtbarer Android-Foreground-Service; auf Android 13+ Benachrichtigungen für die App erlauben, damit die Statusbenachrichtigung angezeigt wird.
3. GPS/Standort muss aktiviert sein; sonst zeigt die App eine klare Meldung und startet nicht.
4. Der `UserAccelerometer` liefert keine OS-Schrittzählerdaten; die Erkennung ist ein Prototyp-Ansatz. Schwellwert im Settings-Tab an Tasche/Armband anpassen.

## Tests

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

Abgedeckt sind u. a.:

- Haversine-Distanz, Pace-/Dauer-Formatierung, Kalorien, Ziel-Fortschritt
- StepDetector (Schwelle, Cooldown, Reset, dynamische Schwelle)
- JSON-Roundtrip, korrupte Dateien, Sortierung, eindeutige Session-IDs
- CSV-Format inkl. BOM, `;`-Trenner, Header und leerer GPS-Felder
- Kompletter Lifecycle Start → Pause → Resume → Stop mit JSON-/CSV-Persistenz
- Foreground-Service-Lifecycle (Notification-Texte, Start/Pause/Resume/Stop), Positionsstream-Fix ohne Polling, Manifest-Permissions (`FOREGROUND_SERVICE`, `FOREGROUND_SERVICE_LOCATION`, `INTERNET=false`)
- GPS-Fehler, ungenaue Fixes (> 30 m), Berechtigungsfälle, Settings-Persistenz, Clear-All-Dialog

## CSV-Format

```csv
session_id;timestamp;steps;delta_steps;lat;lon;accuracy_m;cum_distance_km
run_20261223_084205;08:42:05;12;12;50.684230;7.641510;4.2;0.0000
run_20261223_084205;08:42:10;21;9;50.684310;7.641620;3.8;0.0120
```

## Bekannte Grenzen / Hinweise

- Die App ist für **persönliche Nutzung per Sideload** gedacht, nicht für den Play Store.
- Android Doze/Akku-Optimierung kann Sensor-/Timer-Callbacks drosseln; während der Aufzeichnung hält deshalb ein sichtbarer Foreground-Service den Prozess aktiv und liefert laufend GPS-Fixes über den `flet-geolocator`-Positionsstream. Der `Wakelock` bleibt zusätzlich als Best-Effort-Absicherung aktiv; ein 30-Minuten-Langzeittest mit gesperrtem Display ist geräteabhängig auf realer Hardware zu verifizieren.
- Die Schrittzeile in der CSV enthält bewusst keine Höhendaten (Header laut Spezifikation); die Höhe wird im JSON und in der GPS-Telemetrie geführt.
- Kein Karten-View (würde Online-Tiles benötigen); die Distanzkurve im Statistics-Tab ist rein lokal.
