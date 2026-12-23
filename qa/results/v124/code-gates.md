# Code-visible gates · v0.124 vs v0.123

Источник: независимый `dexdump -d` APK (`classes.dex` из `%TEMP%\msqa124\MobileSlicer-v0.124.apk` и `v0.123.apk`), не обещание разработчика и не исходники как единственное доказательство.

Живой полный экран камеры этим прогоном **не** открывался: без Wi‑Fi сцена `CameraStage` не создаётся. Code-visible ≠ UI PASS.

## v0.123 · узкое окно и превью 240 dp

`openCamera` дважды вызывает `showThemePanel`:
- wifi-gate: `invoke-virtual … showThemePanel`
- после подготовки диалога: то же

`showThemePanel`:
- `widthPixels - dp(16)` (`const/high16 #4180` = 16.0f)
- затем `Math.min(..., dp(540))` (`const/high16 #4407` = 540.0f)

`attachCameraStage` / `restoreCameraStage`:
- высота wrap = `dp(240)` (`const/high16 #4370` = 240.0f)
- методов `cameraPreviewHeight` / `showCameraPanel` **нет**

`expandCamera`:
- **нет** `setRequestedOrientation`
- **нет** `setCover`
- wrap: `LayoutParams(-1, 0, 1.0f)` плюс кнопка «Закрыть полный экран»
- fullscreen theme + `setLayout(-1,-1)` уже были

`CameraStage` v0.123:
- поля `cover` **нет**
- `fitContent` только вписывает кадр (letterbox), без cover-ветки
- `apply` для ImageView всегда `FIT_CENTER`
- `setCover` **нет**

Это согласуется с жалобой: на широком/альбомном экране окно камеры оставалось ~540 dp. Живое превью 240 dp этим QA не снималось.

## v0.124 · почти полная ширина, 16:9 / ≥280 dp, cover + SENSOR_LANDSCAPE

`openCamera` дважды вызывает `showCameraPanel`, не `showThemePanel`.

`showCameraPanel`:
- `d.show()`
- `setLayout(widthPixels - dp(8), -2)` (`const/high16 #4100` = 8.0f)
- **нет** `Math.min` и **нет** `dp(540)`

`cameraPreviewHeight`:
- `w = max(dp(240), widthPixels - dp(24))`
- `return max(dp(280), round(w * 9 / 16))`
- константы: 240.0f `#4370`, 24.0f `#41c0`, 280.0f `#438c`, 9.0f `#4110`, 16.0f `#4180`

`attachCameraStage` кладёт wrap с высотой `cameraPreviewHeight()`, не `dp(240)`.
`restoreCameraStage` то же; плюс `setCover(false)` и `restoreCameraOrientation()`.

`expandCamera`:
- сохраняет `getRequestedOrientation` в `cameraSavedOrientation`
- `setRequestedOrientation(6)` = `SCREEN_ORIENTATION_SENSOR_LANDSCAPE`
- `cameraStage.setCover(true)` (`const/4 v1 = 1`)
- wrap `LayoutParams(-1,-1)` MATCH_PARENT
- кнопки «Закрыть полный экран» в этом методе **нет**
- fullscreen flags / immersive сохранены

`CameraStage` v0.124:
- поле `cover:Z`
- `setCover(Z)` пишет флаг и `requestLayout()`
- `fitContent`: если `cover`, кадр **больше** сцены по одной оси (crop), иначе вписывание
- `apply`: ImageView `CENTER_CROP` при cover, иначе `FIT_CENTER`
- `onLayout` по-прежнему только `fitContent` (aspect не растягивается в разные scale X/Y)

`showThemePanel` в v0.124 **остаётся** с cap 540 dp — для темы/прочих диалогов. Камера его больше не вызывает.

## Что это не доказывает

- Нет живого TextureView/JPEG на Fold или эмуляторе.
- Не измерены фактические bounds кадра на полном экране камеры.
- Cover/crop вместо letterbox ожидаем по коду, на экране не подтверждён.
- Поворот в альбом и возврат ориентации на устройстве не подтверждены.
