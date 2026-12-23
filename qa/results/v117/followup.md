# Доп. проверки после выкладки рабочего v0.117 · 12 декабря

## Правила
- `keep-going` / `plain-russian-answers` / `publish-working-channel` записаны глобально + user store + проект.

## Рабочий Drive
- ID `1v9r0d3X…` → `MobileSlicer-v0.117.apk`
- Скачивание usercontent: size/MD5/SHA совпали с локальным APK (`drive_working_delivery.txt`).

## JVM / подпись
- apksigner **Verifies** (v2/v3)
- badging `versionCode=117` / `0.117` (через `C:\Temp\ms-v117.apk`)
- JVM 6/6 **PASS** (`jvm-win117b`)

## Fold6 gates (A1 без Wi‑Fi)
- Камера → «Сначала подключите…» + **Подключить по Wi‑Fi** — **PASS**
- Файлы → диалог подключения Wi‑Fi — **PASS**
- Возврат на H2C: статус печати снова виден

## Эмулятор 280/320
| Кейс | Итог |
|---|---|
| 280×640 font 1.0 | **FAIL/env** — Pixel Launcher ANR, приложение не удерживает UI |
| 280×640 font 1.3 | **WEAK** — модель видна, вкладки Печать в дереве не пойманы автотестом (узкий EN UI) |
| 320×640 font 1.0 | **PASS** tabs + camera/files gates |
| 320×640 font 1.3 | **PASS** tabs (без Preview в списке) + gates |

UX-001 на 280 dp остаётся открытым (как раньше); 320 dp на эмуляторе проходит.

## OTA
- Проверка тапом по `v0.117` — см. `ota/version_check.txt` (прогон после этого файла).
