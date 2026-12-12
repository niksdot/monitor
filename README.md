PCMonitor
=========

A local Windows 10/11 monitoring dashboard built with Python and Flask.

Features
--------

* CPU load and frequency (if available). On Windows the frequency is the nominal value reported by the OS, not the real-time clock.
* RAM usage.
* Used space on the system drive.
* Network receive and send speed.
* NVIDIA GPU: load, temperature, VRAM, and power draw, if available through NVML. Only the first GPU (index 0) is reported.
* Data is sampled in the background once per second, regardless of how many browser tabs are open. The server binds only to `127.0.0.1`, selects a free local port, and rejects requests whose `Host` header is not `127.0.0.1` or `localhost`.

Running from Source
-------------------

Requires Python 3.11 or newer
py -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python launcher.py
The app opens in your default browser automatically. The address is also printed in the launcher window; if the browser does not open, use that address manually. To stop the app, press `Ctrl+C` in the launcher window.

Building the Windows EXE
------------------------

py -m pip install -r requirements.txt
pyinstaller --clean --onefile --name PCMonitor --add-data "templates;templates" --add-data "static;static" launcher.py
The executable will be created at `dist\PCMonitor.exe`.

Project Structure
-----------------
`
monitor/
├── .github/
│   ├── ISSUE_TEMPLATE/
│   └── workflows/
│       └── build-windows.yml
├── static/
│   ├── css/style.css
│   └── js/dashboard.js
├── templates/
│   └── index.html
├── app.py
├── launcher.py
├── requirements.txt
├── .gitignore
├── LICENSE
└── README.md
`
License
-------

This project is licensed under the MIT License. See the LICENSE file for details.
