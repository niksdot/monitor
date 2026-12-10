import os
import sys
import threading
import time

import psutil
from flask import Flask, abort, jsonify, render_template, request

try:
    import pynvml
except ImportError:
    pynvml = None

# The server listens on loopback only; any other Host header is rejected
# (protects against DNS rebinding from web pages opened in the browser).
ALLOWED_HOSTS = {"127.0.0.1", "localhost"}
SAMPLE_INTERVAL_SECONDS = 1.0


def _resource_path(relative_path):
    """Resolve bundled resources both in source mode and PyInstaller mode."""
    base_path = getattr(
        sys,
        "_MEIPASS",
        os.path.dirname(os.path.abspath(__file__)),
    )
    return os.path.join(base_path, relative_path)


app = Flask(
    __name__,
    template_folder=_resource_path("templates"),
    static_folder=_resource_path("static"),
)

_gpu_initialized = False
_gpu_available = False

_snapshot_lock = threading.Lock()
_snapshot = None
_sampler_started = False


def _reset_gpu():
    """Drop NVML state so the next sample initializes it again."""
    global _gpu_initialized, _gpu_available

    _gpu_initialized = False
    _gpu_available = False
    try:
        pynvml.nvmlShutdown()
    except Exception:
        pass


def _gpu_stats():
    global _gpu_initialized, _gpu_available

    if pynvml is None:
        return {
            "available": False,
            "reason": "NVIDIA monitoring library is not installed",
        }

    try:
        if not _gpu_initialized:
            pynvml.nvmlInit()
            try:
                gpu_count = pynvml.nvmlDeviceGetCount()
            except Exception:
                _reset_gpu()
                raise
            _gpu_available = gpu_count > 0
            _gpu_initialized = True

        if not _gpu_available:
            return {
                "available": False,
                "reason": "No supported NVIDIA GPU detected",
            }

        handle = pynvml.nvmlDeviceGetHandleByIndex(0)
        utilization = pynvml.nvmlDeviceGetUtilizationRates(handle)
        memory = pynvml.nvmlDeviceGetMemoryInfo(handle)

        name = pynvml.nvmlDeviceGetName(handle)
        if isinstance(name, bytes):
            name = name.decode("utf-8", "replace")

        result = {
            "available": True,
            "name": name,
            "utilization": utilization.gpu,
            "memory_used": memory.used,
            "memory_total": memory.total,
            "temperature": None,
            "power_watts": None,
        }

        try:
            result["temperature"] = pynvml.nvmlDeviceGetTemperature(
                handle,
                pynvml.NVML_TEMPERATURE_GPU,
            )
        except Exception:
            pass

        try:
            result["power_watts"] = round(
                pynvml.nvmlDeviceGetPowerUsage(handle) / 1000,
                1,
            )
        except Exception:
            pass

        return result

    except Exception as exc:
        # E.g. after a driver reset: re-initialize NVML on the next sample.
        _reset_gpu()
        return {
            "available": False,
            "reason": f"NVIDIA telemetry unavailable: {exc}",
        }


def _read_network(previous_counters, previous_time):
    """Return (counters, time, download B/s, upload B/s) since the last call."""
    counters = psutil.net_io_counters()
    now = time.monotonic()

    if counters is None or previous_counters is None:
        return counters, now, 0.0, 0.0

    elapsed = max(now - previous_time, 0.001)
    download_rate = max(0, counters.bytes_recv - previous_counters.bytes_recv) / elapsed
    upload_rate = max(0, counters.bytes_sent - previous_counters.bytes_sent) / elapsed
    return counters, now, download_rate, upload_rate


def _collect_stats(download_rate, upload_rate, cpu_interval=None):
    cpu_percent = psutil.cpu_percent(interval=cpu_interval)
    frequency = psutil.cpu_freq()
    memory = psutil.virtual_memory()

    drive = os.environ.get("SystemDrive", "C:") + "\\"

    try:
        disk = psutil.disk_usage(drive)
        disk_name = drive
    except OSError:
        disk = psutil.disk_usage(os.path.abspath(os.sep))
        disk_name = os.path.abspath(os.sep)

    return {
        "timestamp": time.time(),
        "cpu": {
            "percent": cpu_percent,
            # On Windows psutil reports the nominal (fixed) frequency,
            # not the real-time one.
            "frequency_mhz": (
                round(frequency.current, 0)
                if frequency and frequency.current is not None
                else None
            ),
            "logical_cores": psutil.cpu_count(logical=True),
            "physical_cores": psutil.cpu_count(logical=False),
        },
        "memory": {
            "percent": memory.percent,
            "used": memory.used,
            "total": memory.total,
            "available": memory.available,
        },
        "disk": {
            "name": disk_name,
            "percent": disk.percent,
            "used": disk.used,
            "total": disk.total,
            "free": disk.free,
        },
        "network": {
            "download_bytes_sec": download_rate,
            "upload_bytes_sec": upload_rate,
        },
        "gpu": _gpu_stats(),
    }


def _sampler_loop(previous_counters, previous_time):
    """Sample once per interval, independent of how many clients poll."""
    global _snapshot

    last_error = None
    while True:
        time.sleep(SAMPLE_INTERVAL_SECONDS)
        try:
            previous_counters, previous_time, download, upload = _read_network(
                previous_counters,
                previous_time,
            )
            snapshot = _collect_stats(download, upload)
        except Exception as exc:
            # Keep the last good snapshot; its timestamp stops advancing.
            message = f"{type(exc).__name__}: {exc}"
            if message != last_error:
                print(f"PC Monitor: sampling error: {message}", file=sys.stderr)
                last_error = message
            continue

        last_error = None
        with _snapshot_lock:
            _snapshot = snapshot


def start_sampler():
    """Take the first sample and start the background sampling thread."""
    global _snapshot, _sampler_started

    if _sampler_started:
        return

    with _snapshot_lock:
        if _sampler_started:
            return

        counters = psutil.net_io_counters()
        started_at = time.monotonic()
        # A short blocking CPU read: the first non-blocking call is meaningless.
        _snapshot = _collect_stats(0.0, 0.0, cpu_interval=0.2)

        threading.Thread(
            target=_sampler_loop,
            args=(counters, started_at),
            name="pc-monitor-sampler",
            daemon=True,
        ).start()
        _sampler_started = True


def get_stats():
    start_sampler()
    with _snapshot_lock:
        return _snapshot


@app.before_request
def reject_foreign_hosts():
    host = (request.host or "").partition(":")[0].lower()
    if host not in ALLOWED_HOSTS:
        abort(403)


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/api/stats")
def api_stats():
    return jsonify(get_stats())


@app.after_request
def set_security_headers(response):
    response.headers["Cache-Control"] = "no-store"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; frame-ancestors 'none'"
    )
    return response
