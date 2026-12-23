# Журнал переносимых уроков QA
Формат: ID, дата, наблюдение/доказательство, универсальная проверка, статус.

## UX-001 · 2026-12-09 · открыто
Пользователь прислал v0.85 на сложенном Samsung Fold: название принтера «H...», нижняя вкладка «Подготовка» обрезана; крупная пустая область под инструментами при маленьком 3D-просмотре. Скриншот в чате, точные dp неизвестны. Проверять 280/320 dp и увеличенный шрифт, полноценные ключевые подписи, навигацию, динамическое распределение рабочего пространства; сверять на обоих состояниях Fold. Не выдавать 360 dp за проверку узкого внешнего экрана. Открыто до воспроизведения и повторного подтверждения исправления.

## UX-002 · 2026-12-09 · открыто (P3)
На v0.85 в QA-снимке выбора темы нижние углы карточек обрезаны областью прокрутки. Содержимое читаемо. Проверять полные границы карточек и равную высоту, без ненужной прокрутки.

## UX-003 · 2026-12-09 · постоянная регрессия
Однотипная колонка длинных кнопок теряет понятную структуру. Проверять смысловые карточки, компактные строки, вложенные меню и две колонки на широком экране, все темы.

## QA-004 · 2026-12-09 · постоянная регрессия
Название файла не идентифицирует повторное выполнение задания. При изменяющих состояние действиях проверять уникальный идентификатор и свежесть; моделировать одноимённые повторные задачи и отсутствующие/невалидные ID. Не использовать действующее оборудование в независимом тесте без разрешения.

### UX-001 evidence update · 2026-12-09
Reproduced v0.85 on API34 x86 emulator @240dpi. 280dp/1.0 H… and clipped Подготовка; 320dp/1.3 H… and clipped nav; 280dp/1.3 printer invisible and nav text collides. 320×1040dp leaves ~160dp unused beneath tools; landscape 800×280dp cuts camera/primary action. Exact evidence `qa/results/v85/ux001/reproduction.md` and six PNGs. Maintain open status until new SHA passes width/font/height matrix. This is emulator evidence, not physical Fold.

### UX-001 v0.88 correction · 2026-12-09
PASS exact production SHA `0474c4fead5bb022ec6e67a5fa1701349bec7ac9f3f2e53e53887536a2907858`: 280/320dp font 1.0/1.3/1.5, 360dp, 620dp Fold and tall 320×1040dp with all seven tools, full chosen H2C shortname, intentional abbreviated labels and ~12dp gap. Evidence qa/results/v88/review.md and screens. Portrait reproduced regression CLOSED in tested emulator matrix; maintain universal regression permanently. Landscape 800×280dp first viewport crops but all controls reachable by scroll; P3 improve independent scroll. Physical Samsung Fold still not tested. UX-002 remains open awaiting exact chooser visual recheck.

## UX-005 · 2026-12-09 · открыто
Реальный скриншот пользователя v0.88 на разложенном Samsung Fold (1540×1600 px; dp, плотность и fontScale неизвестны): верхняя панель ошибочно в две строки при достаточной ширине, нет шестерёнки на модели, нижние инструменты частично скрыты. Причина в коде: фиксированный порог 600dp для широкого режима и проверка fontScale>1.15 как самостоятельное условие узкого заголовка. Универсальная регрессия: проверять реальные доступные размеры, сочетание широкого окна и увеличенного шрифта, близкое к квадрату соотношение сторон, промежуточные 500/540/560/590/600dp, а не только условные 620dp. Нужна одна строка заголовка при достаточной ширине; настройка доступна с каждого основного экрана без дублирующей крупной кнопки. Проверять переход сложен ↔ разложен с сохранённой моделью и настройками. Физический результат подтверждает сам пользователь; эмулятор — отдельная проверка.

- UX-005, v0.90: независимый эмуляторный прогон 24/24 (280/320 portrait + 500/540/560/590/600/620 square, font 1.0/1.3/1.5): gear и CTA видимы, широкая toolbar в одном ряду, все 7 действий в двух рядах (4+3). Настройки/темы открываются, на Подготовке нет дублирующей крупной кнопки, AMS gear работает. Физический Fold ещё требует проверки; не закрывать физическую регрессию лишь по эмулятору. Доказательства: qa/results/v90/review.md и screens.

- CAM-001 v92/v93: first-frame callback alone does NOT prove visible video. v92 actually reported playback but screenshot was black; v93 TextureView verified bright green decoded synthetic H264 on actual Android emulator through pinned TLS, authenticated RTSP/TCP. Required future video QA: visibly colored test frame, explicit cert approval/denial, close releases stream, no secrets logged. Physical H2C remains separately unverified. Evidence qa/results/v92 and v93.
- UX-006 v93: missing LAN access code must keep dialog and other input intact, provide help and inline reason, never connect with missing code. Exact v93 verified; transient duplicate system error bubble P3. Extend to all connection dialogs in future.

