# v0.113 — независимый QA: только камера (H2C туннель + A1 JPEG)

**Вердикт: BLOCKED** — артефакт и пустые состояния UI проверены; **GO для живого видео H2C/A1 на стенде не выдаётся** (нет настроенного Wi‑Fi/принтера, воспроизведение не наблюдалось). Команды на принтер не отправлялись.

Область вердикта: изменения камеры v0.113 (CameraRtspTunnel, MediaPlayer, JpegCameraClient, Problem→Action). Не полный релизный smoke.

## Артефакт

| Поле | Значение |
|---|---|
| Файл | `output/MobileSlicer-v0.113.apk` |
| Размер | 30 562 666 байт |
| SHA-256 (файл) | `C6426090A2C027042EDA539C29190AB8D56257E8AA4FCC393E5C50ACCAA12676` |
| Ожидание разработчика | Совпадает |
| versionCode / versionName | 113 / 0.113 (`build/v113/AndroidManifest.xml`) |
| Установка Fold | `base.apk` SHA совпадает с файлом (adb `sha256sum`) |
| Установка emulator-5554 | versionCode 113 |

## Карта изменений → проверки → результат

| # | Изменение | Зависимости | Проверки | Результат |
|---|---|---|---|---|
| 1 | H2C: RTSP-туннель + pin + MediaPlayer; Liveview-off → Problem→Action | `openCamera`, `connectSecureCamera`, `playTunnelCamera`, `CameraRtspTunnel`, `CameraEndpoint`, `CameraFailure`, `CameraCapability` | JVM: Capability/Endpoint/Failure/Tunnel; UI диалог; порт 322 закрыт; секреты в ошибках | Capability **PASS**, Failure **PASS**, Endpoint/Tunnel **BLOCKED** (desktop Conscrypt, см. JVM); UI disabled/liveview **NOT RUN**; empty Wi‑Fi **PASS**; live video **NOT RUN** |
| 2 | A1: JPEG TLS :6000 | `playJpegCamera`, `CameraEndpoint.jpeg`, `JpegCameraClient` | auth packet JVM; UI A1 | auth в составе Tunnel-теста **NOT RUN** (Tunnel compile run failed); UI A1 **NOT RUN** (принтер не подключён) |

## JVM-тесты (повторный прогон)

Среда: Windows, Android Studio JBR. Лог: `qa/results/v113/jvm-camera.log`.

