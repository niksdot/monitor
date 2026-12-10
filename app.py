import os
import threading
import time

import psutil
from flask import Flask, jsonify, render_template

try:
    import pynvml
except ImportError:
    pynvml = None


def _resource_path(relative_path):
    """Resolve bundled resources both in source mode and PyInstaller mode."""
    import sys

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

_network_lock = threading.Lock()
_previous_net = psutil.net_io_counters()
_previous_time = time.monotonic()

_gpu_initialized = False
_gpu_available = False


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
            _gpu_initialized = True
            _gpu_available = pynvml.nvmlDeviceGetCount() > 0

        if not _gpu_available:
            return {
                "available": False,
                "reason": "No supported NVIDIA GPU detected",
            }

        handle = pynvml.nvmlDeviceGetHandleByIndex(0)
        utilization = pynvml.nvmlDeviceGetUtilizationRates(handle)
        memory = pynvml.nvmlDeviceGetMemoryInfo(handle)

        result = {
            "available": True,
            "name": pynvml.nvmlDeviceGetName(handle),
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
        return {
            "available": False,
            "reason": f"NVIDIA telemetry unavailable: {exc}",
        }


def collect_stats():
    global _previous_net, _previous_time

    cpu_percent = psutil.cpu_percent(interval=None)
    frequency = psutil.cpu_freq()
    memory = psutil.virtual_memory()

    drive = os.environ.get("SystemDrive", "C:") + "\\"

    try:
        disk = psutil.disk_usage(drive)
        disk_name = drive
    except OSError:
        disk = psutil.disk_usage(os.path.abspath(os.sep))
        disk_name = os.path.abspath(os.sep)

    # Считываем и обновляем сетевые счётчики под одной блокировкой.
    with _network_lock:
        current_net = psutil.net_io_counters()
        current_time = time.monotonic()

        if current_net is None:
            download_rate = 0
            upload_rate = 0
        else:
            elapsed = max(current_time - _previous_time, 0.001)

            if _previous_net is None:
                download_rate = 0
                upload_rate = 0
            else:
                download_rate = max(
                    0,
                    current_net.bytes_recv - _previous_net.bytes_recv,
                ) / elapsed

                upload_rate = max(
                    0,
                    current_net.bytes_sent - _previous_net.bytes_sent,
                ) / elapsed

            _previous_net = current_net
            _previous_time = current_time

    return {
        "timestamp": time.time(),

        "cpu": {
            "percent": cpu_percent,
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


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/api/stats")
def api_stats():
    return jsonify(collect_stats())


@app.after_request
def no_cache(response):
    response.headers["Cache-Control"] = "no-store"
    return response
    