- FILE-001 v94→v97: actual read-only implicit FTPS with x86 Conscrypt from same AAR; verify data TLS resumed, date order normalized (MLSD/LIST/DOS), nested folder and root thumbnail, repeat blocked for non-root; only trusted already-printed root job with matching profile, conservative temps, current compatible AMS and explicit confirmation. No real commands during QA. For QA derivative preserve META-INF service provider resources, never strip whole META-INF: Paho NetworkModuleFactory is functional metadata. Evidence qa/results/v97.
- CAM-002 v97: actual synthetic TLS DESCRIBE 403 produces persistent sanitized diagnosis; initial probe failure still transient toast (P3), later unify. Physical H2C playback separately unverified.

- COLOR-001 v98→v99: metadata palette and T presence alone are insufficient; require actual model-category positive tool extrusion (not solely wipe tower), flag unknown T followed by deposition, test colored preview visually with synthetic distinct perimeters, keep all current-project send disabled. v99 actual emulator UI PASS, native ARM64 mono/color runtime unverified. Ensure Fold preview layer controls accessible via outside-viewport scroll; improve compact layout later. Evidence qa/results/v99.

- LOC-001 v101→v105: first-screen Canvas text and direct EditText hints must localize, not just label() / AlertDialog wrapper. Keep original callback values/keys, translate display only; verify PLA, feed path, numeric values persist when language switches/restarts. Dynamic version prefix must not reorder numeric suffix («Update available · v0.106» actual). Unsupported OS primary locale EN fallback tested JVM only; actual EN primary.
- UPD-002 v104/105: offline actual manual error now distinguishes HEAD + Range diagnostics. Strict 206 range metadata parsing incl UTF-8 filename* and 3-digit versions; never save APK before consent, Later suppresses equal/deferred. Actual exact v105 newer-offer instrumentation PASS, no partial file. Real update network/install separate physical verification. Evidence qa/results/v105.

- FILE-002 v106 d→e: lazy per-visible-row thumbnails verified PNG/JPEG red/green distinct, non-image placeholder, >12MB not auto downloaded, 13MB detail actual preview, nested folder blue no stale root mapping. Bound actual RETR by known byte size, serialize within browser. Fold square font1.3 must reserve real fixed Close and measure list remaining height; d clipped Close, e actual 600×624dp and 280×800dp font1.5 scroll/Close passed, English count uses format. Preserve source filename via safe transliteration + unique suffix, not arbitrary path. Evidence qa/results/v106.

- COLOR-002 v107: реальный стандартный 3MF способен содержать один build root с несколькими leaf meshes и inherited base materials. Проверять отдельное выделение, сохранённый исходный HEX, светлую/тёмную тему и actual visible geometry. Dark contrast adjustment только для рендера, не для экспорта. Не считать 60k per-triangle drawPath пригодным: TCG b около 2 мин, c Canvas.drawVertices batches видимый первый кадр после переключения Solid около 4s, idle CPU 0; restore XML большого файла ~55s TCG. Проверять реальную пользовательскую форму локально, не распространять конфиденциальную модель и скриншоты. Матрица 280/320/Fold 600 actual model. Отчёт qa/results/v107.
- MODEL-002 v108: при копировании auto-select новая группа (original + appended); первый последующий тап по конкретной проекции снимает группу. QA c выявила сохранённый closeup с невидимыми копиями; d автоматически fit на count change, 5 видны до/после commit без Reset. Проверять Problem→Action на фактическом Y=500mm и успешном Auto arrange, контекстное меню долгим удержанием, 280/320/Fold с реальными объектами. Английские «??»/«Зазор» остаются P3; отдельная hole/perimeter selection v109. Evidence qa/results/v108.
- MODEL-003 v109: реальная группа 3/5 должна сохраняться после Ready/Done; ⋮ показывает Selected3 и только поддерживаемые групповые действия, Moving chosen3. Фактическая 3MF рамка с пустым центром + отдельный куб: точный тап куба приоритетен, пустой центр выделяет рамку, межобъектный зазор не меняет выбор. Same-object rays — приблизительная проверка силуэта, не подменять точное попадание. Evidence qa/results/v109.
- UNITS-001 v110: use known 25.4mm synthetic cube, switch 1in, linked X+0.01in yields all 1.01in → mm25.654 each, move 0.01in→mm0.254, layer .2mm shown .007874in and unchanged save preserves canonical exactly, edit speed 2in/s persists 50.8mm/s. Temperatures/percent/count unaffected. Static layer-Z/no slice signature invalidation on units toggle. Narrow/Fold actual settings accessible. P3 long decimals and unit wrapping. Update offline fail must offer retry/browser/manual picker; synthetic permanent 403 no needless retry, transient timeout can retry bounded; public download after publication separately checked. Evidence qa/results/v110.
- MODEL-004 v111: colored side-face assembly test required in addition to stacked lettering. Actual a red/blue boxes touching x-face separated; b any-axis face link (two positive overlaps, third tolerance) moves touching assembly as rigid, green independent, all group width 65mm =40+5+20. Test real projected gizmo drag scale X locked in inch (all equal), Undo single action, rotate X, move X/Y Z note; group move/undo on Fold. Bounding-box detection approximate, no topology guarantee. Evidence qa/results/v111.

