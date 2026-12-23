# Code-visible gates · v0.122 vs v0.121

Источник: независимый `dexdump -d` APK, не обещание разработчика.
Полные дампы лежат вне отчёта (`C:\Users\Public\msqa122\`), ниже — проверяемые отличия.

## CameraStage pinch

v0.121 `CameraStage$1.onScale`:
- вызывает `getScaleFactor`
- **не** вызывает `getFocusX` / `getFocusY`
- `access$1(CameraStage, F)` — только новый scale

v0.122 `CameraStage$1.onScale`:
- `getScaleFactor`, **`getFocusX`**, **`getFocusY`**
- `access$1(CameraStage, F, F, F)` → `zoomTo(FFF)`
- `zoomTo`: `tx = focusX - (focusX - tx) * (next/scale)` (то же для ty), clamp 1..6

Независимая проверка формулы: точка под фокусом остаётся под фокусом; центральный zoom сдвигает левую точку. Это математика, не живой жест.

## Double-tap

v0.121 `onDoubleTap`: `access$1(this, 2.5f)` — без `MotionEvent.getX/getY`.
v0.122 `onDoubleTap`: `getX`/`getY`, затем `zoomTo(2.5, x, y)`. Повторный double-tap при scale>1.05 делает `resetZoom`.

## Fullscreen dialog

v0.121 `expandCamera`:
- `new Dialog(Context)` без fullscreen theme
- `setContentView(panel)` без MATCH_PARENT
- `setLayout(-1,-1)` только после `show`
- нет `FLAG_FULLSCREEN|LAYOUT_IN_SCREEN|LAYOUT_NO_LIMITS`

v0.122 `expandCamera`:
- theme `0x0103000a` (`Theme_Black_NoTitleBar_Fullscreen`)
- `setContentView(panel, MATCH_PARENT)`
- `setLayout(-1,-1)` до и после `show`
- `addFlags(1792)` = FULLSCREEN|LAYOUT_IN_SCREEN|LAYOUT_NO_LIMITS
- `cameraWrap` width MATCH_PARENT, height weight 1
- не вызывает `showStyledDialog` (тот режет ширину `min(440dp, screen-24)`)

Живой диалог полного экрана камеры этим прогоном не открывался: без Wi‑Fi сцена CameraStage не создаётся.
