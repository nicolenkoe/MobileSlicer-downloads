# Независимый QA · MobileSlicer v0.126

**Вердикт: ограниченный GO** только для проверенной части: идентичность APK, подпись, обновление 0.125→0.126 на эмуляторе, smoke 5 вкладок, WhatsNew, ферма и облако из 0.125, камера **без сохранённого Wi‑Fi** (Problem→Action, ширина окна), отказ скачивать более старый APK с рабочего Drive, JVM PrintControl / UiLanguage / UpdateFallback / CameraFailure / SliceObjects на `build/v126/classes`. Code-visible: в APK **нет** `SENSOR_LANDSCAPE` и **нет** `setRequestedOrientation`; `expandCamera` открывает полноэкранный диалог и `setCover(true)`.

**Полный GO нет.** Живой полный экран камеры и проверка «Развернуть не крутит телефон» **BLOCKED**: нет сохранённого Wi‑Fi, нет живого/синтетического потока, `CameraStage` не создаётся, кнопка ⛶ / «Развернуть видео» на UI не появилась. Fold6 офлайн. `qa/check-release.sh 126` на Linux **NOT RUN**.

Публикацию, исходники продукта и команды принтеру **не выполнял**. Fold 7 не трогал. Экран Fold6 не включал: устройство offline. Замок Fold6 не брал. `adb usb` не вызывал.

Рабочий Drive на старте и в конце **всё ещё** `MobileSlicer-v0.125.apk` (Range 206, размер 30 574 954). Проверку «0.125 видит 0.126» и «равная 0.126 без скачивания» **не делал**.

Судил **APK SHA-256**, не более поздние исходники. В этом APK **есть** `openSkipObjects` / `showSkipPicker` и строки «Пропустить объект» / «Skip object». На UI без живой печати кнопка пропуска **не видна**. Живой skip **BLOCKED**. Команду skip на принтер не отправлял.

## Артефакт