## PHYS-001 · 2026-12-10 · открыто
Wi-Fi adb и совпадение SHA установленного base.apk не доказывают физический UI. SM-F966B, v0.111 SHA `f54710e9eb7c91167e9dba2b101409479f695f450e778291abc09afa65c12e52`, внутренний экран 583×647 dp, 540 dpi, fontScale 1.3, ночь, ru_RU: ключ PIN, `deviceLocked=1`. Повтор лица не открыл сессию. `locksettings set-disabled` не снял Bouncer и был возвращён в false. Пустой crash-буфер после `logcat -c` без прохода по экранам не является проверкой стабильности. Универсально: перед любым физическим PASS фокус должен быть на приложении, а снимок нужного display id должен показывать приложение, не часы блокировки. Внешний 320 dp этим прогоном не открывался. UX-001 на реальном Fold остаётся открытым. Доказательство: qa/results/v111/physical-review.md, screens/p00_display0.png.

## UX-007 · 2026-12-10 · постоянная регрессия
Тупиковые ошибки с одной кнопкой «ОК» запрещены, если есть безопасное действие. Пример v0.111: «Модель выходит за рабочую область» → кнопки «Авторасстановка» и «К модели», не только ОК. Универсально: каждая проблема рядом предлагает конкретный следующий шаг (кнопка/переход/повтор), без фиктивных обходов. Проверять все новые и изменённые диалоги ошибок.

## QA-ENV-002 · 2026-12-10 · среда
Повтор camera JVM на Windows с `tools/ecj.jar` + `conscrypt-android.jar`: `CameraCapabilityTest` и `CameraFailureTest` проходят; `CameraEndpointTest` и `CameraRtspTunnelTest` падают с `NoClassDefFoundError: org/conscrypt/SSLClientSessionCache`. Не считать это регрессией продукта без прогона `qa/check-release.sh` на Linux-хосте сборки. Доказательство: `qa/results/v113/jvm-camera.log`.

## CAM-003 · 2026-12-10 · открыто
v0.113 на Fold/emulator без сохранённого Wi‑Fi: диалог камеры корректно даёт «Подключить по Wi‑Fi», но сценарии disabled Liveview, закрытый порт 322, туннель и A1 JPEG требуют настроенного принтера в той же сети. План QA: сначала подключение, затем OFF/ON Liveview, затем видимый кадр (CAM-001). Evidence: `qa/results/v113/camera-qa.md`.

## PHYS-002 · 2026-12-10 · среда · v0.115
Samsung Fold6 (SM-F956B) внутренний дисплей: `adb screencap` / `screencap -d 0` возвращают чёрный PNG (~20 КБ) при рабочем UI и `mCurrentFocus=MainActivity`; `dumpsys display` показывает FLAG_SECURE. UIAutomator dump и текстовые выгрузки узлов `ru.mobile.slicer` остаются достоверным функциональным доказательством; PNG нельзя считать визуальным PASS. Перед дампом обязательны `wm dismiss-keyguard`, свайп разблокировки и проверка фокуса не на SystemUI/AOD. Evidence: `qa/results/v115/review.md`, `qa/results/v115/screens/`.

## QA-115-01 · 2026-12-10 · процесс
Автонавигация по подстроке «Модель» без фильтра `package=ru.mobile.slicer` на Fold6 открыла системный picker файлов. Для adb-регрессии: якориться на пакет приложения, точные подписи вкладок (`^Модель$`) и координаты нижней навигации из последнего dump. Evidence: `qa/results/v115/screens/fold_tab_Модель_font115.txt` (мусор системного picker).

## UPD-115 · 2026-12-10 · подтверждено
При установленной v0.115 и постоянном Drive всё ещё v0.111 ручная `checkOnlineUpdate` корректно показывает «Обновление не требуется» / «самая свежая v0.115» — это **не** доказательство OTA-доставки 115 на телефон с 114; отдельно проверять замену байтов на Drive и физическое скачивание. Evidence: `qa/results/v115/screens/m05_update.txt`, fetch Drive имени файла.

## UX-115-01 · 2026-12-11 · закрыто на SHA v0.116
Fold6 SM-F956B, внутренний ~599×697 dp: при **fontScale 1.35** на вкладке «Печать» UIAutomator снова видит **«Состояние»**, **«Состояние не получено.»** и content-desc **«Состояние принтера»** (`qa/results/v116/screens/print_font135.txt`, `print_font135_cd.txt`). Регрессия v0.115 (`m_font_font135_print.txt` без заголовка) не воспроизводится на SHA `AA3DE4AB8C5896229115490A79D6129BB019320D824BBE932AB0A4CEC5CB4214`. Универсально: для повышенного шрифта проверять и **text**, и **content-desc** пустого статуса.

