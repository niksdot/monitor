const $ = (id) => document.getElementById(id);

function formatBytes(bytes) {
  if (!Number.isFinite(bytes)) return "—";
  const units = ["Б", "КБ", "МБ", "ГБ", "ТБ"];
  let value = bytes;
  let unit = 0;
  while (value >= 1024 && unit < units.length - 1) {
    value /= 1024;
    unit++;
  }
  return `${value.toFixed(unit === 0 ? 0 : 1)} ${units[unit]}`;
}

function setMetric(prefix, value, detail) {
  const safeValue = Math.max(0, Math.min(100, Number(value) || 0));
  $(`${prefix}-value`).textContent = Math.round(safeValue);
  $(`${prefix}-bar`).style.width = `${safeValue}%`;
  $(`${prefix}-detail`).textContent = detail;
}

const REFRESH_MS = 1000;
const REQUEST_TIMEOUT_MS = 3000;

async function refreshStats() {
  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), REQUEST_TIMEOUT_MS);
  try {
    const response = await fetch("/api/stats", { cache: "no-store", signal: controller.signal });
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    const data = await response.json();

    setMetric("cpu", data.cpu.percent,
      `${data.cpu.physical_cores ?? "—"} физических / ${data.cpu.logical_cores ?? "—"} логических ядер · ${data.cpu.frequency_mhz ? "номинал " + data.cpu.frequency_mhz.toLocaleString("ru-RU") + " МГц" : "частота недоступна"}`);

    setMetric("ram", data.memory.percent,
      `${formatBytes(data.memory.used)} занято из ${formatBytes(data.memory.total)} · свободно ${formatBytes(data.memory.available)}`);

    if (data.gpu.available) {
      setMetric("gpu", data.gpu.utilization,
        `${data.gpu.name} · ${data.gpu.temperature == null ? "температура недоступна" : data.gpu.temperature + " °C"} · ${formatBytes(data.gpu.memory_used)} / ${formatBytes(data.gpu.memory_total)} VRAM${data.gpu.power_watts == null ? "" : " · " + data.gpu.power_watts + " Вт"}`);
      $("gpu-unit").textContent = "%";
    } else {
      $("gpu-value").textContent = "N/A";
      $("gpu-unit").textContent = "";
      $("gpu-bar").style.width = "0";
      $("gpu-detail").textContent = data.gpu.reason || "Данные GPU недоступны";
    }

    setMetric("disk", data.disk.percent,
      `${formatBytes(data.disk.used)} занято из ${formatBytes(data.disk.total)} · свободно ${formatBytes(data.disk.free)} · ${data.disk.name}`);

    $("download-value").textContent = `${formatBytes(data.network.download_bytes_sec)}/с`;
    $("upload-value").textContent = `${formatBytes(data.network.upload_bytes_sec)}/с`;
    $("updated").textContent = new Date(data.timestamp * 1000).toLocaleTimeString("ru-RU");
  } catch (error) {
    $("updated").textContent = "Ошибка соединения";
    console.error("PC Monitor:", error);
  } finally {
    clearTimeout(timeoutId);
    // Schedule the next poll only after this one finished: no request pile-up.
    setTimeout(refreshStats, REFRESH_MS);
  }
}

refreshStats();
