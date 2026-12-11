# PCMonitor

A local Windows 10/11 monitoring dashboard built with Python and Flask.

## Features

- CPU load and frequency (if available). On Windows the frequency is the nominal value reported by the OS, not the real-time clock.
- RAM usage.
- Used space on the system drive.
- Network receive and send speed.
- NVIDIA GPU: load, temperature, VRAM, and power draw, if available through NVML. Only the first GPU (index 0) is reported.

Data is sampled in the background once per second, regardless of how many browser tabs are open. The server binds only to `127.0.0.1`, selects a free local port, and rejects requests whose `Host` header is not `127.0.0.1` or `localhost`.

## Running from Source

Requires Python 3.11 or newer.

```powershell
py -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python launcher.py
```

The app opens in your default browser automatically. The address is also printed in the launcher window; if the browser does not open, use that address manually. To stop the app, press `Ctrl+C` in the launcher window.

## Building the Windows EXE

```powershell
py -m pip install -r requirements.txt
pyinstaller --clean --onefile --name PCMonitor --add-data "templates;templates" --add-data "static;static" launcher.py
```

The executable will be created at `dist\PCMonitor.exe`.

## GitHub Actions

The workflow `.github/workflows/build-windows.yml` runs on every push to `main` that changes more than documentation or repository metadata (`*.md`, `LICENSE`, `.gitignore`, issue templates), and can also be started manually. It builds the Windows EXE and uploads it as a build artifact. When it runs on `main`, it also publishes a GitHub Release with an automatically incremented version tag (`v1.0`, `v1.1`, …, `v1.10`, …) and a list of commits since the previous release. The executable is named after the version, for example `PCMonitor-v1.10.exe`. Runs on other branches only produce the artifact, named `PCMonitor-dev.exe`. Local builds (see above) still produce `dist\PCMonitor.exe`.

## Project Structure

```
monitor/
├── .github/
│   ├── ISSUE_TEMPLATE/          # issue templates
│   └── workflows/
│       └── build-windows.yml    # Windows EXE build and release
├── static/
│   ├── css/style.css            # dashboard styles
│   └── js/dashboard.js          # polls /api/stats every second and updates the UI
├── templates/
│   └── index.html               # dashboard page
├── app.py                       # Flask app, background metric sampling, /api/stats endpoint
├── launcher.py                  # starts the server on 127.0.0.1 and opens the browser
├── requirements.txt             # Python dependencies
├── .gitignore
├── LICENSE
└── README.md
```

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.

## Notes

- NVIDIA telemetry requires a compatible NVIDIA driver. If NVML is unavailable, the other metrics continue to work.
- CPU temperature is not included: there is no reliable, universal interface for reading CPU sensors on all Windows systems.
- The app is not intended to be published to the internet or accessed from the local network.
- On first launch, Windows SmartScreen may show a warning for an unsigned, self-built EXE.