## UX-115-02 · 2026-12-11 · закрыто на SHA v0.116
Строка/символ `confirmDryer` отсутствует в `src/` и в установленном `base.apk` v0.116; `dryerSettings` оставляет одно подтверждение **«Запустить»** (код). Физический AMS-сценарий по-прежнему BLOCKED без подключённого принтера.

## QA-116-01 · 2026-12-11 · процесс
После установки v0.116 системный WhatsNew («Что нового в v0.116») перехватывает фокус до **«ПОНЯТНО»**; автонавигация без dismiss даёт пустые дампы `ru.mobile.slicer`. Перед adb-регрессией: dismiss WhatsNew, якорь на пакет, точные подписи вкладок. Evidence: `qa/results/v116/screens/tab_model_font115.txt` (диалог), `run_log_b.txt` (pkg_in_xml=False после discover).

## PHYS-002 v0.116 · 2026-12-11 · подтверждено
На Fold6 `adb screencap -d 0` → **Status: -2** / capturing failed при открытом приложении; UIAutomator остаётся основным функциональным доказательством. PNG без `-d` (~192 КБ) не заменяет визуальный аудит основного дисплея. Evidence: `qa/results/v116/review.md`, попытка в прогоне v116.

## UX-001 v0.116 · 2026-12-11 · открыто / BLOCKED
`cmd device_state state folded` не перенёс приложение на внешний cover: в дампе остаётся диалог Wi‑Fi discover, `displayId=1` **isActive=false**. Матрица 280–320 dp на физическом Fold6 **не пройдена**. Не давать GO на полный релиз без cover или явного BLOCKED с планом. Evidence: `qa/results/v116/screens/cover_final.txt`, `display_cover.txt`.

## CAM-004 · 2026-12-12 · подтверждено v0.117
Fold6 SM-F956B, H2C в LAN, SHA `706EA12D95064011221E5A1448A3EE72F596FA8ED0CBC59E2A3A6871BB40C852`: после «Смотреть» UIAutomator видит **«● Видео в реальном времени»** (~1 с); строки **«PLAY 100»** в UI и в `base.apk` нет. ExoPlayer + существующий `CameraRtspTunnel` — обязательная связка для QA H2C; JVM `Play100Test`/`CameraFailureTest` PASS. Evidence: `qa/results/v117/camera_live_onprint.txt`, `camera/result.txt`, `review.md`. Не заменять живое видео одним колбэком без текста статуса (см. CAM-001).

## QA-117-01 · 2026-12-12 · процесс
ADB-тап по подписи **«Камера»** открывает диалог только с вкладки **«Печать»** (кнопка в теле экрана). Тап по нижней **«Печать»** после смены `font_scale` без повторного перехода оставляет другой экран (часто «Модель») — пустые/ложные дампы камеры. Перед камерой: нижняя «Печать» → затем кнопка «Камера». Evidence: `qa/results/v117/run_log_supplement.txt`, `camera_manual.txt` vs `camera_live_onprint.txt`.

## QA-117-02 · 2026-12-12 · среда
На Fold6 (дек 2026) `adb shell cmd device_state state folded` отвечает **«requested state should be an integer»**; `cover_final.txt` остаётся развёрнутым UI (~599 dp). Для cover QA не полагаться только на эту команду — физическое складывание, активный `displayId` или эмулятор 280/320. Evidence: `qa/results/v117/screens/cover_final.txt`, `review.md`.

## KEEP-GOING / OTA-117 · 2026-12-12
После выкладки на рабочий Drive 1v9r0d3X… v0.117: тап по версии на Fold6 → «Обновление не требуется» / v0.117 (Drive байты совпали). Gate камеры/файлов на A1 без Wi‑Fi — PASS. Эмулятор 320dp PASS; 280dp — Pixel Launcher ANR / слабый автотест (UX-001 открыт).

## CAM-005 · 2026-12-20 · подтверждено на эмуляторе · v0.120
SHA `FCD5CB7DE9AE45C4D2E282B782F3888C2F56B53066EC520F80D49F5DEC026B4D`, emulator-5554 без сохранённого Wi‑Fi: Печать → Камера показывает «Сначала подключите принтер по Wi‑Fi.» + «Подключить по Wi‑Fi» + «Закрыть»; кнопки «Смотреть видео» / «Watch video» в диалоге нет. Тап по Wi‑Fi открывает «Подключение · Bambu Lab H2C». То же на 280/320 dp font 1.0/1.3, ~600 dp font 1.3 и альбоме после прокрутки. Живой автозапуск, ⛶ камеры, pinch и Back полного экрана камеры этим прогоном **не** доказаны. Evidence: `qa/results/v120/review.md`, `emu/r05_camera.png`.