| Поле | Значение |
|---|---|
| Продукт | Слайсер 3D · `ru.mobile.slicer` |
| versionName / versionCode | **0.126** / **126** |
| Файл | `output/MobileSlicer-v0.126.apk` |
| Размер | 30 579 050 байт |
| **SHA-256 файла** | `A632001F1AC1D5185225342281F2AF03415DD9301FA2510BD0BE6D1DD36C1A7F` |
| **MD5 файла** | `1429BE7694C02484ACC6142F5F629960` |
| SHA-256 `base.apk` на эмуляторе | **совпадает** (`qa/results/v126/installed_base.apk`) |
| Подпись | **PASS**, v2+v3, DN `CN=MobileSlicer Local Release…`, cert SHA-256 `e3ff4c66a8d928b51cbc97e7ebc4a2fb81ac4e44e20fbcddc23e3a255a04ba39` — как у v0.125 |
| aapt | после копии в `%TEMP%\msqa126\`: package `ru.mobile.slicer`, 126 / 0.126 |
| Рабочий Drive `1v9r0d3X…` | Range 206, filename **`MobileSlicer-v0.125.apk`**, размер 30574954. QA канал не менял |
| `qa/check-release.sh 126` | **NOT RUN** (Linux-цепочка на Windows QA не гонялась) |
| JVM Windows | **PASS** PrintControlTest, UiLanguageTest, UpdateFallbackTest, CameraFailureTest, SliceObjectsTest (+ Capability / Discovery / Safety) на `build/v126/classes`. `json-test.jar` стоял **до** `android.jar`. Это не замена Linux `check-release.sh` |

Хеш / версия / размер заявки **совпали** с независимой проверкой файла. Dex APK совпал с `build/v126/dex/classes.dex`.

Предыдущий локальный APK для отката: `output/MobileSlicer-v0.125.apk` SHA `3F38BCEAE324B3C6B8A84601366B3A6A78BF53345147BE52EEEE1E08D90F7898` — совпал.

## Среда

| Среда | Детали |
|---|---|
| Эмулятор | `emulator-5554`, API 37, 1080×2400 px, density 420 → **~411×914 dp**, font 1.0; отдельно cover **280/320 dp** и **600×900 dp** font 1.3; **320 dp font 1.5**; альбом ~914×411 dp с `rotation="1"` и bounds `[0,0][2400,1080]` |
| Язык | эмулятор `en-US`; UI смешанный RU/EN |
| Установка | обновление поверх **v0.125** → v0.126, `install -r` Success. Не uninstall. На Модели модель не загружена. Сохранение проекта **не подтверждено** |
| WhatsNew | после 0.125→0.126 **показан**: «Что нового в v0.126» / GOT IT |
| Fold6 SM-F956B | **OFFLINE**: USB нет в `adb devices`, ping `192.168.3.80` timeout. Повтор в начале и конце. Физический UI **не проверялся** |
| Fold7 | **NOT RUN** (запрещено заданием) |
| Принтер | на эмуляторе сохранённого Wi‑Fi нет; живой H2C/A1 **BLOCKED** |
| Команды печати/нагрева/skip | **не отправлялись** |
| Синтетическая камера | харнесса v92/v93 в `qa/` нет (`synthetic_camera_search.md`) |

Доказательства: `qa/results/v126/emu/*.png|xml|txt`, `camera_width.json`, `code-gates.md`, `dex-strings.txt`, `dex-methods-present.txt`, `fold6_retry_start.txt`, `fold6_retry_end.txt`, `drive_head.txt`, `drive_head_end.txt`, `jvm-win/jvm-win126.log`. Скриншоты эмулятора — визуальное доказательство. Физический Fold PNG в этой версии не снимался.

После прогона эмулятор возвращён: 1080×2400 / density 420 / font 1.0 / rotation 0.

## Карта влияния → результат

| # | Изменение / зависимость | Результат | Доказательство |
|---|---|---|---|
| 1 | SHA / versionCode / подпись | **PASS** | файл = установленный base.apk; aapt 126/0.126 |
| 2 | Dex: нет SENSOR_LANDSCAPE / setRequestedOrientation; есть expandCamera | **PASS** code-visible | `dex-strings.txt`, `code-gates.md`. `restoreCameraOrientation` тоже нет |
| 3 | expandCamera: fullscreen, MATCH_PARENT, setCover(true), без смены ориентации | **PASS** code-visible; **не** UI PASS | dex `expandCamera` 36 invoke, нет orientation |
| 4 | Портрет: Развернуть не меняет rotation | **BLOCKED** | без Wi‑Fi нет CameraStage / ⛶. Попытка открыть камеру: только гейт Connect |
| 5 | Альбом: Развернуть остаётся альбомом | **BLOCKED** | то же. Альбомный гейт камеры открыт при `rotation="1"` |
| 6 | Свернуть / Back возвращает превью, ориентация та же | **BLOCKED** live | 3D ⛶ + Back **PASS** отдельно, это не камера |
| 7 | Камера без Wi‑Fi: причина и «Подключить» | **PASS** эмулятор, выбран H2C | `h2c_default_camera.png`; ширина 403 dp / 0.991 |
| 8 | Cover 280/320 × font 1.0/1.3; 320×1.5 | **PASS** гейт камеры на эмуляторе после выбора H2C; **не** физический cover | `h2c_c280_*`, `h2c_c320_*` |
| 9 | ~600 dp font 1.3 | **PASS** ферма в 2 колонки, облако, камера **592 dp** | `fold600_start.png`, `h2c_fold600_camera.png` |
| 10 | Альбом | **PASS** гейт камеры после `rotation="1"`; первый remain-прогон был без кнопки из‑за Anycubic | `land_ok_camera.png` ratio 0.996 |
| 11 | Ферма и облако из 0.125 | **PASS** | `tab_print.png`, `cloud_panel.png`, Refresh не стартует печать |
| 12 | Обновление на 0.126: не качать более старую 0.125 | **PASS** | `update_check.png`: «Up to date» / v0.126 / «No download was started.» Drive при этом был **0.125** |
| 13 | Равная 0.126 на Drive vs установленная 0.126 | **NOT RUN** | Drive ещё 0.125 |
| 14 | 0.125 видит 0.126 | **NOT RUN** | Drive ещё 0.125 |
| 15 | Skip UI | **в APK есть**; на UI без печати **не видно**; live **BLOCKED** | dex + `h2c_default_print`; skip не нажимался |
| 16 | Физический Fold6 / cover / живая камера | **BLOCKED** | adb offline |
| 17 | JVM Windows / check-release.sh | JVM **PASS**; Linux check-release **NOT RUN** | `jvm-win126.log` |

Первый прогон камеры на cover/альбоме дал «кнопки нет»: на эмуляторе был выбран **Anycubic**, у этого профиля нет «Камера»/«Файлы». Это ограничение сценария QA, не отказ H2C. Повтор с выбранным H2C **PASS** для гейта.

## Обязательный чек-лист

| Сценарий | Эмулятор | Fold6 физ. |
|---|---|---|
| Хеш / подпись / versionCode | **PASS** | **BLOCKED** |
| Обновление 0.125→0.126 | **PASS** | **BLOCKED** |
| WhatsNew v0.126 | **PASS** | **BLOCKED** |
| Чистая установка | **NOT RUN** (ставили поверх 0.125) | **BLOCKED** |
| 5 вкладок | **PASS** ~411 dp | **BLOCKED** |
| Ферма: группы и карточки | **PASS** | **BLOCKED** |
| Обновить ферму без печати | **PASS** | **BLOCKED** |
| Интернет и облако | **PASS** | **BLOCKED** |
| Камера без Wi‑Fi + действие | **PASS** (нужен выбранный Bambu, не Anycubic) | **BLOCKED** |
| Ширина окна камеры ≠ 540 dp | **PASS** 600 dp **592 dp**, альбом ratio 0.996 | **BLOCKED** |
| Живой полный экран / ориентация | **BLOCKED** | **BLOCKED** |
| 3D ⛶ + Back | **PASS** | **BLOCKED** |
| Обновление: 0.126 не качает Drive 0.125 | **PASS** | **BLOCKED** |
| 0.125 видит 0.126 / равная 0.126 | **NOT RUN** (Drive ещё 0.125) | **BLOCKED** |
| Cover 280/320 + font 1.3/1.5 | **PASS** эмулятор гейт+ферма (не 360 dp) | **BLOCKED** |
| Skip без живой печати | кнопка **не видна**; Problem→Action на skip **NOT RUN** | **BLOCKED** |
| AMS / файлы без Wi‑Fi | **PASS** открывают Connect | **BLOCKED** |
| `check-release.sh` | **NOT RUN** | — |

Пустой crash-буфер после smoke **не** равен полной стабильности: `crash.txt` пустой, FATAL по пакету не было.

## Карточки и вложенные меню

Проверено на эмуляторе (снимки в `qa/results/v126/emu/`):

| Маршрут | Размер | Результат | Замечание |
|---|---|---|---|
| Модель | ~411 dp | **PASS** | карточки инструментов, CTA «Prepare →»; модель не загружена |
| Подготовка | ~411 dp | **PASS** | группы Printer/Quality |
| Нарезка / Просмотр | ~411 dp | **PASS** с пустым состоянием | крупные пустые зоны без модели — ожидаемо |
| Печать / Ферма | ~411 / 600 / cover / альбом | **PASS** | карточка Farm, группы, карточки, Refresh; на 600 dp и альбоме две колонки |
| Камера без Wi‑Fi | 411, 280, 320, 600, 320×1.5, альбом | **PASS** | причина + Connect + Close; Watch video нет |
| Интернет и облако | ~411 и 600 dp | **PASS** | честный текст, три кнопки |
| Play Store после Handy | эмулятор | **PASS** путь магазина | Handy нет |
| Подключение Wi‑Fi | ~411 dp | **PASS** функционально | смесь RU/EN |
| Настройки / тема | ~411 dp | **PASS** | 4 темы карточками |
| Мои принтеры | ~411 dp | **PASS** | 4 карточки |
| AMS / Файлы без Wi‑Fi | ~411 dp | **PASS** Problem→Action | открылся Connect |
| 3D полный экран | ~411 dp | **PASS** | Collapse + View |
| Полный экран **камеры** | — | **BLOCKED** | нет живого видео |
| Fold ~600 dp Модель | 600×900 font 1.3 | частично | на этом прогоне осталась одна колонка; модель не загружена |

Предложения (не блокеры ограниченной области):
- **P3** English UI смешанный: «Список принтеров», «Состояние», «Камера», «Файлы», диалог Wi‑Fi в основном русский.
- **P3** после фермы «Камера» / «Файлы» уходят ниже первого кадра; нужна прокрутка.
- **P3** cover 280/320: «Refresh farm» не всегда в первом кадре; имя Anycubic на узком заголовке обрезается.
- **P3** cover font 1.3: нижние подписи «Prep. / Layers».
- **P3** альбом: карточки фермы обрезаются нижней навигацией; Камера не в первом кадре (LAND-120).
- **P3** выбранный Anycubic прячет Камера/Файлы — для Bambu-камеры QA обязан сначала выбрать H2C/A1.
- **P3** 320 dp Модель: ряд Bounds/Delete/More частично уходит под CTA Prepare.

Критических дефектов компактности в проверенной доске фермы и гейте камеры не видно.

## Problem → Action

- Камера без Wi‑Fi: «First connect the printer over Wi‑Fi.» + **«Connect over Wi‑Fi»** + Close. Тап Connect открывает диалог подключения. **PASS**.
- Ферма без Wi‑Fi: «Not connected · tap to select and connect»; повторный тап по выбранной H2C открывает Connect. **PASS**.
- Статус: «Status unavailable.» + Connect over Wi‑Fi. **PASS**.
- Refresh farm: UI не изменился, печать не стартовала; dex `refreshFarm` без PrintControl. **PASS**.
- Облако: честный текст + Handy / Wi‑Fi / Close. **PASS**.
- Файлы / AMS без Wi‑Fi: диалог Connect, не голый OK. **PASS**.
- Обновление на 0.126: понятный отказ без скачивания. **PASS**.
- Skip: кнопки на UI нет, диалог пропуска не открывался. **NOT RUN** / live **BLOCKED**.
- Ошибки живой камеры / полного экрана: **BLOCKED**.

## Дефекты

Новых **P0/P1** в проверенной области (эмулятор, идентичность APK, ферма, облако, камера без Wi‑Fi) **не найдено**.

| ID | P | Суть | Статус на v0.126 |
|---|---|---|---|
| CAM-ORI-126 | — | живой Развернуть / ориентация / cover кадра | **BLOCKED**, не PASS |
| CAM-003 | — | живая камера | **BLOCKED** |
| UX-001 | P1/P2 | физический cover Fold | **BLOCKED** / открыт |
| LAND-120 | P3 | альбом: Камера не в первом кадре | открыт, воспроизведён |
| COVER-126 | P3 | 280/320: Refresh/Камера ниже первого кадра; обрезка длинного имени | открыт |
| LOC-121 | P3 | English UI смешанный | открыт |
| SKIP-126 | — | skip есть в APK, на UI без печати не виден | live **BLOCKED** |
| PROJ-126 | — | сохранение модели после 0.125→0.126 | **NOT CONFIRMED** |

Если бы живой Развернуть **крутил** экран — был бы NO-GO. Этого UI-доказательства нет ни в одну сторону.

## BLOCKED / NOT RUN (не PASS)

- Живое видео, ⛶ камеры, pinch, Back полного экрана камеры, сохранение aspect/cover на живом кадре.
- Физический Fold6, внешний cover 280–320 dp на устройстве.
- Доставка 0.126 с Drive, сценарии равной версии и «старая видит новую».
- Linux `qa/check-release.sh 126`.
- Живой skip объектов и любые команды принтеру.
- Fold 7.

## Вердикт

**Ограниченный GO** на SHA-256 `A632001F1AC1D5185225342281F2AF03415DD9301FA2510BD0BE6D1DD36C1A7F` для выкладки после решения разработчика: проверенная часть без блокирующих дефектов.

Область GO: идентичность/подпись, smoke, ферма/облако, гейт камеры без Wi‑Fi, отказ качать более старый APK, JVM-регрессии выше, code-visible отсутствие поворота в `expandCamera`.

**Не входит в GO:** живой полный экран и утверждение «телефон не крутится» на реальном UI. Это **BLOCKED**, не PASS. Физический Fold и Drive-доставка 0.126 тоже не закрыты.

Полный GO этой сборке **не ставлю**.
