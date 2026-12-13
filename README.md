<div align="center">
  <img src="assets/icon.ico" width="128" alt="PC Monitor">

---

  <h1>PC Monitor</h1>
  
  [![Release](https://github.com/niksdot/monitor/actions/workflows/windows.yml/badge.svg?branch=main&event=release)](https://github.com/niksdot/monitor/actions/workflows/windows.yml)

  <p>A local Windows 10/11 monitoring dashboard built with Python and Flask.</p>
</div>

---

<h2 align="center">Features</h2>

- **CPU** — processor load and current frequency (if available).
- **RAM** — memory usage.
- **Disk** — used space on the system drive.
- **Network** — real-time download and upload speeds.
- **NVIDIA GPU** — GPU load, temperature, VRAM usage, and power draw (via NVML). Only the first GPU (index 0) is reported.

Data refreshes once per second.

The server binds exclusively to `127.0.0.1` and automatically selects an available local port.

---

<h2 align="center">Installation</h2>

**Requirements:**
- Windows 10/11
- Python 3.11 or newer

Clone the repository and install dependencies:

```powershell
git clone https://github.com/niksdot/monitor.git
cd monitor

py -m venv .venv
.venv\Scripts\activate

python -m pip install -r requirements.txt
```

<h2 align="center">Running</h2>

Start the application:

```powershell
python launcher.py
```

The application automatically opens in your default browser.

The local address is also displayed in the launcher window. If the browser does not open automatically, navigate to that address manually.

To stop the application, press `Ctrl+C` in the launcher window.

<h2 align="center">Building the Windows EXE</h2>

You can build a standalone executable using PyInstaller:

```powershell
py -m pip install -r requirements.txt

pyinstaller --clean --onefile --name PCMonitor --add-data "templates;templates" --add-data "static;static" launcher.py
```

The executable will be available at:

```text
dist\PCMonitor.exe
```

<h2 align="center">Project Structure</h2>

```text
monitor/
├── .github/
│   ├── ISSUE_TEMPLATE/
│   └── workflows/
│       └── windows.yml
├── assets/
│   └── icon.ico
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── dashboard.js
├── templates/
│   └── index.html
├── app.py
├── launcher.py
├── requirements.txt
├── .gitignore
├── LICENSE
└── README.md
```

<h2 align="center">License</h2>

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.