| Тест | Результат |
|---|---|
| `CameraCapabilityTest` | **PASS** |
| `CameraFailureTest` | **PASS** (нет SECRET, rtsps://, credentials в `describe`) |
| `CameraEndpointTest` | **BLOCKED** — `NoClassDefFoundError: org/conscrypt/SSLClientSessionCache` |
| `CameraRtspTunnelTest` | **BLOCKED** — то же (нужен полноценный Conscrypt на desktop, как в `qa/check-release.sh` на Linux) |

**Рекомендация:** подтвердить 4/4 на Linux-хосте сборки (`qa/check-release.sh 113`). На v111 все четыре camera-теста проходили в `qa/results/v111/check.log`.

## Android UI (без отправки команд принтеру)

### Samsung SM-F956B (Wi‑Fi adb `192.168.3.80:34639`)

- Фокус: `ru.mobile.slicer.MainActivity` (после wake), не экран блокировки — **PASS** (урок PHYS-001).
- Конфигурация: внутренний разложенный экран **~599×697 dp**, **fontScale 1.15**, **ru_RU**, ночь.
- Маршрут: Печать → **Камера** (H2C выбран; в списке все принтеры «Не подключён»).
- Диалог: `Камера · Bambu Lab H2C` → «Сначала подключите принтер по Wi‑Fi.» → кнопка **«Подключить по Wi‑Fi»** + «Закрыть» — **PASS** (Problem→Action, UX-007).
- Сценарии **не выполнены:** `cap.mode=disabled`, «Порт камеры закрыт», `liveviewHowTo`, «↻ Исправить», «▶ Смотреть видео», сертификат, туннель, кадры A1 — **нет IP/кода/серийника/MQTT pin в prefs** (статус «Состояние не получено»).
- Снимки/дамп: `qa/results/v113/screens/fold_camera_h2c.xml`, `fold_camera_h2c.png`, `fold_print_tab.xml`.

### emulator-5554 (x86_64, API эмулятор)

- versionCode 113; смешанная локаль (EN табы + RU строки подключения).
- Печать → Камера: `Camera · Bambu Lab H2C` + те же пустое подключение и **«Подключить по Wi‑Fi»** — **PASS** (то же поведение).
- Снимок: `qa/results/v113/screens/emu_camera_empty.png`, `emu_camera.xml`.

**Живое видео/кадры:** не заявлялись и не проверялись (CAM-001).

## Карточки и вложенные меню (камера)

| Критерий | Fold 599dp | Emulator | Замечание |
|---|---|---|---|
| Одна карточка `amsCard` в диалоге | PASS | PASS | Заголовок диалога + одна карточка, не «стена кнопок» |
| Группировка: статус → пояснение → действие | PASS | PASS | `sectionNote` + `action` / `showCameraAction` |
| Problem→Action при блокере | PASS | PASS | Wi‑Fi не настроен → «Подключить по Wi‑Fi» |
| Компактность ветки disabled/liveview | **NOT RUN** | **NOT RUN** | По коду: розовый заголовок, `liveviewHowTo()`, «↻ Обновить сведения», «↻ Исправить» через `showCameraAction` |
| Локализация заголовка диалога | — | **P3** | На EN UI заголовок «Camera · …», тело частично RU (`openCamera` без `UiLanguage.tr` для title) |

Предложение (P3): обернуть заголовок «Камера · %s» в `UiLanguage.tr` для согласованности с LOC-001.

## Дефекты

| ID | P | Суть | Статус |
|---|---|---|---|
| — | — | Блокирующих дефектов в проверенной области не выявлено | — |
| LOC-CAM-113 | P3 | Заголовок/строки камеры на EN UI | В работе у разработчика: добавлены ключи en.json + явный tr заголовка; пересборка после фикса |
| QA-ENV-113 | — | 2/4 JVM camera-тестов не запускаются на Windows без Conscrypt desktop | BLOCKED среда |

Повтор CAM-002 (P3): начальный probe может давать toast вместо постоянного `showCameraAction` — этим прогоном **не перепроверялось**.

## SHA-256

**PASS** — локальный APK и установленный `base.apk` на Fold = `C6426090A2C027042EDA539C29190AB8D56257E8AA4FCC393E5C50ACCAA12676`.

## Открытые регрессии (журнал)

- **CAM-001** — физическое видео H2C не подтверждено (по-прежнему).
- **CAM-002** — toast vs persistent diagnosis (P3).
- **UX-001** — узкий внешний экран Fold **не проверялся** этим прогоном.
- **UX-007** — в проверенном пустом диалоге **PASS**; ветки ошибок потока **NOT RUN**.
- **PHYS-001** — учтён: снимки с активным MainActivity.

## Итог для публикации камеры

- **Не GO** на замену проверенного канала обновления для заявления «камера работает на H2C/A1 у пользователя».
- Допустим **тестовый snapshot** v0.113 только с явным статусом: JVM 2/4 на Windows + UI пустого подключения PASS; liveview/видео/A1 **BLOCKED** до стенда с настроенным принтером и включённым LAN Liveview.

## Повторная проверка (что нужно от стенда)

1. H2C: Wi‑Fi подключение с IP/SN/кодом + pin MQTT; на принтере **LAN Only Liveview OFF** → ожидать русский текст + `liveviewHowTo` + «↻ Исправить» / «Обновить сведения».
2. H2C: Liveview **ON** → «Смотреть видео» → подтверждение сертификата → **видимый** кадр (не только статус «● Видео…», CAM-001).
3. A1 №1/№2: те же Wi‑Fi → «Смотреть видео» → видимые JPEG-кадры.
4. Linux: `qa/check-release.sh 113` camera tests 4/4.