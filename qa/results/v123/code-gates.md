# Code-visible gates · v0.123 vs v0.122

Источник: независимый `dexdump -d` APK (`classes.dex` из `output/MobileSlicer-v0.123.apk` и `v0.122.apk`), не обещание разработчика.
Полный дамп v0.123 временно в `%TEMP%\msqa123\dex123.txt`. Выдержка v0.122: `qa/results/v123/dex122-CameraStage.txt`.

Живой полный экран камеры этим прогоном **не** открывался: без Wi‑Fi сцена `CameraStage` не создаётся. Code-visible ≠ UI PASS.

## v0.122 · растяжение MATCH_PARENT

`CameraStage` v0.122:
- `bind`: `FrameLayout.LayoutParams(-1, -1)` = MATCH_PARENT × MATCH_PARENT
- **нет** `onLayout`
- **нет** `fitContent`
- **нет** `setVideoSize`
- **нет** полей `videoW` / `videoH`
- FrameLayout по умолчанию раскладывает ребёнка на всю ширину и высоту сцены

Это согласуется с жалобой: полный экран растягивает кадр, детали выглядят узкими. Живой кадр v0.122 этим QA не снимался.

## v0.123 · вписывание по соотношению сторон

`CameraStage.<init>`:
- `videoW = 16`, `videoH = 9`

`bind` по-прежнему делает `addView(..., MATCH_PARENT)`, но `onLayout` **не** вызывает `super.onLayout`:
- `onLayout` → только `fitContent()`

`fitContent`:
- берёт `getWidth`/`getHeight` сцены и `videoW`/`videoH`
- сравнивает aspect сцены и видео
- считает ширину/высоту кадра с сохранением пропорции
- центрирует: `left=(vw-cw)/2`, `top=(vh-ch)/2`
- вызывает `content.layout(left, top, left+cw, top+ch)`

`setVideoSize(II)`:
- отбрасывает w≤0 или h≤0
- пишет `videoW`/`videoH` и `requestLayout()`

Вызовы `setVideoSize` в APK v0.123 (три места):
1. `MainActivity$12.onVideoSizeChanged(VideoSize)` — ExoPlayer listener: width/height, swap при rotation 90/270, учёт `pixelWidthHeightRatio`, затем `cameraStage.setVideoSize`
2. JPEG A1: `Bitmap.getWidth/getHeight` → `setVideoSize`
3. VideoView prepared: `MediaPlayer.getVideoWidth/getVideoHeight` → `setVideoSize`, затем `VideoView.start`

Щипок: `onScale` по-прежнему берёт `getFocusX/Y`. `zoomTo` теперь вычитает `content.getLeft/getTop` — нужно из‑за полей вокруг кадра.

## Что это не доказывает

- Нет живого TextureView/JPEG на Fold или эмуляторе.
- Не измерены фактические bounds кадра на полном экране.
- Чёрные поля вместо растяжения ожидаемы по коду, на экране не подтверждены.
