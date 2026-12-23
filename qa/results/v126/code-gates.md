# Code-visible gates · v0.126 APK dexdump

Живой полный экран камеры этим дампом **не** доказан. Code-visible ≠ UI PASS.

dexdump encoding: `utf-8`

- `expandCamera`: да
- `collapseCamera`: да
- `restoreCameraOrientation`: нет
- `attachCameraStage`: да
- `restoreCameraStage`: да
- `showCameraPanel`: да
- `openCamera`: да
- `openSkipObjects`: да
- `showSkipPicker`: да
- `refreshFarm`: да
- `showFarmBoard`: да
- `showCloudPanel`: да
- `setRequestedOrientation`: нет
- `SENSOR_LANDSCAPE`: нет
- `setCover`: да

## Invokes

```
## fitContent invokes=11
  4a719a: 6e10 40f1 0800                         |0005: invoke-virtual {v8}, Lru/mobile/slicer/CameraStage;.getWidth:()I // method@f140
  4a71a2: 6e10 3ef1 0800                         |0009: invoke-virtual {v8}, Lru/mobile/slicer/CameraStage;.getHeight:()I // method@f13e
  4a71f0: 7110 c2a9 0300                         |0030: invoke-static {v3}, Ljava/lang/Math;.round:(F)I // method@a9c2
  4a71f8: 7120 b5a9 2700                         |0034: invoke-static {v7, v2}, Ljava/lang/Math;.max:(II)I // method@a9b5
  4a7208: 7110 c2a9 0400                         |003c: invoke-static {v4}, Ljava/lang/Math;.round:(F)I // method@a9c2
  4a7210: 7120 b5a9 2700                         |0040: invoke-static {v7, v2}, Ljava/lang/Math;.max:(II)I // method@a9b5
  4a7226: 7110 c2a9 0400                         |004b: invoke-static {v4}, Ljava/lang/Math;.round:(F)I // method@a9c2
  4a722e: 7120 b5a9 2700                         |004f: invoke-static {v7, v2}, Ljava/lang/Math;.max:(II)I // method@a9b5
  4a723c: 7110 c2a9 0300                         |0056: invoke-static {v3}, Ljava/lang/Math;.round:(F)I // method@a9c2
  4a7244: 7120 b5a9 2700                         |005a: invoke-static {v7, v2}, Ljava/lang/Math;.max:(II)I // method@a9b5
  4a726a: 6e53 8909 0421                         |006d: invoke-virtual {v4, v0, v1, v2, v3}, Landroid/view/View;.layout:(IIII)V // method@0989
  -- consts/sget --
  4a71e0: 1217                                   |0028: const/4 v7, #int 1 // #1

## setCover invokes=1
  4a7336: 6e10 46f1 0100                         |0007: invoke-virtual {v1}, Lru/mobile/slicer/CameraStage;.requestLayout:()V // method@f146
  -- consts/sget --

## attachCameraStage invokes=34
  4c3f58: 6e20 acf8 8700                         |0000: invoke-virtual {v7, v8}, Lru/mobile/slicer/MainActivity;.removeCameraStage:(Landroid/widget/LinearLayout;)V // method@f8ac
  4c3f66: 7020 35f1 7000                         |0007: invoke-direct {v0, v7}, Lru/mobile/slicer/CameraStage;.<init>:(Landroid/content/Context;)V // method@f135
  4c3f6c: 6e10 3009 0900                         |000a: invoke-virtual {v9}, Landroid/view/View;.getContentDescription:()Ljava/lang/CharSequence; // method@0930
  4c3f74: 6e20 4bf1 1000                         |000e: invoke-virtual {v0, v1}, Lru/mobile/slicer/CameraStage;.setContentDescription:(Ljava/lang/CharSequence;)V // method@f14b
  4c3f7e: 7020 65f4 7100                         |0013: invoke-direct {v1, v7}, Lru/mobile/slicer/MainActivity$$ExternalSyntheticLambda407;.<init>:(Lru/mobile/slicer/MainActivity;)V // method@f465
  4c3f84: 6e30 3bf1 9001                         |0016: invoke-virtual {v0, v9, v1}, Lru/mobile/slicer/CameraStage;.bind:(Landroid/view/View;Ljava/lang/Runnable;)V // method@f13b
  4c3f92: 7020 f60b 7900                         |001d: invoke-direct {v9, v7}, Landroid/widget/FrameLayout;.<init>:(Landroid/content/Context;)V // method@0bf6
  4c3f9c: 6e20 140c 1900                         |0022: invoke-virtual {v9, v1}, Landroid/widget/FrameLayout;.setTag:(Ljava/lang/Object;)V // method@0c14
  4c3fac: 7030 f30b 2102                         |002a: invoke-direct {v1, v2, v2}, Landroid/widget/FrameLayout$LayoutParams;.<init>:(II)V // method@0bf3
  4c3fb2: 6e30 fb0b 0901                         |002d: invoke-virtual {v9, v0, v1}, Landroid/widget/FrameLayout;.addView:(Landroid/view/View;Landroid/view/ViewGroup$LayoutParams;)V // method@0bfb
  4c3fc6: 6e40 aff6 3710                         |0037: invoke-virtual {v7, v3, v0, v1}, Lru/mobile/slicer/MainActivity;.label:(Ljava/lang/String;II)Landroid/widget/TextView; // method@f6af
  4c3fd8: 7110 99fa 0100                         |0040: invoke-static {v1}, Lru/mobile/slicer/UiLanguage;.tr:(Ljava/lang/String;)Ljava/lang/String; // method@fa99
  4c3fe0: 6e20 c80c 1000                         |0044: invoke-virtual {v0, v1}, Landroid/widget/TextView;.setContentDescription:(Ljava/lang/CharSequence;)V // method@0cc8
  4c3fea: 6e20 cc0c 1000                         |0049: invoke-virtual {v0, v1}, Landroid/widget/TextView;.setGravity:(I)V // method@0ccc
  4c3ff4: 6e20 78f6 1700                         |004e: invoke-virtual {v7, v1}, Lru/mobile/slicer/MainActivity;.dp:(F)I // method@f678
  4c3ffc: 6e20 d20c 3000                         |0052: invoke-virtual {v0, v3}, Landroid/widget/TextView;.setMinWidth:(I)V // method@0cd2
  4c4002: 6e20 78f6 1700                         |0055: invoke-virtual {v7, v1}, Lru/mobile/slicer/MainActivity;.dp:(F)I // method@f678
  4c400a: 6e20 d00c 3000                         |0059: invoke-virtual {v0, v3}, Landroid/widget/TextView;.setMinHeight:(I)V // method@0cd0
  4c4024: 6e40 8bf8 3754                         |0066: invoke-virtual {v7, v3, v4, v5}, Lru/mobile/slicer/MainActivity;.outlined:(III)Landroid/graphics/drawable/GradientDrawable; // method@f88b
  4c402c: 6e20 c10c 3000                         |006a: invoke-virtual {v0, v3}, Landroid/widget/TextView;.setBackground:(Landroid/graphics/drawable/Drawable;)V // method@0cc1
  4c4036: 6e20 78f6 1700                         |006f: invoke-virtual {v7, v1}, Lru/mobile/slicer/MainActivity;.dp:(F)I // method@f678
  4c403e: 6e20 78f6 1700                         |0073: invoke-virtual {v7, v1}, Lru/mobile/slicer/MainActivity;.dp:(F)I // method@f678
  4c404a: 7040 f40b 4351                         |0079: invoke-direct {v3, v4, v1, v5}, Landroid/widget/FrameLayout$LayoutParams;.<init>:(III)V // method@0bf4
  4c4054: 6e20 78f6 1700                         |007e: invoke-virtual {v7, v1}, Lru/mobile/slicer/MainActivity;.dp:(F)I // method@f678
  4c405c: 6e20 78f6 1700                         |0082: invoke-virtual {v7, v1}, Lru/mobile/slicer/MainActivity;.dp:(F)I // method@f678
  4c4064: 6e20 78f6 1700                         |0086: invoke-virtual {v7, v1}, Lru/mobile/slicer/MainActivity;.dp:(F)I // method@f678
  4c406e: 6e56 f50b 4315                         |008b: invoke-virtual {v3, v4, v5, v1, v6}, Landroid/widget/FrameLayout$LayoutParams;.setMargins:(IIII)V // method@0bf5
  4c4074: 6e30 fb0b 0903                         |008e: invoke-virtual {v9, v0, v3}, Landroid/widget/FrameLayout;.addView:(Landroid/view/View;Landroid/view/ViewGroup$LayoutParams;)V // method@0bfb
  4c407e: 7020 67f4 7100                         |0093: invoke-direct {v1, v7}, Lru/mobile/slicer/MainActivity$$ExternalSyntheticLambda408;.<init>:(Lru/mobile/slicer/MainActivity;)V // method@f467
  4c4084: 6e20 d50c 1000                         |0096: invoke-virtual {v0, v1}, Landroid/widget/TextView;.setOnClickListener:(Landroid/view/View$OnClickListener;)V // method@0cd5
  4c408e: 6e10 4df6 0700                         |009b: invoke-virtual {v7}, Lru/mobile/slicer/MainActivity;.cameraPreviewHeight:()I // method@f64d
  4c4096: 7030 2a0c 2001                         |009f: invoke-direct {v0, v2, v1}, Landroid/widget/LinearLayout$LayoutParams;.<init>:(II)V // method@0c2a
  4c409c: 6e40 300c 9806                         |00a2: invoke-virtual {v8, v9, v6, v0}, Landroid/widget/LinearLayout;.addView:(Landroid/view/View;ILandroid/view/ViewGroup$LayoutParams;)V // method@0c30
  4c40ac: 6e40 caf8 8709                         |00aa: invoke-virtual {v7, v8, v9, v0}, Lru/mobile/slicer/MainActivity;.sectionNote:(Landroid/widget/LinearLayout;Ljava/lang/String;I)V // method@f8ca
  -- consts/sget --
  4c3f98: 1a01 31a2                              |0020: const-string v1, "cameraWrap" // string@a231
  4c3faa: 12f2                                   |0029: const/4 v2, #int -1 // #ff
  4c3fb8: 1300 1600                              |0030: const/16 v0, #int 22 // #16
  4c3fc0: 1b03 e123 0100                         |0034: const-string/jumbo v3, "⛶" // string@000123e1
  4c3fd2: 1b01 6122 0100                         |003d: const-string/jumbo v1, "Развернуть видео на весь экран" // string@00012261
  4c3fe6: 1301 1100                              |0047: const/16 v1, #int 17 // #11
  4c3ff0: 1501 4042                              |004c: const/high16 v1, #int 1111490560 // #4240
  4c4020: 1305 0900                              |0064: const/16 v5, #int 9 // #9
  4c4046: 1305 3500                              |0077: const/16 v5, #int 53 // #35
  4c4050: 1501 0041                              |007c: const/high16 v1, #int 1090519040 // #4100
  4c406c: 1206                                   |008a: const/4 v6, #int 0 // #0
  4c40a2: 1b09 1920 0100                         |00a5: const-string/jumbo v9, "Значок ⛶ — на весь экран. Щипок или двойное касание — увеличить." // string@00012019

## collapseCamera invokes=3
  4c4c32: 6e10 b5f8 0200                         |0005: invoke-virtual {v2}, Lru/mobile/slicer/MainActivity;.restoreCameraStage:()V // method@f8b5
  4c4c3c: 6e10 7400 0000                         |000a: invoke-virtual {v0}, Landroid/app/Dialog;.isShowing:()Z // method@0074
  4c4c48: 6e10 7100 0000                         |0010: invoke-virtual {v0}, Landroid/app/Dialog;.dismiss:()V // method@0071
  -- consts/sget --
  4c4c2c: 1201                                   |0002: const/4 v1, #int 0 // #0

## expandCamera invokes=36
  4c71e8: 6e10 050c 0000                         |0014: invoke-virtual {v0}, Landroid/widget/FrameLayout;.getParent:()Landroid/view/ViewParent; // method@0c05
  4c71fc: 6e20 080a 1000                         |001e: invoke-virtual {v0, v1}, Landroid/view/ViewGroup;.removeView:(Landroid/view/View;)V // method@0a08
  4c720c: 7030 7000 7001                         |0026: invoke-direct {v0, v7, v1}, Landroid/app/Dialog;.<init>:(Landroid/content/Context;I)V // method@0070
  4c7218: 6e20 7500 1000                         |002c: invoke-virtual {v0, v1}, Landroid/app/Dialog;.requestWindowFeature:(I)Z // method@0075
  4c721e: 6e10 60f6 0700                         |002f: invoke-virtual {v7}, Lru/mobile/slicer/MainActivity;.col:()Landroid/widget/LinearLayout; // method@f660
  4c722a: 6e20 3c0c 3200                         |0035: invoke-virtual {v2, v3}, Landroid/widget/LinearLayout;.setBackgroundColor:(I)V // method@0c3c
  4c7236: 7030 f809 5405                         |003b: invoke-direct {v4, v5, v5}, Landroid/view/ViewGroup$LayoutParams;.<init>:(II)V // method@09f8
  4c723c: 6e20 3f0c 4200                         |003e: invoke-virtual {v2, v4}, Landroid/widget/LinearLayout;.setLayoutParams:(Landroid/view/ViewGroup$LayoutParams;)V // method@0c3f
  4c7248: 6e20 4df1 6400                         |0044: invoke-virtual {v4, v6}, Lru/mobile/slicer/CameraStage;.setExpandAction:(Ljava/lang/Runnable;)V // method@f14d
  4c7252: 6e20 4cf1 1400                         |0049: invoke-virtual {v4, v1}, Lru/mobile/slicer/CameraStage;.setCover:(Z)V // method@f14c
  4c726a: 6e20 db0c 6400                         |0055: invoke-virtual {v4, v6}, Landroid/widget/TextView;.setText:(Ljava/lang/CharSequence;)V // method@0cdb
  4c727a: 7110 99fa 0600                         |005d: invoke-static {v6}, Lru/mobile/slicer/UiLanguage;.tr:(Ljava/lang/String;)Ljava/lang/String; // method@fa99
  4c7282: 6e20 c80c 6400                         |0061: invoke-virtual {v4, v6}, Landroid/widget/TextView;.setContentDescription:(Ljava/lang/CharSequence;)V // method@0cc8
  4c7290: 7030 2a0c 5605                         |0068: invoke-direct {v6, v5, v5}, Landroid/widget/LinearLayout$LayoutParams;.<init>:(II)V // method@0c2a
  4c7296: 6e20 130c 6400                         |006b: invoke-virtual {v4, v6}, Landroid/widget/FrameLayout;.setLayoutParams:(Landroid/view/ViewGroup$LayoutParams;)V // method@0c13
  4c72a4: 7030 2a0c 5605                         |0072: invoke-direct {v6, v5, v5}, Landroid/widget/LinearLayout$LayoutParams;.<init>:(II)V // method@0c2a
  4c72aa: 6e30 310c 4206                         |0075: invoke-virtual {v2, v4, v6}, Landroid/widget/LinearLayout;.addView:(Landroid/view/View;Landroid/view/ViewGroup$LayoutParams;)V // method@0c31
  4c72b4: 7030 f809 5405                         |007a: invoke-direct {v4, v5, v5}, Landroid/view/ViewGroup$LayoutParams;.<init>:(II)V // method@09f8
  4c72ba: 6e30 7900 2004                         |007d: invoke-virtual {v0, v2, v4}, Landroid/app/Dialog;.setContentView:(Landroid/view/View;Landroid/view/ViewGroup$LayoutParams;)V // method@0079
  4c72c0: 6e20 7700 1000                         |0080: invoke-virtual {v0, v1}, Landroid/app/Dialog;.setCancelable:(Z)V // method@0077
  4c72ca: 7030 67f2 7100                         |0085: invoke-direct {v1, v7, v0}, Lru/mobile/slicer/MainActivity$$ExternalSyntheticLambda178;.<init>:(Lru/mobile/slicer/MainActivity;Landroid/app/Dialog;)V // method@f267
  4c72d0: 6e20 7a00 1000                         |0088: invoke-virtual {v0, v1}, Landroid/app/Dialog;.setOnDismissListener:(Landroid/content/DialogInterface$OnDismissListener;)V // method@007a
  4c72d6: 6e10 7300 0000                         |008b: invoke-virtual {v0}, Landroid/app/Dialog;.getWindow:()Landroid/view/Window; // method@0073
  4c72e6: 7020 a503 3200                         |0093: invoke-direct {v2, v3}, Landroid/graphics/drawable/ColorDrawable;.<init>:(I)V // method@03a5
  4c72ec: 6e20 4e0a 2100                         |0096: invoke-virtual {v1, v2}, Landroid/view/Window;.setBackgroundDrawable:(Landroid/graphics/drawable/Drawable;)V // method@0a4e
  4c72f2: 6e30 510a 5105                         |0099: invoke-virtual {v1, v5, v5}, Landroid/view/Window;.setLayout:(II)V // method@0a51
  4c72fc: 6e20 410a 2100                         |009e: invoke-virtual {v1, v2}, Landroid/view/Window;.addFlags:(I)V // method@0a41
  4c7302: 6e10 7b00 0000                         |00a1: invoke-virtual {v0}, Landroid/app/Dialog;.show:()V // method@007b
  4c7308: 6e10 7300 0000                         |00a4: invoke-virtual {v0}, Landroid/app/Dialog;.getWindow:()Landroid/view/Window; // method@0073
  4c7314: 6e10 7300 0000                         |00aa: invoke-virtual {v0}, Landroid/app/Dialog;.getWindow:()Landroid/view/Window; // method@0073
  4c731c: 6e30 510a 5105                         |00ae: invoke-virtual {v1, v5, v5}, Landroid/view/Window;.setLayout:(II)V // method@0a51
  4c7322: 6e10 7300 0000                         |00b1: invoke-virtual {v0}, Landroid/app/Dialog;.getWindow:()Landroid/view/Window; // method@0073
  4c732a: 6e10 480a 0000                         |00b5: invoke-virtual {v0}, Landroid/view/Window;.getDecorView:()Landroid/view/View; // method@0a48
  4c7336: 6e20 da09 1000                         |00bb: invoke-virtual {v0, v1}, Landroid/view/View;.setSystemUiVisibility:(I)V // method@09da
  4c7344: 7020 69f2 7100                         |00c2: invoke-direct {v1, v7}, Lru/mobile/slicer/MainActivity$$ExternalSyntheticLambda179;.<init>:(Lru/mobile/slicer/MainActivity;)V // method@f269
  4c734a: 6e20 0e0c 1000                         |00c5: invoke-virtual {v0, v1}, Landroid/widget/FrameLayout;.post:(Ljava/lang/Runnable;)Z // method@0c0e
  -- consts/sget --
  4c7206: 1401 0a00 0301                         |0023: const v1, #float 2.40609e-38 // #0103000a
  4c7216: 1211                                   |002b: const/4 v1, #int 1 // #1
  4c7226: 1503 00ff                              |0033: const/high16 v3, #int -16777216 // #ff00
  4c7234: 12f5                                   |003a: const/4 v5, #int -1 // #ff
  4c7246: 1206                                   |0043: const/4 v6, #int 0 // #0
  4c7264: 1b06 e123 0100                         |0052: const-string/jumbo v6, "⛶" // string@000123e1
  4c7274: 1b06 8122 0100                         |005a: const-string/jumbo v6, "Свернуть видео" // string@00012281
  4c72f8: 1302 0007                              |009c: const/16 v2, #int 1792 // #700
  4c7332: 1301 0617                              |00b9: const/16 v1, #int 5894 // #1706

## openSkipObjects invokes=25
  4d6856: 7100 7aaa 0000                         |0017: invoke-static {}, Ljava/lang/System;.currentTimeMillis:()J // method@aa7a
  4d687e: 7120 6ff9 1000                         |002b: invoke-static {v0, v1}, Lru/mobile/slicer/PrintControl;.allowed:(Lorg/json/JSONObject;Ljava/lang/String;)Z // method@f96f
  4d6896: 7020 85fa 5600                         |0037: invoke-direct {v6, v5}, Lru/mobile/slicer/UiLanguage$Builder;.<init>:(Landroid/content/Context;)V // method@fa85
  4d68a2: 7110 99fa 0000                         |003d: invoke-static {v0}, Lru/mobile/slicer/UiLanguage;.tr:(Ljava/lang/String;)Ljava/lang/String; // method@fa99
  4d68aa: 6e20 8dfa 0600                         |0041: invoke-virtual {v6, v0}, Lru/mobile/slicer/UiLanguage$Builder;.setTitle:(Ljava/lang/CharSequence;)Landroid/app/AlertDialog$Builder; // method@fa8d
  4d68b8: 7110 99fa 0000                         |0048: invoke-static {v0}, Lru/mobile/slicer/UiLanguage;.tr:(Ljava/lang/String;)Ljava/lang/String; // method@fa99
  4d68c0: 6e20 5300 0600                         |004c: invoke-virtual {v6, v0}, Landroid/app/AlertDialog$Builder;.setMessage:(Ljava/lang/CharSequence;)Landroid/app/AlertDialog$Builder; // method@0053
  4d68cc: 7020 e1f3 5000                         |0052: invoke-direct {v0, v5}, Lru/mobile/slicer/MainActivity$$ExternalSyntheticLambda348;.<init>:(Lru/mobile/slicer/MainActivity;)V // method@f3e1
  4d68d8: 6e30 5800 3600                         |0058: invoke-virtual {v6, v3, v0}, Landroid/app/AlertDialog$Builder;.setPositiveButton:(Ljava/lang/CharSequence;Landroid/content/DialogInterface$OnClickListener;)Landroid/app/AlertDialog$Builder; // method@0058
  4d68e0: 6e30 5500 2601                         |005c: invoke-virtual {v6, v2, v1}, Landroid/app/AlertDialog$Builder;.setNegativeButton:(Ljava/lang/CharSequence;Landroid/content/DialogInterface$OnClickListener;)Landroid/app/AlertDialog$Builder; // method@0055
  4d68e8: 6e10 5c00 0600                         |0060: invoke-virtual {v6}, Landroid/app/AlertDialog$Builder;.show:()Landroid/app/AlertDialog; // method@005c
  4d68f0: 6e20 edf8 6500                         |0064: invoke-virtual {v5, v6}, Lru/mobile/slicer/MainActivity;.skipJobFile:(Lru/mobile/slicer/PrinterStatus;)Ljava/io/File; // method@f8ed
  4d6900: 7020 85fa 5600                         |006c: invoke-direct {v6, v5}, Lru/mobile/slicer/UiLanguage$Builder;.<init>:(Landroid/content/Context;)V // method@fa85
  4d690c: 7110 99fa 0000                         |0072: invoke-static {v0}, Lru/mobile/slicer/UiLanguage;.tr:(Ljava/lang/String;)Ljava/lang/String; // method@fa99
  4d6914: 6e20 8dfa 0600                         |0076: invoke-virtual {v6, v0}, Lru/mobile/slicer/UiLanguage$Builder;.setTitle:(Ljava/lang/CharSequence;)Landroid/app/AlertDialog$Builder; // method@fa8d
  4d6922: 7110 99fa 0000                         |007d: invoke-static {v0}, Lru/mobile/slicer/UiLanguage;.tr:(Ljava/lang/String;)Ljava/lang/String; // method@fa99
  4d692a: 6e20 5300 0600                         |0081: invoke-virtual {v6, v0}, Landroid/app/AlertDialog$Builder;.setMessage:(Ljava/lang/CharSequence;)Landroid/app/AlertDialog$Builder; // method@0053
  4d6936: 7020 e3f3 5000                         |0087: invoke-direct {v0, v5}, Lru/mobile/slicer/MainActivity$$ExternalSyntheticLambda349;.<init>:(Lru/mobile/slicer/MainActivity;)V // method@f3e3
  4d6942: 6e30 5800 3600                         |008d: invoke-virtual {v6, v3, v0}, Landroid/app/AlertDialog$Builder;.setPositiveButton:(Ljava/lang/CharSequence;Landroid/content/DialogInterface$OnClickListener;)Landroid/app/AlertDialog$Builder; // method@0058
  4d694a: 6e30 5500 2601                         |0091: invoke-virtual {v6, v2, v1}, Landroid/app/AlertDialog$Builder;.setNegativeButton:(Ljava/lang/CharSequence;Landroid/content/DialogInterface$OnClickListener;)Landroid/app/AlertDialog$Builder; // method@0055
  4d6952: 6e10 5c00 0600                         |0095: invoke-virtual {v6}, Landroid/app/AlertDialog$Builder;.show:()Landroid/app/AlertDialog; // method@005c
  4d696a: 7152 95fa 3514                         |00a1: invoke-static {v5, v3, v4, v1, v2}, Lru/mobile/slicer/UiLanguage;.progress:(Landroid/content/Context;Ljava/lang/CharSequence;Ljava/lang/CharSequence;ZZ)Landroid/app/ProgressDialog; // method@fa95
  4d697a: 7056 e7f3 5310                         |00a9: invoke-direct {v3, v5, v0, v1, v6}, Lru/mobile/slicer/MainActivity$$ExternalSyntheticLambda350;.<init>:(Lru/mobile/slicer/MainActivity;Ljava/io/File;Landroid/app/ProgressDialog;Lru/mobile/slicer/PrinterStatus;)V // method@f3e7
  4d6980: 7020 85aa 3200                         |00ac: invoke-direct {v2, v3}, Ljava/lang/Thread;.<init>:(Ljava/lang/Runnable;)V // method@aa85
  4d6986: 6e10 9baa 0200                         |00af: invoke-virtual {v2}, Ljava/lang/Thread;.start:()V // method@aa9b
  -- consts/sget --
  4d684c: 1241                                   |0012: const/4 v1, #int 4 // #4
  4d6864: 1602 3075                              |001e: const-wide/16 v2, #int 30000 // #7530
  4d6878: 1b01 3a0c 0100                         |0028: const-string/jumbo v1, "skip_objects" // string@00010c3a
  4d6886: 1201                                   |002f: const/4 v1, #int 0 // #0
  4d6888: 1b02 0320 0100                         |0030: const-string/jumbo v2, "Закрыть" // string@00012003
  4d689c: 1b00 4a22 0100                         |003a: const-string/jumbo v0, "Пропуск недоступен" // string@0001224a
  4d68b2: 1b00 4d22 0100                         |0045: const-string/jumbo v0, "Пропускать объект можно только во время печати или паузы. Обновите состояние и повторите." // string@0001224d
  4d68d2: 1b03 4021 0100                         |0055: const-string/jumbo v3, "Обновить" // string@00012140
  4d6906: 1b00 3121 0100                         |006f: const-string/jumbo v0, "Нет списка объектов" // string@00012131
  4d691c: 1b00 6823 0100                         |007a: const-string/jumbo v0, "Чтобы пропустить бракованную копию, нужен файл текущего задания с отдельными объектами. Откройте этот .gcode.3mf или нарежьте модель с копиями в этой версии." // string@00012368
  4d693c: 1b03 3c23 0100                         |008a: const-string/jumbo v3, "Файлы принтера" // string@0001233c
  4d695a: 1211                                   |0099: const/4 v1, #int 1 // #1
  4d695c: 1202                                   |009a: const/4 v2, #int 0 // #0
  4d695e: 1b03 4b22 0100                         |009b: const-string/jumbo v3, "Пропуск объекта" // string@0001224b
  4d6964: 1b04 5d23 0100                         |009e: const-string/jumbo v4, "Читаем объекты задания…" // string@0001235d

## refreshFarm invokes=7
  4d8724: 6e10 aff8 0300                         |0014: invoke-virtual {v3}, Lru/mobile/slicer/MainActivity;.renderPrintPreserveScroll:()V // method@f8af
  4d8732: 7020 f7ad 1000                         |001b: invoke-direct {v0, v1}, Ljava/util/ArrayList;.<init>:(Ljava/util/Collection;)V // method@adf7
  4d8740: 7040 b9f4 3240                         |0022: invoke-direct {v2, v3, v0, v4}, Lru/mobile/slicer/MainActivity$$ExternalSyntheticLambda54;.<init>:(Lru/mobile/slicer/MainActivity;Ljava/util/ArrayList;Z)V // method@f4b9
  4d8746: 7020 85aa 2100                         |0025: invoke-direct {v1, v2}, Ljava/lang/Thread;.<init>:(Ljava/lang/Runnable;)V // method@aa85
  4d874c: 6e10 9baa 0100                         |0028: invoke-virtual {v1}, Ljava/lang/Thread;.start:()V // method@aa9b
  4d8760: 7130 97fa 4300                         |0032: invoke-static {v3, v4, v0}, Lru/mobile/slicer/UiLanguage;.toast:(Landroid/content/Context;Ljava/lang/CharSequence;I)Landroid/widget/Toast; // method@fa97
  4d8768: 6e10 e20c 0400                         |0036: invoke-virtual {v4}, Landroid/widget/Toast;.show:()V // method@0ce2
  -- consts/sget --
  4d871e: 1210                                   |0011: const/4 v0, #int 1 // #1
  4d8758: 1b04 bc22 0100                         |002e: const-string/jumbo v4, "Сначала дождитесь текущей проверки принтера" // string@000122bc
  4d875e: 1200                                   |0031: const/4 v0, #int 0 // #0

## restoreCameraStage invokes=15
  4d947a: 6e10 050c 0000                         |0007: invoke-virtual {v0}, Landroid/widget/FrameLayout;.getParent:()Landroid/view/ViewParent; // method@0c05
  4d948e: 6e20 080a 1000                         |0011: invoke-virtual {v0, v1}, Landroid/view/ViewGroup;.removeView:(Landroid/view/View;)V // method@0a08
  4d94a2: 6e20 4cf1 1000                         |001b: invoke-virtual {v0, v1}, Lru/mobile/slicer/CameraStage;.setCover:(Z)V // method@f14c
  4d94ac: 6e10 47f1 0000                         |0020: invoke-virtual {v0}, Lru/mobile/slicer/CameraStage;.resetZoom:()V // method@f147
  4d94ba: 7020 3ff3 6200                         |0027: invoke-direct {v2, v6}, Lru/mobile/slicer/MainActivity$$ExternalSyntheticLambda275;.<init>:(Lru/mobile/slicer/MainActivity;)V // method@f33f
  4d94c0: 6e20 4df1 2000                         |002a: invoke-virtual {v0, v2}, Lru/mobile/slicer/CameraStage;.setExpandAction:(Ljava/lang/Runnable;)V // method@f14d
  4d94d8: 6e20 db0c 2000                         |0036: invoke-virtual {v0, v2}, Landroid/widget/TextView;.setText:(Ljava/lang/CharSequence;)V // method@0cdb
  4d94e8: 7110 99fa 0200                         |003e: invoke-static {v2}, Lru/mobile/slicer/UiLanguage;.tr:(Ljava/lang/String;)Ljava/lang/String; // method@fa99
  4d94f0: 6e20 c80c 2000                         |0042: invoke-virtual {v0, v2}, Landroid/widget/TextView;.setContentDescription:(Ljava/lang/CharSequence;)V // method@0cc8
  4d9508: 6e10 4df6 0600                         |004e: invoke-virtual {v6}, Lru/mobile/slicer/MainActivity;.cameraPreviewHeight:()I // method@f64d
  4d9510: 7030 2a0c 2304                         |0052: invoke-direct {v3, v2, v4}, Landroid/widget/LinearLayout$LayoutParams;.<init>:(II)V // method@0c2a
  4d9516: 6e20 130c 3000                         |0055: invoke-virtual {v0, v3}, Landroid/widget/FrameLayout;.setLayoutParams:(Landroid/view/ViewGroup$LayoutParams;)V // method@0c13
  4d9530: 6e10 4df6 0600                         |0062: invoke-virtual {v6}, Lru/mobile/slicer/MainActivity;.cameraPreviewHeight:()I // method@f64d
  4d9538: 7030 2a0c 2405                         |0066: invoke-direct {v4, v2, v5}, Landroid/widget/LinearLayout$LayoutParams;.<init>:(II)V // method@0c2a
  4d953e: 6e40 300c 3041                         |0069: invoke-virtual {v0, v3, v1, v4}, Landroid/widget/LinearLayout;.addView:(Landroid/view/View;ILandroid/view/ViewGroup$LayoutParams;)V // method@0c30
  -- consts/sget --
  4d9498: 1201                                   |0016: const/4 v1, #int 0 // #0
  4d94d2: 1b02 e123 0100                         |0033: const-string/jumbo v2, "⛶" // string@000123e1
  4d94e2: 1b02 6122 0100                         |003b: const-string/jumbo v2, "Развернуть видео на весь экран" // string@00012261
  4d94fa: 12f2                                   |0047: const/4 v2, #int -1 // #ff

## showCameraPanel invokes=10
  4db550: 6e10 7b00 0400                         |0000: invoke-virtual {v4}, Landroid/app/Dialog;.show:()V // method@007b
  4db556: 6e10 7300 0400                         |0003: invoke-virtual {v4}, Landroid/app/Dialog;.getWindow:()Landroid/view/Window; // method@0073
  4db562: 6e10 7300 0400                         |0009: invoke-virtual {v4}, Landroid/app/Dialog;.getWindow:()Landroid/view/Window; // method@0073
  4db570: 7020 a503 2100                         |0010: invoke-direct {v1, v2}, Landroid/graphics/drawable/ColorDrawable;.<init>:(I)V // method@03a5
  4db576: 6e20 4e0a 1000                         |0013: invoke-virtual {v0, v1}, Landroid/view/Window;.setBackgroundDrawable:(Landroid/graphics/drawable/Drawable;)V // method@0a4e
  4db57c: 6e10 7300 0400                         |0016: invoke-virtual {v4}, Landroid/app/Dialog;.getWindow:()Landroid/view/Window; // method@0073
  4db584: 6e10 97f6 0300                         |001a: invoke-virtual {v3}, Lru/mobile/slicer/MainActivity;.getResources:()Landroid/content/res/Resources; // method@f697
  4db58c: 6e10 a602 0000                         |001e: invoke-virtual {v0}, Landroid/content/res/Resources;.getDisplayMetrics:()Landroid/util/DisplayMetrics; // method@02a6
  4db59c: 6e20 78f6 1300                         |0026: invoke-virtual {v3, v1}, Lru/mobile/slicer/MainActivity;.dp:(F)I // method@f678
  4db5a8: 6e30 510a 0401                         |002c: invoke-virtual {v4, v0, v1}, Landroid/view/Window;.setLayout:(II)V // method@0a51
  -- consts/sget --
  4db56e: 1202                                   |000f: const/4 v2, #int 0 // #0
  4db598: 1501 0041                              |0024: const/high16 v1, #int 1090519040 // #4100
  4db5a6: 12e1                                   |002b: const/4 v1, #int -2 // #fe

## showCloudPanel invokes=12
  4db5c4: 7020 6f00 5000                         |0002: invoke-direct {v0, v5}, Landroid/app/Dialog;.<init>:(Landroid/content/Context;)V // method@006f
  4db5d0: 6e30 72f6 0501                         |0008: invoke-virtual {v5, v0, v1}, Lru/mobile/slicer/MainActivity;.dialogPanel:(Landroid/app/Dialog;Ljava/lang/String;)Landroid/widget/LinearLayout; // method@f672
  4db5e2: 6e40 caf8 1532                         |0011: invoke-virtual {v5, v1, v2, v3}, Lru/mobile/slicer/MainActivity;.sectionNote:(Landroid/widget/LinearLayout;Ljava/lang/String;I)V // method@f8ca
  4db5f2: 6e40 caf8 1532                         |0019: invoke-virtual {v5, v1, v2, v3}, Lru/mobile/slicer/MainActivity;.sectionNote:(Landroid/widget/LinearLayout;Ljava/lang/String;I)V // method@f8ca
  4db602: 6e40 caf8 1532                         |0021: invoke-virtual {v5, v1, v2, v3}, Lru/mobile/slicer/MainActivity;.sectionNote:(Landroid/widget/LinearLayout;Ljava/lang/String;I)V // method@f8ca
  4db610: 7020 2bf4 5300                         |0028: invoke-direct {v3, v5}, Lru/mobile/slicer/MainActivity$$ExternalSyntheticLambda381;.<init>:(Lru/mobile/slicer/MainActivity;)V // method@f42b
  4db61c: 6e53 33f6 1524                         |002e: invoke-virtual {v5, v1, v4, v2, v3}, Lru/mobile/slicer/MainActivity;.action:(Landroid/widget/LinearLayout;Ljava/lang/String;ILjava/lang/Runnable;)V // method@f633
  4db62a: 7030 2df4 5300                         |0035: invoke-direct {v3, v5, v0}, Lru/mobile/slicer/MainActivity$$ExternalSyntheticLambda382;.<init>:(Lru/mobile/slicer/MainActivity;Landroid/app/Dialog;)V // method@f42d
  4db636: 6e53 33f6 1524                         |003b: invoke-virtual {v5, v1, v4, v2, v3}, Lru/mobile/slicer/MainActivity;.action:(Landroid/widget/LinearLayout;Ljava/lang/String;ILjava/lang/Runnable;)V // method@f633
  4db644: 7020 2ff4 0300                         |0042: invoke-direct {v3, v0}, Lru/mobile/slicer/MainActivity$$ExternalSyntheticLambda383;.<init>:(Landroid/app/Dialog;)V // method@f42f
  4db650: 6e53 33f6 1524                         |0048: invoke-virtual {v5, v1, v4, v2, v3}, Lru/mobile/slicer/MainActivity;.action:(Landroid/widget/LinearLayout;Ljava/lang/String;ILjava/lang/Runnable;)V // method@f633
  4db656: 6e20 def8 0500                         |004b: invoke-virtual {v5, v0}, Lru/mobile/slicer/MainActivity;.showCameraPanel:(Landroid/app/Dialog;)V // method@f8de
  -- consts/sget --
  4db5ca: 1b01 2520 0100                         |0005: const-string/jumbo v1, "Интернет и облако" // string@00012025
  4db5d8: 1b02 8b22 0100                         |000c: const-string/jumbo v2, "Сейчас слайсер работает с принтером по домашней Wi‑Fi." // string@0001228b
  4db5e8: 1b02 7b21 0100                         |0014: const-string/jumbo v2, "Официального облачного входа для стороннего приложения на телефоне Bambu Lab не даёт. Bambu Connect есть только на компьютере. Режим разработчика работает только в домашней сети и отключает облако." // string@0001217b
  4db5f8: 1b02 5b23 0100                         |001c: const-string/jumbo v2, "Через интернет принтеры можно смотреть и вести в официальном Bambu Handy. Локальная Wi‑Fi в этом слайсере остаётся." // string@0001235b
  4db616: 1b04 6921 0100                         |002b: const-string/jumbo v4, "Открыть Bambu Handy" // string@00012169
  4db630: 1b04 c121 0100                         |0038: const-string/jumbo v4, "Подключить по Wi‑Fi" // string@000121c1
  4db64a: 1b04 0320 0100                         |0045: const-string/jumbo v4, "Закрыть" // string@00012003

## showSkipPicker invokes=37
  4dbee0: 7401 06ae 1000                         |0000: invoke-virtual/range {v16}, Ljava/util/ArrayList;.size:()I // method@ae06
  4dbef2: 7020 85fa ef00                         |0009: invoke-direct {v15, v14}, Lru/mobile/slicer/UiLanguage$Builder;.<init>:(Landroid/content/Context;)V // method@fa85
  4dbefe: 7110 99fa 0000                         |000f: invoke-static {v0}, Lru/mobile/slicer/UiLanguage;.tr:(Ljava/lang/String;)Ljava/lang/String; // method@fa99
  4dbf06: 6e20 8dfa 0f00                         |0013: invoke-virtual {v15, v0}, Lru/mobile/slicer/UiLanguage$Builder;.setTitle:(Ljava/lang/CharSequence;)Landroid/app/AlertDialog$Builder; // method@fa8d
  4dbf14: 7110 99fa 0000                         |001a: invoke-static {v0}, Lru/mobile/slicer/UiLanguage;.tr:(Ljava/lang/String;)Ljava/lang/String; // method@fa99
  4dbf1c: 6e20 5300 0f00                         |001e: invoke-virtual {v15, v0}, Landroid/app/AlertDialog$Builder;.setMessage:(Ljava/lang/CharSequence;)Landroid/app/AlertDialog$Builder; // method@0053
  4dbf2c: 6e30 5800 0f01                         |0026: invoke-virtual {v15, v0, v1}, Landroid/app/AlertDialog$Builder;.setPositiveButton:(Ljava/lang/CharSequence;Landroid/content/DialogInterface$OnClickListener;)Landroid/app/AlertDialog$Builder; // method@0058
  4dbf34: 6e10 5c00 0f00                         |002a: invoke-virtual {v15}, Landroid/app/AlertDialog$Builder;.show:()Landroid/app/AlertDialog; // method@005c
  4dbf40: 7110 4dfa 0000                         |0030: invoke-static {v0}, Lru/mobile/slicer/SliceObjects;.skippedIds:(Lorg/json/JSONObject;)Ljava/util/TreeSet; // method@fa4d
  4dbf4c: 7020 6f00 e400                         |0036: invoke-direct {v4, v14}, Landroid/app/Dialog;.<init>:(Landroid/content/Context;)V // method@006f
  4dbf58: 6e30 72f6 4e01                         |003c: invoke-virtual {v14, v4, v1}, Lru/mobile/slicer/MainActivity;.dialogPanel:(Landroid/app/Dialog;Ljava/lang/String;)Landroid/widget/LinearLayout; // method@f672
  4dbf6a: 6e40 caf8 9e21                         |0045: invoke-virtual {v14, v9, v1, v2}, Lru/mobile/slicer/MainActivity;.sectionNote:(Landroid/widget/LinearLayout;Ljava/lang/String;I)V // method@f8ca
  4dbf74: 7020 820c e100                         |004a: invoke-direct {v1, v14}, Landroid/widget/ScrollView;.<init>:(Landroid/content/Context;)V // method@0c82
  4dbf7a: 6e10 60f6 0e00                         |004d: invoke-virtual {v14}, Lru/mobile/slicer/MainActivity;.col:()Landroid/widget/LinearLayout; // method@f660
  4dbf82: 6e20 830c a100                         |0051: invoke-virtual {v1, v10}, Landroid/widget/ScrollView;.addView:(Landroid/view/View;)V // method@0c83
  4dbf8c: 7401 06ae 1000                         |0056: invoke-virtual/range {v16}, Ljava/util/ArrayList;.size:()I // method@ae06
  4dbf96: 7120 b9a9 5300                         |005b: invoke-static {v3, v5}, Ljava/lang/Math;.min:(II)I // method@a9b9
  4dbfa8: 6e20 78f6 3e00                         |0064: invoke-virtual {v14, v3}, Lru/mobile/slicer/MainActivity;.dp:(F)I // method@f678
  4dbfb0: 6e10 97f6 0e00                         |0068: invoke-virtual {v14}, Lru/mobile/slicer/MainActivity;.getResources:()Landroid/content/res/Resources; // method@f697
  4dbfb8: 6e10 a602 0500                         |006c: invoke-virtual {v5}, Landroid/content/res/Resources;.getDisplayMetrics:()Landroid/util/DisplayMetrics; // method@02a6
  4dbfd0: 7120 b9a9 5300                         |0078: invoke-static {v3, v5}, Ljava/lang/Math;.min:(II)I // method@a9b9
  4dbfda: 7030 2a0c 5203                         |007d: invoke-direct {v2, v5, v3}, Landroid/widget/LinearLayout$LayoutParams;.<init>:(II)V // method@0c2a
  4dbfe0: 6e30 310c 1902                         |0080: invoke-virtual {v9, v1, v2}, Landroid/widget/LinearLayout;.addView:(Landroid/view/View;Landroid/view/ViewGroup$LayoutParams;)V // method@0c31
  4dbfea: 7401 06ae 1000                         |0085: invoke-virtual/range {v16}, Ljava/util/ArrayList;.size:()I // method@ae06
  4dbffe: 7020 99f2 4000                         |008f: invoke-direct {v0, v4}, Lru/mobile/slicer/MainActivity$$ExternalSyntheticLambda1;.<init>:(Landroid/app/Dialog;)V // method@f299
  4dc00a: 6e50 33f6 9ef1                         |0095: invoke-virtual {v14, v9, v1, v15, v0}, Lru/mobile/slicer/MainActivity;.action:(Landroid/widget/LinearLayout;Ljava/lang/String;ILjava/lang/Runnable;)V // method@f633
  4dc010: 6e20 def8 4e00                         |0098: invoke-virtual {v14, v4}, Lru/mobile/slicer/MainActivity;.showCameraPanel:(Landroid/app/Dialog;)V // method@f8de
  4dc01c: 6e20 ffad 8600                         |009e: invoke-virtual {v6, v8}, Ljava/util/ArrayList;.get:(I)Ljava/lang/Object; // method@adff
  4dc02e: 7110 7fa9 0100                         |00a7: invoke-static {v1}, Ljava/lang/Integer;.valueOf:(I)Ljava/lang/Integer; // method@a97f
  4dc036: 6e20 34b0 1000                         |00ab: invoke-virtual {v0, v1}, Ljava/util/TreeSet;.contains:(Ljava/lang/Object;)Z // method@b034
  4dc066: 7110 4caa 0200                         |00c3: invoke-static {v2}, Ljava/lang/String;.valueOf:(Ljava/lang/Object;)Ljava/lang/String; // method@aa4c
  4dc06e: 7020 5caa 2100                         |00c7: invoke-direct {v1, v2}, Ljava/lang/StringBuilder;.<init>:(Ljava/lang/String;)V // method@aa5c
  4dc074: 6e20 45fa 8700                         |00ca: invoke-virtual {v7, v8}, Lru/mobile/slicer/SliceObjects$Item;.label:(I)Ljava/lang/String; // method@fa45
  4dc07c: 6e20 65aa 2100                         |00ce: invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;.append:(Ljava/lang/String;)Ljava/lang/StringBuilder; // method@aa65
  4dc084: 6e10 77aa 0100                         |00d2: invoke-virtual {v1}, Ljava/lang/StringBuilder;.toString:()Ljava/lang/String; // method@aa77
  4dc0a4: 7608 bbf1 0100                         |00e2: invoke-direct/range {v1, v2, v3, v4, v5, v6, v7, v8}, Lru/mobile/slicer/MainActivity$$ExternalSyntheticLambda0;.<init>:(Lru/mobile/slicer/MainActivity;ZLandroid/app/Dialog;Lru/mobile/slicer/PrinterStatus;Ljava/util/ArrayList;Lru/mobile/slicer/SliceObjects$Item;I)V // method@f1bb
  4dc0aa: 6e51 33f6 aedc                         |00e5: invoke-virtual {v14, v10, v12, v13, v1}, Lru/mobile/slicer/MainActivity;.action:(Landroid/widget/LinearLayout;Ljava/lang/String;ILjava/lang/Runnable;)V // method@f633
  -- consts/sget --
  4dbee8: 1221                                   |0004: const/4 v1, #int 2 // #2
  4dbef8: 1b00 4a22 0100                         |000c: const-string/jumbo v0, "Пропуск недоступен" // string@0001224a
  4dbf0e: 1b00 8820 0100                         |0017: const-string/jumbo v0, "На столе один объект. Пропуск работает, только если деталей несколько. Если брак на единственной детали — остановите печать." // string@00012088
  4dbf24: 1b00 dc21 0100                         |0022: const-string/jumbo v0, "Понятно" // string@000121dc
  4dbf2a: 1201                                   |0025: const/4 v1, #int 0 // #0
  4dbf52: 1b01 4f22 0100                         |0039: const-string/jumbo v1, "Пропустить объект" // string@0001224f
  4dbf60: 1b01 9b1f 0100                         |0040: const-string/jumbo v1, "Выберите бракованную копию. Принтер допечатает текущий слой и дальше эту копию печатать не будет. Остальные продолжатся." // string@00011f9b
  4dbf94: 1265                                   |005a: const/4 v5, #int 6 // #6
  4dbfc6: 1406 6666 e63e                         |0073: const v6, #float 0.45 // #3ee66666
  4dbfd8: 12f5                                   |007c: const/4 v5, #int -1 // #ff
  4dbfe6: 120b                                   |0083: const/4 v11, #int 0 // #0
  4dc004: 1b01 0320 0100                         |0092: const-string/jumbo v1, "Закрыть" // string@00012003
  4dc04e: 1211                                   |00b7: const/4 v1, #int 1 // #1
  4dc05a: 1b02 2323 0100                         |00bd: const-string/jumbo v2, "Уже пропущен · " // string@00012323
  4dc062: 1a02 0000                              |00c1: const-string v2, "" // string@0000

## orientation mentions in full dump: 0
```
