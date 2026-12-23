# v0.117 · камера H2C на Fold 6 (SM-F956B / RFCX7071S8J)

## Вердикт
**Живое видео получено.** UI: `● Видео в реальном времени` сразу после «Смотреть» (ExoPlayer `onRenderedFirstFrame`).

## Артефакт
| Поле | Значение |
|---|---|
| APK | `output/MobileSlicer-v0.117.apk` |
| versionCode / versionName | 117 / 0.117 |
| SHA-256 | `706EA12D95064011221E5A1448A3EE72F596FA8ED0CBC59E2A3A6871BB40C852` |
| Размер | 30 566 762 байт |

## Что сделано
1. Код доступа H2C взят из `%APPDATA%\BambuStudio\BambuStudio.conf` (SN `31B8BP612400429`), без печати секрета.
2. Wi‑Fi подключение на Fold 6: статус печати 28–32%, стол/сопло, AMS — OK.
3. С ПК: RTSPS `:322` открыт, Digest DESCRIBE → 200, SDP H264 `/streaming/live/1`.
4. v0.116 MediaPlayer падал с `what=100` (`MEDIA_ERROR_SERVER_DIED`); UI врал «PLAY 100».
5. v0.117: тот же TLS/Digest-туннель + **ExoPlayer RtspMediaSource** (TCP). Камера открылась.

## Доказательства
- `qa/results/v117/cam_test117.py` → `LIVE_OK 0`
- UI-дамп: `● Видео в реальном времени`
- Screencap кадра: на Fold multi-display/`FLAG_SECURE` adb `screencap` ненадёжен; опираемся на колбэк первого кадра и текст статуса.

## Ограничения
- Рабочий Drive канал **не** менялся (нужен независимый GO).
- Команды принтеру (пауза/стоп) не отправлялись.