## QA-120-01 · 2026-12-20 · процесс
После 3D ⛶ эмулятор API 37 показывает системный лист «Viewing full screen / Got it». Пока лист не закрыт, UIAutomator не видит пакет `ru.mobile.slicer`, и следующие тапы ломают smoke. Перед дампом закрывать «Got it». Evidence: `qa/results/v120/emu/model_fullscreen.png`.

## QA-120-02 · 2026-12-20 · среда
20 декабря 2026 Fold6 SM-F956B снова offline: USB `RFCX7071S8J` нет, Wi‑Fi `192.168.3.80:34639` timeout (повтор в начале и конце QA v0.120). Физический PASS камеры/cover не ставить. Эмулятор в той же сессии может пропасть из `adb devices` — пустой dump тогда не считать FAIL продукта, сначала проверить `adb devices` и `sys.boot_completed`. Evidence: `qa/results/v120/review.md`.

## QA-ENV-002 update · 2026-12-20
На Windows QA v0.120 с `build/v120/classes` + Studio JBR: `CameraEndpointTest` и `CameraRtspTunnelTest` **PASS** вместе с Capability/Failure. Старый `NoClassDefFoundError` Conscrypt не воспроизвёлся. Не считать отсутствие этого FAIL вечным; при повторе сверять classpath. Evidence: `qa/results/v120/jvm-win/jvm-win120.log`.

## LAND-120 · 2026-12-20 · P3 · открыто
Эмулятор альбом ~914×411 dp, v0.120: на Печати кнопки «Камера»/«Файлы» не в первом кадре, нужна прокрутка; после свайпа диалог камеры без Wi‑Fi открывается. Проверять альбом отдельно от portrait. Evidence: `qa/results/v120/emu/l20_land.png`, `s12_land_camera.png`.

## CAM-006 · 2026-12-20 · подтверждено на эмуляторе · v0.121
SHA `ECDAABC6561D74D3ACFE3DC99CEEF5621ADACA218A7032E81C7DCBECF44529E4`, emulator-5554 без сохранённого Wi‑Fi: Печать → Камера (в English UI кнопка может остаться «Камера») показывает «Сначала подключите принтер по Wi‑Fi.» / «First connect the printer over Wi‑Fi.» + Connect + Закрыть/Close; «Смотреть видео» / «Watch video» в диалоге нет. То же на 280/320 dp font 1.0/1.3 и ~600 dp font 1.3. Живой автозапуск, ⛶ камеры, pinch и Back полного экрана камеры этим прогоном **не** доказаны. Locale/эмуляторный PASS не равен GO живой камеры. Evidence: `qa/results/v121/review.md`, `emu/camera_gate.png`, `emu/en_default_camera.png`.

## LOC-121 · 2026-12-20 · подтверждено на эмуляторе · v0.121
Тот же SHA, English: 3D полный экран показывает **`↺ View`** и **`⛶ Collapse`**; «Swerve» и «⁇ View» нет (`emu/en_fs3d2.png`). Диалог камеры без Wi‑Fi на English переведён. При этом Печать и диалог Wi‑Fi остаются смешанными RU/EN; кнопка поиска — «⌕ Найти по Wi‑Fi», не «Find on network». Ключ `Find on network` есть в `en.json`, на доступном UI не показан. Живые строки Expand/Collapse video без принтера не проверялись. Evidence: `qa/results/v121/emu/en_tab_print.png`, `en_default_wifi.png`.

## QA-121-01 · 2026-12-20 · процесс
После выбора English нижняя вкладка становится `Print`, но кнопка камеры на карточке может остаться **«Камера»**. Автотест, который ищет только `Camera`, ложно пропускает диалог. Якорить оба варианта и пакет `ru.mobile.slicer`. Evidence: `qa/results/v121/emu/en_log.txt`, `en_default_print.txt`.

## QA-120-02 update · 2026-12-20 · среда · v0.121
Fold6 SM-F956B снова offline на всём QA v0.121: USB `RFCX7071S8J` нет, ping `192.168.3.80` timeout, Wi‑Fi `192.168.3.80:34639` 10060, mdns без Fold. Повтор в начале и конце. Физический PASS камеры/cover не ставить. `adb usb` на этой машине переводил emulator-5554 в offline — не вызывать без нужды; после reconnect проверять `adb devices`. Evidence: `qa/results/v121/fold6_retry_start.txt`, `fold6_retry_end.txt`.

## CAM-007 · 2026-12-20 · code-visible · v0.122 · live BLOCKED
SHA `7DFFED7AE18D7D05AB447EB96D1FDCB0CA3347C22935F1631F796F9140330BAB`. Независимый dexdump: v0.121 `CameraStage.onScale` не брал `getFocusX/Y`, double-tap ставил scale 2.5 без `getX/Y`, `expandCamera` был обычный `Dialog`. v0.122: pinch/`zoomTo` вокруг фокуса, double-tap в `MotionEvent` xy, fullscreen theme + `setLayout(-1,-1)` + MATCH_PARENT. Без сохранённого Wi‑Fi сцена CameraStage не создаётся — живой полный экран, щипок и double-tap **не** ставить PASS. Code-visible ≠ UI. Evidence: `qa/results/v122/code-gates.md`, `review.md`.

