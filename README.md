# PC Monitoring

Локальная панель мониторинга Windows 10/11 на Python и Flask.

## Возможности первой версии

- Загрузка CPU и текущая частота (если доступна).
- Использование RAM.
- Занятое место на системном диске.
- Скорость приёма и передачи данных по сети.
- NVIDIA GPU: загрузка, температура, VRAM и энергопотребление, если доступны через NVML.

Обновление данных — раз в секунду. Сервер привязывается только к `127.0.0.1` и выбирает свободный локальный порт.

## Запуск из исходников

Требуется Python 3.11 или новее.

```powershell
py -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python launcher.py
```

Откройте браузер по адресу, который напечатает приложение. Для остановки нажмите `Ctrl+C` в окне запуска.

## Сборка Windows EXE

```powershell
py -m pip install -r requirements.txt
pyinstaller --clean --onefile --name PCMonitor --add-data "templates;templates" --add-data "static;static" launcher.py
```

Готовый файл появится в `dist\PCMonitor.exe`.

## GitHub Actions

Workflow `.github/workflows/build-windows.yml` собирает Windows EXE при push в репозиторий и позволяет скачать его как build artifact.

## Примечания

- Для NVIDIA-телеметрии нужен совместимый драйвер NVIDIA. Если NVML недоступна, остальные показатели продолжают работать.
- Температура CPU не включена: универсального надёжного интерфейса чтения датчиков CPU для всех Windows-систем нет.
- Приложение не предназначено для публикации в интернет или доступа из локальной сети.
- На первом запуске Windows SmartScreen может показать предупреждение для неподписанного самособранного EXE.
