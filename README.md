# PC Monitor

A local Windows 10/11 monitoring dashboard built with Python and Flask.

## Features

- CPU load and current frequency (if available).
- RAM usage.
- Used space on the system drive.
- Network receive and send speed.
- NVIDIA GPU: load, temperature, VRAM, and power draw, if available through NVML. Only the first GPU (index 0) is reported.

Data refreshes once per second. The server binds only to `127.0.0.1` and selects a free local port.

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
├── app.py                       # Flask app, metric collection, /api/stats endpoint
├── launcher.py                  # starts the server on 127.0.0.1 and opens the browser
├── requirements.txt             # Python dependencies
├── .gitignore
├── LICENSE
└── README.md
```

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.