## UPD-122 · 2026-12-20 · подтверждено на эмуляторе
v0.121 на emulator-5554 показал «Update available · v0.122» с рабочего Drive; описание было «пока не приложено» (P3). После установки 0.122 ручная проверка: «Up to date» / «No download was started.» Drive Range/download SHA совпал с локальным APK. Физическое OTA-скачивание на Fold не проверялось. Evidence: `qa/results/v122/emu/pre_121_update_offer.png`, `fu_update.png`, `drive_download_hash.txt`.

## QA-122-01 · 2026-12-20 · процесс
Альбомный swipe с портретными координатами (`540,1600→600`) не открыл Камеру; swipe в альбомных координатах (`1200,820→220`) показал «Камера»/«Файлы» и диалог без Wi‑Fi. Для landscape якорить фактический `wm size`, не портретный шаблон. Evidence: `qa/results/v122/emu/land_print.png`, `fu_land_scroll1.png`.

## QA-122-02 · 2026-12-20 · процесс
Детектор WhatsNew по подстроке `v0.122` ложно срабатывает на чип версии в шапке. WhatsNew проверять по заголовку «Что нового» / «What's new», не по номеру версии. На v0.122 диалог снова не показан; `run-as` на release недоступен. Evidence: `qa/results/v122/emu/00_launch.txt`.

## QA-120-02 update · 2026-12-20 · среда · v0.122
Fold6 SM-F956B снова offline на всём QA v0.122: USB `RFCX7071S8J` нет, ping `192.168.3.80` timeout, Wi‑Fi `192.168.3.80:34639` 10060. Повтор в начале и конце. Физический PASS камеры/cover/pinch не ставить. Evidence: `qa/results/v122/fold6_retry_start.txt`, `fold6_retry_end.txt`.

## CAM-008 · 2026-12-20 · code-visible · v0.123 · live BLOCKED
SHA `77216C734F86C0CF205DB0DF1684397C9FAB6DCBBB399F10B80435F991A5F26F`. Независимый dexdump: v0.122 `CameraStage.bind` кладёт ребёнка MATCH_PARENT и **не** переопределяет `onLayout` — кадр растягивается на всю сцену. v0.123: default `videoW/H=16/9`, `onLayout` вызывает только `fitContent` (`content.layout` с сохранением aspect и центрированием), `setVideoSize` из ExoPlayer `onVideoSizeChanged`, JPEG bitmap и VideoView prepared size. Без сохранённого Wi‑Fi сцена CameraStage не создаётся — живой полный экран и «не узкие детали» **не** ставить PASS. Code-visible ≠ UI. Evidence: `qa/results/v123/code-gates.md`, `dex122-CameraStage.txt`, `review.md`.

## UPD-123 · 2026-12-20 · подтверждено на эмуляторе
v0.123 на emulator-5554 при рабочем Drive всё ещё `MobileSlicer-v0.122.apk`: ручная проверка «Up to date» / «No download was started.» Это отказ качать **более старую** 0.122, не проверка равной 0.123. Пока Drive не заменён, сценарий «0.122 видит 0.123» и «равная 0.123 без скачивания» — NOT RUN. Evidence: `qa/results/v123/emu/fu_update.png`, `drive_head.txt`, `drive_head_end.txt`.

## QA-123-01 · 2026-12-20 · процесс
После Cancel темы следующий поиск Language/Close/вкладок может дать лаунчер: первый автотест обновления на 0.123 снял домашний экран. Перед update/AMS/printers проверять `package=ru.mobile.slicer` и при необходимости заново `am start`. Evidence: `qa/results/v123/emu/update_check.png`, `followup_log.txt`.

## QA-120-02 update · 2026-12-20 · среда · v0.123
Fold6 SM-F956B снова offline на всём QA v0.123: USB `RFCX7071S8J` нет, ping `192.168.3.80` timeout, Wi‑Fi `192.168.3.80:34639` недоступен. Повтор в начале и конце. Физический PASS камеры/cover/aspect не ставить. Evidence: `qa/results/v123/fold6_retry_start.txt`, `fold6_retry_end.txt`.

