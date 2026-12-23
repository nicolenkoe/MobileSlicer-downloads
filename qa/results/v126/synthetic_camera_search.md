# Поиск синтетической камеры · QA v0.126

Цель: открыть живой/синтетический поток, чтобы UI-проверить, что «Развернуть» не меняет ориентацию.

## Что искал
- `qa/results/v92` и `qa/results/v93` — папок нет (glob 0 файлов). Урок CAM-001 ссылается на них, харнесса в дереве нет.
- glob `**/*synthetic*` по проекту — 0 файлов.
- glob `qa/**/*harness*` — 0 файлов.
- glob `**/*rtsp*` — только клиент `CameraRtspTunnel`, JVM-тесты и media3 AAR. Отдельного RTSP-сервера / зелёного H264-стенда нет.
- `adb root` на emulator-5554: `adbd cannot run as root in production builds`.
- `run-as ru.mobile.slicer`: пакет не debuggable. Prefs недоступны.

## Вывод
Готового QA-харнесса синтетической камеры в `qa/` нет. Без сохранённого Wi‑Fi / живого принтера сцена `CameraStage` не создаётся. Полный экран камеры и ориентация при expand — **BLOCKED**, не PASS. Code-visible отсутствие `setRequestedOrientation` — только supporting evidence.