## CAM-009 · 2026-12-20 · подтверждено на эмуляторе · v0.124
SHA `3D6CEDAFC1C24765851B1B77F80B96A37D236399ABE2D7BFE2ACA4ADBF3BA581`. Ширину диалога камеры мерить по **корневым** bounds окна, не по заголовку. На ~411 dp и cap 540 dp почти не виден. На эмуляторе 600 dp font 1.3: v0.123 **540 dp** `[30,330][570,562]`, v0.124 **592 dp** `[4,330][596,562]`. Альбом ~914 dp: v0.123 **540 dp** ratio 0.591, v0.124 **906 dp** ratio 0.991. Это гейт без Wi‑Fi, не высота живого превью. Evidence: `qa/results/v124/camera_width.json`, `emu/fold600_camera.png`, `emu/land_ok2_camera.png`, `qa/results/v123/emu/fold600_camera.xml`, `land_camera.xml`.

## CAM-010 · 2026-12-20 · code-visible · v0.124 · live BLOCKED
Тот же SHA. Независимый dexdump: v0.123 `openCamera` → `showThemePanel` (`min(width-16, 540)`), wrap `dp(240)`, `expandCamera` без `setCover`/`SENSOR_LANDSCAPE`. v0.124: `showCameraPanel` = `width-dp(8)` без 540; `cameraPreviewHeight` = max(280, 16:9); expand orientation **6** + `setCover(true)`; `fitContent` cover/crop; restore orientation. Без сохранённого Wi‑Fi сцена CameraStage не создаётся — живое превью, полный экран fill+aspect, поворот **не** ставить PASS. Code-visible ≠ UI. Evidence: `qa/results/v124/code-gates.md`, `review.md`.

## UPD-124 · 2026-12-20 · подтверждено на эмуляторе
v0.124 на emulator-5554 при рабочем Drive всё ещё `MobileSlicer-v0.123.apk`: ручная проверка «Up to date» / «No download was started.» Это отказ качать **более старую** 0.123, не проверка равной 0.124. Размер APK 0.123 и 0.124 совпал (30570858) — канал сверять по **имени** и SHA, не по размеру. Evidence: `qa/results/v124/emu/fu_update.png`, `drive_head.txt`, `drive_head_end.txt`.

## QA-124-01 · 2026-12-20 · процесс
Альбомный прогон без проверки `uiautomator` `rotation="1"` и bounds `[0,0][2400,1080]` дал ложный portrait и ложный «Камера не найдена». `am start` иногда сбрасывает `user_rotation` в 0. Перед landscape dump подтверждать rotation/size; swipe якорить на фактический альбом. Evidence: `qa/results/v124/emu/land_retry_log.txt`, `land_ok2_camera.xml`.

## QA-120-02 update · 2026-12-20 · среда · v0.124
Fold6 SM-F956B снова offline на всём QA v0.124: USB `RFCX7071S8J` нет, ping `192.168.3.80` timeout, Wi‑Fi `192.168.3.80:34639` недоступен. Повтор в начале и конце. Физический PASS камеры/cover/fill не ставить. Evidence: `qa/results/v124/fold6_retry_start.txt`, `fold6_retry_end.txt`.

## FARM-125 · 2026-12-20 · подтверждено на эмуляторе · v0.125
SHA `3F38BCEAE324B3C6B8A84601366B3A6A78BF53345147BE52EEEE1E08D90F7898`. На emulator-5554 без сохранённого Wi‑Fi вкладка Печать показывает карточку **Farm**, группы **No connection · 3** и **Other brands · 1**, карточки H2C / A1 №1 / A1 №2 / Anycubic и **Refresh farm**. Пустые группы Printing/Idle скрыты. Refresh не меняет UI и не стартует печать. Повторный тап по уже выбранной неподключённой карточке открывает Connect. На 600 dp карточки в две колонки. Живые статусы «Печатают/Свободны» этим прогоном **не** доказаны. Evidence: `qa/results/v125/emu/tab_print.png`, `fold600_print0.png`, `fu_card_second.png`, `code-gates.md`.

## CLOUD-125 · 2026-12-20 · подтверждено на эмуляторе · v0.125
Тот же SHA. Печать → More → Internet and cloud: честный текст, что официального облачного входа для стороннего приложения нет; кнопки Open Bambu Handy / Connect over Wi‑Fi / Close. Handy на эмуляторе нет — открылся Play Store. Close возвращает Печать. Wi‑Fi из панели открывает диалог подключения. Evidence: `qa/results/v125/emu/cloud_panel.png`, `handy_missing.png`, `fu_cloud_closed.txt`.

## UPD-125 · 2026-12-20 · подтверждено на эмуляторе
v0.125 на emulator-5554 при рабочем Drive всё ещё `MobileSlicer-v0.124.apk`: ручная проверка «Up to date» / «No download was started.» Это отказ качать **более старую** 0.124, не проверка равной 0.125. Пока Drive не заменён, сценарий «0.124 видит 0.125» и «равная 0.125 без скачивания» — NOT RUN. Evidence: `qa/results/v125/emu/fu_update.png`, `drive_head.txt`, `drive_head_end.txt`.

## QA-125-01 · 2026-12-20 · процесс
Первый альбомный прогон v0.125 снова дал `rotation="0"` после `am start` (повтор QA-124-01). Повтор без `am start` после `user_rotation=1` дал настоящий альбом 2400×1080 и камеру 906 dp. Перед landscape dump подтверждать `rotation="1"`. Evidence: `qa/results/v125/emu/land_print.xml` vs `land_ok_print.png`.

## SKIP-125 · 2026-12-20 · code-visible · APK без пропуска
Тот же SHA. Независимый strings/dexdump: в APK **нет** «Пропустить объект» / `openSkipObjects` / `showSkipPicker`. Текущие исходники после сборки уже содержат черновик пропуска — судья QA этот APK, не более поздний `MainActivity.java`. Evidence: `qa/results/v125/dex-strings.txt`, `dex-methods-present.txt`.

## QA-120-02 update · 2026-12-20 · среда · v0.125
Fold6 SM-F956B снова offline на всём QA v0.125: USB `RFCX7071S8J` нет, ping `192.168.3.80` timeout, Wi‑Fi `192.168.3.80:34639` недоступен. Повтор в начале, в конце и при сдаче отчёта. Физический PASS фермы/камеры/cover не ставить. Evidence: `qa/results/v125/fold6_retry_start.txt`, `fold6_retry_end.txt`, `fold6_retry_handoff.txt`.

## CAM-011 · 2026-12-20 · code-visible · v0.126 · live BLOCKED
SHA `A632001F1AC1D5185225342281F2AF03415DD9301FA2510BD0BE6D1DD36C1A7F`. Независимый strings+dexdump: в APK **нет** `SENSOR_LANDSCAPE` и **нет** `setRequestedOrientation`; `restoreCameraOrientation` тоже нет. `expandCamera` — fullscreen Dialog, MATCH_PARENT, `setCover(true)`, `setLayout(-1,-1)`, без смены ориентации. v0.124 наоборот ставил orientation 6. Без сохранённого Wi‑Fi сцена CameraStage не создаётся — UI «Развернуть не крутит телефон» **не** ставить PASS. Code-visible ≠ UI. Evidence: `qa/results/v126/code-gates.md`, `dex-methods-present.txt`, `review.md`.

## CAM-012 · 2026-12-20 · подтверждено на эмуляторе · v0.126
Тот же SHA, выбран **Bambu Lab H2C**, без сохранённого Wi‑Fi: Печать → Камера показывает «First connect the printer over Wi‑Fi.» + Connect + Close; Watch video нет. Ширина корня окна: ~411 dp **403 dp / 0.991**; 280 dp **272**; 320 dp **312**; 600 dp **592 dp**; альбом `rotation="1"` bounds 2400×1080 ratio **0.996**. Если выбран Anycubic, кнопок Камера/Файлы нет — это не FAIL гейта H2C. Evidence: `qa/results/v126/emu/h2c_default_camera.png`, `camera_width.json`, `land_ok_camera.png`.

## SKIP-126 · 2026-12-20 · code-visible · APK с пропуском
Тот же SHA. В отличие от v0.125, в APK **есть** `openSkipObjects` / `showSkipPicker` и «Пропустить объект» / «Skip object» (`assets/locale/en.json`). На UI без живой печати кнопка не видна. Live skip BLOCKED, команду на принтер не слали. Evidence: `qa/results/v126/dex-strings.txt`, `apk-en.json`.

## UPD-126 · 2026-12-20 · подтверждено на эмуляторе
v0.126 на emulator-5554 при рабочем Drive всё ещё `MobileSlicer-v0.125.apk`: ручная проверка «Up to date» / «No download was started.» Это отказ качать **более старую** 0.125, не проверка равной 0.126. Пока Drive не заменён, «0.125 видит 0.126» и «равная 0.126» — NOT RUN. Evidence: `qa/results/v126/emu/update_check.png`, `drive_head.txt`, `drive_head_end.txt`.

## QA-126-01 · 2026-12-20 · процесс
Поиск темы по подстроке `Bambu` после Play Store попал в текст облачной панели «Bambu Lab does not provide…» и зациклил ensure_app. Якорить тему только exact `Bambu`. Evidence: `qa/results/v126/emu/run_log.txt`.

## QA-126-02 · 2026-12-20 · процесс
Автотест камеры без выбора Bambu-принтера ложно пишет «кнопки Камера нет»: у Anycubic этих кнопок нет. Перед гейтом камеры выбрать H2C/A1 на доске фермы. Evidence: `qa/results/v126/emu/files_scroll2.png` vs `h2c_default_camera.png`.

## QA-120-02 update · 2026-12-20 · среда · v0.126
Fold6 SM-F956B снова offline на всём QA v0.126: USB нет в `adb devices`, ping `192.168.3.80` timeout. Повтор в начале и конце. Физический PASS камеры/cover/ориентации не ставить. Замок Fold6 не брали. Evidence: `qa/results/v126/fold6_retry_start.txt`, `fold6_retry_end.txt`.





