# Code-visible gates · v0.125 APK dex

Источник: независимый `dexdump -d` `classes.dex` из APK SHA-256 `3F38BCEAE324B3C6B8A84601366B3A6A78BF53345147BE52EEEE1E08D90F7898`.

Методы в dex:

- `refreshFarm`: есть
- `showFarmBoard`: есть
- `showCloudPanel`: есть
- `openBambuHandy`: есть
- `farmBucket`: есть
- `farmPrinterCard`: есть
- `farmState`: есть
- `openSkipObjects`: нет
- `showSkipPicker`: нет

## Вызовы и строки

```
## refreshFarm present=True invokes=7 strings=1
  STR 4d73b4: 1b04 7d22 0100                         |002e: const-string/jumbo v4, "Сначала дождитесь текущей проверки принтера" // string@0001227d
  INV 4d7380: 6e10 85f8 0300                         |0014: invoke-virtual {v3}, Lru/mobile/slicer/MainActivity;.renderPrintPreserveScroll:()V // method@f885
  INV 4d738e: 7020 f7ad 1000                         |001b: invoke-direct {v0, v1}, Ljava/util/ArrayList;.<init>:(Ljava/util/Collection;)V // method@adf7
  INV 4d739c: 7040 c1f4 3240                         |0022: invoke-direct {v2, v3, v0, v4}, Lru/mobile/slicer/MainActivity$$ExternalSyntheticLambda70;.<init>:(Lru/mobile/slicer/MainActivity;Ljava/util/ArrayList;Z)V // method@f4c1
  INV 4d73a2: 7020 85aa 2100                         |0025: invoke-direct {v1, v2}, Ljava/lang/Thread;.<init>:(Ljava/lang/Runnable;)V // method@aa85
  INV 4d73a8: 6e10 9baa 0100                         |0028: invoke-virtual {v1}, Ljava/lang/Thread;.start:()V // method@aa9b
  INV 4d73bc: 7130 66fa 4300                         |0032: invoke-static {v3, v4, v0}, Lru/mobile/slicer/UiLanguage;.toast:(Landroid/content/Context;Ljava/lang/CharSequence;I)Landroid/widget/Toast; // method@fa66
  INV 4d73c4: 6e10 e20c 0400                         |0036: invoke-virtual {v4}, Landroid/widget/Toast;.show:()V // method@0ce2

## showFarmBoard present=True invokes=42 strings=11
  STR 4da32e: 1b03 fe22 0100                         |000f: const-string/jumbo v3, "Ферма" // string@000122fe
  STR 4da368: 1b01 6c1f 0100                         |002c: const-string/jumbo v1, "Все принтеры и состояние. Печать отсюда не запускается." // string@00011f6c
  STR 4da378: 1b01 f620 0100                         |0034: const-string/jumbo v1, "Нет связи" // string@000120f6
  STR 4da37e: 1b02 bb1f 0100                         |0037: const-string/jumbo v2, "Другие марки" // string@00011fbb
  STR 4da384: 1b05 5e21 0100                         |003a: const-string/jumbo v5, "Печатают" // string@0001215e
  STR 4da38a: 1b07 4622 0100                         |003d: const-string/jumbo v7, "Свободны" // string@00012246
  STR 4da3ee: 1b01 a422 0100                         |006f: const-string/jumbo v1, "Список принтеров пуст. Добавьте принтер." // string@000122a4
  STR 4da40c: 1b03 b61f 0100                         |007e: const-string/jumbo v3, "Добавить принтер" // string@00011fb6
  STR 4da420: 1b01 0622 0100                         |0088: const-string/jumbo v1, "Проверяем ферму…" // string@00012206
  STR 4da428: 1b01 0f21 0100                         |008c: const-string/jumbo v1, "Обновить ферму" // string@0001210f
  STR 4da47a: 1a09 ed03                              |00b5: const-string v9, " · " // string@03ed
  INV 4da314: 6e20 1ef6 0e00                         |0002: invoke-virtual {v14, v0}, Lru/mobile/slicer/MainActivity;.amsCard:(Landroid/widget/LinearLayout;)Landroid/widget/LinearLayout; // method@f61e
  INV 4da31c: 6e10 8ff8 0e00                         |0006: invoke-virtual {v14}, Lru/mobile/slicer/MainActivity;.row:()Landroid/widget/LinearLayout; // method@f88f
  INV 4da328: 6e20 3e0c 2100                         |000c: invoke-virtual {v1, v2}, Landroid/widget/LinearLayout;.setGravity:(I)V // method@0c3e
  INV 4da338: 6e40 93f6 3e42                         |0014: invoke-virtual {v14, v3, v2, v4}, Lru/mobile/slicer/MainActivity;.label:(Ljava/lang/String;II)Landroid/widget/TextView; // method@f693
  INV 4da344: 6e30 df0c 3204                         |001a: invoke-virtual {v2, v3, v4}, Landroid/widget/TextView;.setTypeface:(Landroid/graphics/Typeface;I)V // method@0cdf
  INV 4da356: 7040 2b0c 6587                         |0023: invoke-direct {v5, v6, v7, v8}, Landroid/widget/LinearLayout$LayoutParams;.<init>:(IIF)V // method@0c2b
  INV 4da35c: 6e30 310c 2105                         |0026: invoke-virtual {v1, v2, v5}, Landroid/widget/LinearLayout;.addView:(Landroid/view/View;Landroid/view/ViewGroup$LayoutParams;)V // method@0c31
  INV 4da362: 6e20 2e0c 1000                         |0029: invoke-virtual {v0, v1}, Landroid/widget/LinearLayout;.addView:(Landroid/view/View;)V // method@0c2e
  INV 4da372: 6e40 a1f8 0e21                         |0031: invoke-virtual {v14, v0, v1, v2}, Lru/mobile/slicer/MainActivity;.sectionNote:(Landroid/widget/LinearLayout;Ljava/lang/String;I)V // method@f8a1
  INV 4da39c: 7010 f5ad 0200                         |0046: invoke-direct {v2}, Ljava/util/ArrayList;.<init>:()V // method@adf5
  INV 4da3a6: 7010 f5ad 0500                         |004b: invoke-direct {v5}, Ljava/util/ArrayList;.<init>:()V // method@adf5
  INV 4da3b0: 7010 f5ad 0700                         |0050: invoke-direct {v7}, Ljava/util/ArrayList;.<init>:()V // method@adf5
  INV 4da3ba: 7010 f5ad 0900                         |0055: invoke-direct {v9}, Ljava/util/ArrayList;.<init>:()V // method@adf5
  INV 4da3cc: 6e10 01ae 0500                         |005e: invoke-virtual {v5}, Ljava/util/ArrayList;.iterator:()Ljava/util/Iterator; // method@ae01
  INV 4da3d4: 7210 27af 0500                         |0062: invoke-interface {v5}, Ljava/util/Iterator;.hasNext:()Z // method@af27
  INV 4da3f8: 6e40 a1f8 0e21                         |0074: invoke-virtual {v14, v0, v1, v2}, Lru/mobile/slicer/MainActivity;.sectionNote:(Landroid/widget/LinearLayout;Ljava/lang/String;I)V // method@f8a1
  INV 4da406: 7020 23f4 e200                         |007b: invoke-direct {v2, v14}, Lru/mobile/slicer/MainActivity$$ExternalSyntheticLambda379;.<init>:(Lru/mobile/slicer/MainActivity;)V // method@f423
  INV 4da412: 6e52 17f6 0e13                         |0081: invoke-virtual {v14, v0, v3, v1, v2}, Lru/mobile/slicer/MainActivity;.action:(Landroid/widget/LinearLayout;Ljava/lang/String;ILjava/lang/Runnable;)V // method@f617
  INV 4da444: 7020 27f4 e300                         |009a: invoke-direct {v3, v14}, Lru/mobile/slicer/MainActivity$$ExternalSyntheticLambda380;.<init>:(Lru/mobile/slicer/MainActivity;)V // method@f427
  INV 4da44a: 6e53 17f6 0e21                         |009d: invoke-virtual {v14, v0, v1, v2, v3}, Lru/mobile/slicer/MainActivity;.action:(Landroid/widget/LinearLayout;Ljava/lang/String;ILjava/lang/Runnable;)V // method@f617
  INV 4da456: 6e10 00ae 0900                         |00a3: invoke-virtual {v9}, Ljava/util/ArrayList;.isEmpty:()Z // method@ae00
  INV 4da46c: 7110 4caa 0900                         |00ae: invoke-static {v9}, Ljava/lang/String;.valueOf:(Ljava/lang/Object;)Ljava/lang/String; // method@aa4c
  INV 4da474: 7020 5caa 9500                         |00b2: invoke-direct {v5, v9}, Ljava/lang/StringBuilder;.<init>:(Ljava/lang/String;)V // method@aa5c
  INV 4da47e: 6e20 65aa 9500                         |00b7: invoke-virtual {v5, v9}, Ljava/lang/StringBuilder;.append:(Ljava/lang/String;)Ljava/lang/StringBuilder; // method@aa65
  INV 4da48a: 6e10 06ae 0900                         |00bd: invoke-virtual {v9}, Ljava/util/ArrayList;.size:()I // method@ae06
  INV 4da492: 6e20 60aa 9500                         |00c1: invoke-virtual {v5, v9}, Ljava/lang/StringBuilder;.append:(I)Ljava/lang/StringBuilder; // method@aa60
  INV 4da49a: 6e10 77aa 0500                         |00c5: invoke-virtual {v5}, Ljava/lang/StringBuilder;.toString:()Ljava/lang/String; // method@aa77
  INV 4da4bc: 6e40 a1f8 0e95                         |00d6: invoke-virtual {v14, v0, v5, v9}, Lru/mobile/slicer/MainActivity;.sectionNote:(Landroid/widget/LinearLayout;Ljava/lang/String;I)V // method@f8a1
  INV 4da4c2: 6e10 7bf6 0e00                         |00d9: invoke-virtual {v14}, Lru/mobile/slicer/MainActivity;.getResources:()Landroid/content/res/Resources; // method@f67b
  INV 4da4ca: 6e10 a402 0500                         |00dd: invoke-virtual {v5}, Landroid/content/res/Resources;.getConfiguration:()Landroid/content/res/Configuration; // method@02a4
  INV 4da4e8: 6e10 01ae 0500                         |00ec: invoke-virtual {v5}, Ljava/util/ArrayList;.iterator:()Ljava/util/Iterator; // method@ae01
  INV 4da4f4: 7210 27af 0a00                         |00f2: invoke-interface {v10}, Ljava/util/Iterator;.hasNext:()Z // method@af27
  INV 4da514: 7020 1209 e500                         |0102: invoke-direct {v5, v14}, Landroid/view/View;.<init>:(Landroid/content/Context;)V // method@0912
  INV 4da51e: 7040 2b0c 6984                         |0107: invoke-direct {v9, v6, v4, v8}, Landroid/widget/LinearLayout$LayoutParams;.<init>:(IIF)V // method@0c2b
  INV 4da524: 6e30 310c 5b09                         |010a: invoke-virtual {v11, v5, v9}, Landroid/widget/LinearLayout;.addView:(Landroid/view/View;Landroid/view/ViewGroup$LayoutParams;)V // method@0c31
  INV 4da534: 7210 28af 0a00                         |0112: invoke-interface {v10}, Ljava/util/Iterator;.next:()Ljava/lang/Object; // method@af28
  INV 4da54c: 6e10 8ff8 0e00                         |011e: invoke-virtual {v14}, Lru/mobile/slicer/MainActivity;.row:()Landroid/widget/LinearLayout; // method@f88f
  INV 4da554: 6e20 2e0c b000                         |0122: invoke-virtual {v0, v11}, Landroid/widget/LinearLayout;.addView:(Landroid/view/View;)V // method@0c2e
  INV 4da55a: 6e40 6bf6 be9c                         |0125: invoke-virtual {v14, v11, v12, v9}, Lru/mobile/slicer/MainActivity;.farmPrinterCard:(Landroid/widget/LinearLayout;Ljava/lang/String;Z)V // method@f66b
  INV 4da566: 7210 28af 0500                         |012b: invoke-interface {v5}, Ljava/util/Iterator;.next:()Ljava/lang/Object; // method@af28
  INV 4da572: 6e20 6af6 7e00                         |0131: invoke-virtual {v14, v7}, Lru/mobile/slicer/MainActivity;.farmBucket:(Ljava/lang/String;)I // method@f66a
  INV 4da57e: 6e20 f9ad 7900                         |0137: invoke-virtual {v9, v7}, Ljava/util/ArrayList;.add:(Ljava/lang/Object;)Z // method@adf9

## showCloudPanel present=True invokes=12 strings=7
  STR 4da0b6: 1b01 f71f 0100                         |0005: const-string/jumbo v1, "Интернет и облако" // string@00011ff7
  STR 4da0c4: 1b02 4d22 0100                         |000c: const-string/jumbo v2, "Сейчас слайсер работает с принтером по домашней Wi‑Fi." // string@0001224d
  STR 4da0d4: 1b02 4421 0100                         |0014: const-string/jumbo v2, "Официального облачного входа для стороннего приложения на телефоне Bambu Lab не даёт. Bambu Connect есть только на компьютере. Режим разработчика работает только в домашней сети и отключает облако." // string@00012144
  STR 4da0e4: 1b02 1b23 0100                         |001c: const-string/jumbo v2, "Через интернет принтеры можно смотреть и вести в официальном Bambu Handy. Локальная Wi‑Fi в этом слайсере остаётся." // string@0001231b
  STR 4da102: 1b04 3321 0100                         |002b: const-string/jumbo v4, "Открыть Bambu Handy" // string@00012133
  STR 4da11c: 1b04 8a21 0100                         |0038: const-string/jumbo v4, "Подключить по Wi‑Fi" // string@0001218a
  STR 4da136: 1b04 d51f 0100                         |0045: const-string/jumbo v4, "Закрыть" // string@00011fd5
  INV 4da0b0: 7020 6f00 5000                         |0002: invoke-direct {v0, v5}, Landroid/app/Dialog;.<init>:(Landroid/content/Context;)V // method@006f
  INV 4da0bc: 6e30 55f6 0501                         |0008: invoke-virtual {v5, v0, v1}, Lru/mobile/slicer/MainActivity;.dialogPanel:(Landroid/app/Dialog;Ljava/lang/String;)Landroid/widget/LinearLayout; // method@f655
  INV 4da0ce: 6e40 a1f8 1532                         |0011: invoke-virtual {v5, v1, v2, v3}, Lru/mobile/slicer/MainActivity;.sectionNote:(Landroid/widget/LinearLayout;Ljava/lang/String;I)V // method@f8a1
  INV 4da0de: 6e40 a1f8 1532                         |0019: invoke-virtual {v5, v1, v2, v3}, Lru/mobile/slicer/MainActivity;.sectionNote:(Landroid/widget/LinearLayout;Ljava/lang/String;I)V // method@f8a1
  INV 4da0ee: 6e40 a1f8 1532                         |0021: invoke-virtual {v5, v1, v2, v3}, Lru/mobile/slicer/MainActivity;.sectionNote:(Landroid/widget/LinearLayout;Ljava/lang/String;I)V // method@f8a1
  INV 4da0fc: 7020 eff3 5300                         |0028: invoke-direct {v3, v5}, Lru/mobile/slicer/MainActivity$$ExternalSyntheticLambda355;.<init>:(Lru/mobile/slicer/MainActivity;)V // method@f3ef
  INV 4da108: 6e53 17f6 1524                         |002e: invoke-virtual {v5, v1, v4, v2, v3}, Lru/mobile/slicer/MainActivity;.action:(Landroid/widget/LinearLayout;Ljava/lang/String;ILjava/lang/Runnable;)V // method@f617
  INV 4da116: 7030 f1f3 5300                         |0035: invoke-direct {v3, v5, v0}, Lru/mobile/slicer/MainActivity$$ExternalSyntheticLambda356;.<init>:(Lru/mobile/slicer/MainActivity;Landroid/app/Dialog;)V // method@f3f1
  INV 4da122: 6e53 17f6 1524                         |003b: invoke-virtual {v5, v1, v4, v2, v3}, Lru/mobile/slicer/MainActivity;.action:(Landroid/widget/LinearLayout;Ljava/lang/String;ILjava/lang/Runnable;)V // method@f617
  INV 4da130: 7020 f3f3 0300                         |0042: invoke-direct {v3, v0}, Lru/mobile/slicer/MainActivity$$ExternalSyntheticLambda357;.<init>:(Landroid/app/Dialog;)V // method@f3f3
  INV 4da13c: 6e53 17f6 1524                         |0048: invoke-virtual {v5, v1, v4, v2, v3}, Lru/mobile/slicer/MainActivity;.action:(Landroid/widget/LinearLayout;Ljava/lang/String;ILjava/lang/Runnable;)V // method@f617
  INV 4da142: 6e20 b5f8 0500                         |004b: invoke-virtual {v5, v0}, Lru/mobile/slicer/MainActivity;.showCameraPanel:(Landroid/app/Dialog;)V // method@f8b5

## openBambuHandy present=True invokes=16 strings=7
  STR 4d4ebc: 1a00 409a                              |0000: const-string v0, "android.intent.action.VIEW" // string@9a40
  STR 4d4ec8: 1a02 d09e                              |0006: const-string v2, "bbl.intl.bambulab.com" // string@9ed0
  STR 4d4ee6: 1a02 d7e0                              |0015: const-string v2, "market://details?id=bbl.intl.bambulab.com" // string@e0d7
  STR 4d4f06: 1a02 d3cb                              |0025: const-string v2, "https://play.google.com/store/apps/details?id=bbl.intl.bambulab.com" // string@cbd3
  STR 4d4f2c: 1a01 7723                              |0038: const-string v1, "Bambu Handy не открылся" // string@2377
  STR 4d4f40: 1b01 e622 0100                         |0042: const-string/jumbo v1, "Установите официальное приложение Bambu Handy из магазина. Затем войдите в свой аккаунт Bambu сами. Пароль в этот слайсер вводить не нужно." // string@000122e6
  STR 4d4f56: 1b01 a521 0100                         |004d: const-string/jumbo v1, "Понятно" // string@000121a5
  INV 4d4ec0: 6e10 78f6 0300                         |0002: invoke-virtual {v3}, Lru/mobile/slicer/MainActivity;.getPackageManager:()Landroid/content/pm/PackageManager; // method@f678
  INV 4d4ecc: 6e20 4002 2100                         |0008: invoke-virtual {v1, v2}, Landroid/content/pm/PackageManager;.getLaunchIntentForPackage:(Ljava/lang/String;)Landroid/content/Intent; // method@0240
  INV 4d4ed8: 6e20 caf8 1300                         |000e: invoke-virtual {v3, v1}, Lru/mobile/slicer/MainActivity;.startActivity:(Landroid/content/Intent;)V // method@f8ca
  INV 4d4eea: 7110 ce05 0200                         |0017: invoke-static {v2}, Landroid/net/Uri;.parse:(Ljava/lang/String;)Landroid/net/Uri; // method@05ce
  INV 4d4ef2: 7030 f901 0102                         |001b: invoke-direct {v1, v0, v2}, Landroid/content/Intent;.<init>:(Ljava/lang/String;Landroid/net/Uri;)V // method@01f9
  INV 4d4ef8: 6e20 caf8 1300                         |001e: invoke-virtual {v3, v1}, Lru/mobile/slicer/MainActivity;.startActivity:(Landroid/content/Intent;)V // method@f8ca
  INV 4d4f0a: 7110 ce05 0200                         |0027: invoke-static {v2}, Landroid/net/Uri;.parse:(Ljava/lang/String;)Landroid/net/Uri; // method@05ce
  INV 4d4f12: 7030 f901 0102                         |002b: invoke-direct {v1, v0, v2}, Landroid/content/Intent;.<init>:(Ljava/lang/String;Landroid/net/Uri;)V // method@01f9
  INV 4d4f18: 6e20 caf8 1300                         |002e: invoke-virtual {v3, v1}, Lru/mobile/slicer/MainActivity;.startActivity:(Landroid/content/Intent;)V // method@f8ca
  INV 4d4f26: 7020 54fa 3000                         |0035: invoke-direct {v0, v3}, Lru/mobile/slicer/UiLanguage$Builder;.<init>:(Landroid/content/Context;)V // method@fa54
  INV 4d4f30: 7110 68fa 0100                         |003a: invoke-static {v1}, Lru/mobile/slicer/UiLanguage;.tr:(Ljava/lang/String;)Ljava/lang/String; // method@fa68
  INV 4d4f38: 6e20 5cfa 1000                         |003e: invoke-virtual {v0, v1}, Lru/mobile/slicer/UiLanguage$Builder;.setTitle:(Ljava/lang/CharSequence;)Landroid/app/AlertDialog$Builder; // method@fa5c
  INV 4d4f46: 7110 68fa 0100                         |0045: invoke-static {v1}, Lru/mobile/slicer/UiLanguage;.tr:(Ljava/lang/String;)Ljava/lang/String; // method@fa68
  INV 4d4f4e: 6e20 5300 1000                         |0049: invoke-virtual {v0, v1}, Landroid/app/AlertDialog$Builder;.setMessage:(Ljava/lang/CharSequence;)Landroid/app/AlertDialog$Builder; // method@0053
  INV 4d4f5e: 6e30 5800 1002                         |0051: invoke-virtual {v0, v1, v2}, Landroid/app/AlertDialog$Builder;.setPositiveButton:(Ljava/lang/CharSequence;Landroid/content/DialogInterface$OnClickListener;)Landroid/app/AlertDialog$Builder; // method@0058
  INV 4d4f66: 6e10 5c00 0000                         |0055: invoke-virtual {v0}, Landroid/app/AlertDialog$Builder;.show:()Landroid/app/AlertDialog; // method@005c

## farmBucket present=True invokes=15 strings=6
  STR 4bfb2c: 1a02 5ecf                              |000c: const-string v2, "ip:" // string@cf5e
  STR 4bfb46: 1a02 0000                              |0019: const-string v2, "" // string@0000
  STR 4bfbb2: 1a00 9bbb                              |004f: const-string v0, "gcode_state" // string@bb9b
  STR 4bfbbe: 1a00 ab7b                              |0055: const-string v0, "RUNNING" // string@7bab
  STR 4bfbce: 1a00 6b77                              |005d: const-string v0, "PAUSE" // string@776b
  STR 4bfbde: 1a00 3278                              |0065: const-string v0, "PREPARE" // string@7832
  INV 4bfb14: 6e20 33f6 4300                         |0000: invoke-virtual {v3, v4}, Lru/mobile/slicer/MainActivity;.canSlice:(Ljava/lang/String;)Z // method@f633
  INV 4bfb30: 7020 5caa 2100                         |000e: invoke-direct {v1, v2}, Ljava/lang/StringBuilder;.<init>:(Ljava/lang/String;)V // method@aa5c
  INV 4bfb36: 6e20 65aa 4100                         |0011: invoke-virtual {v1, v4}, Ljava/lang/StringBuilder;.append:(Ljava/lang/String;)Ljava/lang/StringBuilder; // method@aa65
  INV 4bfb3e: 6e10 77aa 0100                         |0015: invoke-virtual {v1}, Ljava/lang/StringBuilder;.toString:()Ljava/lang/String; // method@aa77
  INV 4bfb4a: 7230 3402 1002                         |001b: invoke-interface {v0, v1, v2}, Landroid/content/SharedPreferences;.getString:(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String; // method@0234
  INV 4bfb52: 6e10 2baa 0000                         |001f: invoke-virtual {v0}, Ljava/lang/String;.isEmpty:()Z // method@aa2b
  INV 4bfb60: 7120 0bfa 4300                         |0026: invoke-static {v3, v4}, Lru/mobile/slicer/SecretStore;.load:(Landroid/content/Context;Ljava/lang/String;)Ljava/lang/String; // method@fa0b
  INV 4bfb68: 6e10 2baa 0000                         |002a: invoke-virtual {v0}, Ljava/lang/String;.isEmpty:()Z // method@aa2b
  INV 4bfb7a: 7220 82af 4000                         |0033: invoke-interface {v0, v4}, Ljava/util/Map;.containsKey:(Ljava/lang/Object;)Z // method@af82
  INV 4bfb8a: 7220 86af 4000                         |003b: invoke-interface {v0, v4}, Ljava/util/Map;.get:(Ljava/lang/Object;)Ljava/lang/Object; // method@af86
  INV 4bfb9c: 7220 86af 4000                         |0044: invoke-interface {v0, v4}, Ljava/util/Map;.get:(Ljava/lang/Object;)Ljava/lang/Object; // method@af86
  INV 4bfbb6: 6e30 81f0 0402                         |0051: invoke-virtual {v4, v0, v2}, Lorg/json/JSONObject;.optString:(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String; // method@f081
  INV 4bfbc2: 6e20 1daa 4000                         |0057: invoke-virtual {v0, v4}, Ljava/lang/String;.equals:(Ljava/lang/Object;)Z // method@aa1d
  INV 4bfbd2: 6e20 1daa 4000                         |005f: invoke-virtual {v0, v4}, Ljava/lang/String;.equals:(Ljava/lang/Object;)Z // method@aa1d
  INV 4bfbe2: 6e20 1daa 4000                         |0067: invoke-virtual {v0, v4}, Ljava/lang/String;.equals:(Ljava/lang/Object;)Z // method@aa1d

## farmPrinterCard present=True invokes=33 strings=1
  STR 4c673a: 1a09 ed03                              |009b: const-string v9, " · " // string@03ed
  INV 4c6608: 6e20 1daa 0800                         |0002: invoke-virtual {v8, v0}, Ljava/lang/String;.equals:(Ljava/lang/Object;)Z // method@aa1d
  INV 4c6610: 6e10 44f6 0600                         |0006: invoke-virtual {v6}, Lru/mobile/slicer/MainActivity;.col:()Landroid/widget/LinearLayout; // method@f644
  INV 4c661c: 6e20 5bf6 2600                         |000c: invoke-virtual {v6, v2}, Lru/mobile/slicer/MainActivity;.dp:(F)I // method@f65b
  INV 4c6628: 6e20 5bf6 4600                         |0012: invoke-virtual {v6, v4}, Lru/mobile/slicer/MainActivity;.dp:(F)I // method@f65b
  INV 4c6630: 6e20 5bf6 2600                         |0016: invoke-virtual {v6, v2}, Lru/mobile/slicer/MainActivity;.dp:(F)I // method@f65b
  INV 4c6638: 6e20 5bf6 4600                         |001a: invoke-virtual {v6, v4}, Lru/mobile/slicer/MainActivity;.dp:(F)I // method@f65b
  INV 4c6640: 6e54 430c 3125                         |001e: invoke-virtual {v1, v3, v5, v2, v4}, Landroid/widget/LinearLayout;.setPadding:(IIII)V // method@0c43
  INV 4c666e: 6e40 61f8 2630                         |0035: invoke-virtual {v6, v2, v0, v3}, Lru/mobile/slicer/MainActivity;.outlined:(III)Landroid/graphics/drawable/GradientDrawable; // method@f861
  INV 4c6676: 6e20 3b0c 0100                         |0039: invoke-virtual {v1, v0}, Landroid/widget/LinearLayout;.setBackground:(Landroid/graphics/drawable/Drawable;)V // method@0c3b
  INV 4c668c: 7040 2b0c 2450                         |0044: invoke-direct {v4, v2, v0, v5}, Landroid/widget/LinearLayout$LayoutParams;.<init>:(IIF)V // method@0c2b
  INV 4c6696: 7030 2a0c 5400                         |0049: invoke-direct {v4, v5, v0}, Landroid/widget/LinearLayout$LayoutParams;.<init>:(II)V // method@0c2a
  INV 4c66a0: 6e20 5bf6 0600                         |004e: invoke-virtual {v6, v0}, Lru/mobile/slicer/MainActivity;.dp:(F)I // method@f65b
  INV 4c66b0: 6e20 5bf6 9600                         |0056: invoke-virtual {v6, v9}, Lru/mobile/slicer/MainActivity;.dp:(F)I // method@f65b
  INV 4c66bc: 6e20 5bf6 0600                         |005c: invoke-virtual {v6, v0}, Lru/mobile/slicer/MainActivity;.dp:(F)I // method@f65b
  INV 4c66c4: 6e50 2c0c 2495                         |0060: invoke-virtual {v4, v2, v5, v9, v0}, Landroid/widget/LinearLayout$LayoutParams;.setMargins:(IIII)V // method@0c2c
  INV 4c66ca: 6e30 310c 1704                         |0063: invoke-virtual {v7, v1, v4}, Landroid/widget/LinearLayout;.addView:(Landroid/view/View;Landroid/view/ViewGroup$LayoutParams;)V // method@0c31
  INV 4c66d8: 6e40 93f6 8697                         |006a: invoke-virtual {v6, v8, v7, v9}, Lru/mobile/slicer/MainActivity;.label:(Ljava/lang/String;II)Landroid/widget/TextView; // method@f693
  INV 4c66e4: 6e30 df0c 9700                         |0070: invoke-virtual {v7, v9, v0}, Landroid/widget/TextView;.setTypeface:(Landroid/graphics/Typeface;I)V // method@0cdf
  INV 4c66ea: 6e20 2e0c 7100                         |0073: invoke-virtual {v1, v7}, Landroid/widget/LinearLayout;.addView:(Landroid/view/View;)V // method@0c2e
  INV 4c66f0: 6e20 6af6 8600                         |0076: invoke-virtual {v6, v8}, Lru/mobile/slicer/MainActivity;.farmBucket:(Ljava/lang/String;)I // method@f66a
  INV 4c66f8: 6e20 6cf6 8600                         |007a: invoke-virtual {v6, v8}, Lru/mobile/slicer/MainActivity;.farmState:(Ljava/lang/String;)Ljava/lang/String; // method@f66c
  INV 4c671a: 6e40 93f6 9673                         |008b: invoke-virtual {v6, v9, v3, v7}, Lru/mobile/slicer/MainActivity;.label:(Ljava/lang/String;II)Landroid/widget/TextView; // method@f693
  INV 4c6722: 6e20 2e0c 7100                         |008f: invoke-virtual {v1, v7}, Landroid/widget/LinearLayout;.addView:(Landroid/view/View;)V // method@0c2e
  INV 4c672c: 7110 4caa 0800                         |0094: invoke-static {v8}, Ljava/lang/String;.valueOf:(Ljava/lang/Object;)Ljava/lang/String; // method@aa4c
  INV 4c6734: 7020 5caa 9700                         |0098: invoke-direct {v7, v9}, Ljava/lang/StringBuilder;.<init>:(Ljava/lang/String;)V // method@aa5c
  INV 4c673e: 6e20 65aa 9700                         |009d: invoke-virtual {v7, v9}, Ljava/lang/StringBuilder;.append:(Ljava/lang/String;)Ljava/lang/StringBuilder; // method@aa65
  INV 4c6746: 6e20 6cf6 8600                         |00a1: invoke-virtual {v6, v8}, Lru/mobile/slicer/MainActivity;.farmState:(Ljava/lang/String;)Ljava/lang/String; // method@f66c
  INV 4c674e: 6e20 65aa 9700                         |00a5: invoke-virtual {v7, v9}, Ljava/lang/StringBuilder;.append:(Ljava/lang/String;)Ljava/lang/StringBuilder; // method@aa65
  INV 4c6756: 6e10 77aa 0700                         |00a9: invoke-virtual {v7}, Ljava/lang/StringBuilder;.toString:()Ljava/lang/String; // method@aa77
  INV 4c675e: 7110 68fa 0700                         |00ad: invoke-static {v7}, Lru/mobile/slicer/UiLanguage;.tr:(Ljava/lang/String;)Ljava/lang/String; // method@fa68
  INV 4c6766: 6e20 3d0c 7100                         |00b1: invoke-virtual {v1, v7}, Landroid/widget/LinearLayout;.setContentDescription:(Ljava/lang/CharSequence;)V // method@0c3d
  INV 4c6770: 7030 b7f3 6708                         |00b6: invoke-direct {v7, v6, v8}, Lru/mobile/slicer/MainActivity$$ExternalSyntheticLambda32;.<init>:(Lru/mobile/slicer/MainActivity;Ljava/lang/String;)V // method@f3b7
  INV 4c6776: 6e20 410c 7100                         |00b9: invoke-virtual {v1, v7}, Landroid/widget/LinearLayout;.setOnClickListener:(Landroid/view/View$OnClickListener;)V // method@0c41

## farmState present=True invokes=32 strings=26
  STR 4c0064: 1b09 ca22 0100                         |000c: const-string/jumbo v9, "Только нарезка, отправка ещё не готова" // string@000122ca
  STR 4c006c: 1b09 1822 0100                         |0010: const-string/jumbo v9, "Профиль ещё в разработке" // string@00012218
  STR 4c007c: 1a02 5ecf                              |0018: const-string v2, "ip:" // string@cf5e
  STR 4c0096: 1a02 0000                              |0025: const-string v2, "" // string@0000
  STR 4c00ae: 1b09 7f20 0100                         |0031: const-string/jumbo v9, "Не подключён · нажмите, чтобы выбрать и подключить" // string@0001207f
  STR 4c00ca: 1b09 0221 0100                         |003f: const-string/jumbo v9, "Нужен код с экрана принтера" // string@00012102
  STR 4c00da: 1b09 0822 0100                         |0047: const-string/jumbo v9, "Проверяем…" // string@00012208
  STR 4c010c: 1b00 9222 0100                         |0060: const-string/jumbo v0, "Состояние ещё не получено · нажмите «Обновить ферму»" // string@00012292
  STR 4c0138: 1a03 9bbb                              |0076: const-string v3, "gcode_state" // string@bb9b
  STR 4c0144: 1a03 ba37                              |007c: const-string v3, "IDLE" // string@37ba
  STR 4c0150: 1a04 6b77                              |0082: const-string v4, "PAUSE" // string@776b
  STR 4c0154: 1a05 ab7b                              |0084: const-string v5, "RUNNING" // string@7bab
  STR 4c015c: 1b03 8d1f 0100                         |0088: const-string/jumbo v3, "Готов" // string@00011f8d
  STR 4c0170: 1b03 5f21 0100                         |0092: const-string/jumbo v3, "Печать" // string@0001215f
  STR 4c0184: 1b03 5321 0100                         |009c: const-string/jumbo v3, "Пауза" // string@00012153
  STR 4c018c: 1a03 b032                              |00a0: const-string v3, "FINISH" // string@32b0
  STR 4c019c: 1b03 c41f 0100                         |00a8: const-string/jumbo v3, "Завершено" // string@00011fc4
  STR 4c01a4: 1a03 3278                              |00ac: const-string v3, "PREPARE" // string@7832
  STR 4c01b4: 1b03 7d21 0100                         |00b4: const-string/jumbo v3, "Подготовка" // string@0001217d
  STR 4c01bc: 1a03 4931                              |00b8: const-string v3, "FAILED" // string@3149
  STR 4c01cc: 1b03 c91f 0100                         |00c0: const-string/jumbo v3, "Задание прервано" // string@00011fc9
  STR 4c01e2: 1b03 4e23 0100                         |00cb: const-string/jumbo v3, "не получен" // string@0001234e
  STR 4c01ec: 1a06 b1e2                              |00d0: const-string v6, "mc_percent" // string@e2b1
  STR 4c0226: 1a04 ed03                              |00ed: const-string v4, " · " // string@03ed
  STR 4c0238: 1a01 fd0e                              |00f6: const-string v1, "%" // string@0efd
  STR 4c0258: 1b02 a921 0100                         |0106: const-string/jumbo v2, "Последнее: " // string@000121a9
  INV 4c004c: 6e20 33f6 9800                         |0000: invoke-virtual {v8, v9}, Lru/mobile/slicer/MainActivity;.canSlice:(Ljava/lang/String;)Z // method@f633
  INV 4c0058: 6e20 32f6 9800                         |0006: invoke-virtual {v8, v9}, Lru/mobile/slicer/MainActivity;.canLocalSlice:(Ljava/lang/String;)Z // method@f632
  INV 4c0080: 7020 5caa 2100                         |001a: invoke-direct {v1, v2}, Ljava/lang/StringBuilder;.<init>:(Ljava/lang/String;)V // method@aa5c
  INV 4c0086: 6e20 65aa 9100                         |001d: invoke-virtual {v1, v9}, Ljava/lang/StringBuilder;.append:(Ljava/lang/String;)Ljava/lang/StringBuilder; // method@aa65
  INV 4c008e: 6e10 77aa 0100                         |0021: invoke-virtual {v1}, Ljava/lang/StringBuilder;.toString:()Ljava/lang/String; // method@aa77
  INV 4c009a: 7230 3402 1002                         |0027: invoke-interface {v0, v1, v2}, Landroid/content/SharedPreferences;.getString:(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String; // method@0234
  INV 4c00a2: 6e10 2baa 0000                         |002b: invoke-virtual {v0}, Ljava/lang/String;.isEmpty:()Z // method@aa2b
  INV 4c00b6: 7120 0bfa 9800                         |0035: invoke-static {v8, v9}, Lru/mobile/slicer/SecretStore;.load:(Landroid/content/Context;Ljava/lang/String;)Ljava/lang/String; // method@fa0b
  INV 4c00be: 6e10 2baa 0000                         |0039: invoke-virtual {v0}, Ljava/lang/String;.isEmpty:()Z // method@aa2b
  INV 4c00e6: 7220 86af 9000                         |004d: invoke-interface {v0, v9}, Ljava/util/Map;.get:(Ljava/lang/Object;)Ljava/lang/Object; // method@af86
  INV 4c00f6: 7220 86af 9100                         |0055: invoke-interface {v1, v9}, Ljava/util/Map;.get:(Ljava/lang/Object;)Ljava/lang/Object; // method@af86
  INV 4c0114: 7100 7aaa 0000                         |0064: invoke-static {}, Ljava/lang/System;.currentTimeMillis:()J // method@aa7a
  INV 4c013c: 6e30 81f0 3102                         |0078: invoke-virtual {v1, v3, v2}, Lorg/json/JSONObject;.optString:(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String; // method@f081
  INV 4c0148: 6e20 1daa 3100                         |007e: invoke-virtual {v1, v3}, Ljava/lang/String;.equals:(Ljava/lang/Object;)Z // method@aa1d
  INV 4c0164: 6e20 1daa 5100                         |008c: invoke-virtual {v1, v5}, Ljava/lang/String;.equals:(Ljava/lang/Object;)Z // method@aa1d
  INV 4c0178: 6e20 1daa 4100                         |0096: invoke-virtual {v1, v4}, Ljava/lang/String;.equals:(Ljava/lang/Object;)Z // method@aa1d
  INV 4c0190: 6e20 1daa 3100                         |00a2: invoke-virtual {v1, v3}, Ljava/lang/String;.equals:(Ljava/lang/Object;)Z // method@aa1d
  INV 4c01a8: 6e20 1daa 3100                         |00ae: invoke-virtual {v1, v3}, Ljava/lang/String;.equals:(Ljava/lang/Object;)Z // method@aa1d
  INV 4c01c0: 6e20 1daa 3100                         |00ba: invoke-virtual {v1, v3}, Ljava/lang/String;.equals:(Ljava/lang/Object;)Z // method@aa1d
  INV 4c01d6: 6e10 2baa 0300                         |00c5: invoke-virtual {v3}, Ljava/lang/String;.isEmpty:()Z // method@aa2b
  INV 4c01f2: 6e30 7cf0 6907                         |00d3: invoke-virtual {v9, v6, v7}, Lorg/json/JSONObject;.optInt:(Ljava/lang/String;I)I // method@f07c
  INV 4c020a: 6e20 1daa 1500                         |00df: invoke-virtual {v5, v1}, Ljava/lang/String;.equals:(Ljava/lang/Object;)Z // method@aa1d
  INV 4c0216: 6e20 1daa 1400                         |00e5: invoke-virtual {v4, v1}, Ljava/lang/String;.equals:(Ljava/lang/Object;)Z // method@aa1d
  INV 4c022a: 7020 5caa 4100                         |00ef: invoke-direct {v1, v4}, Ljava/lang/StringBuilder;.<init>:(Ljava/lang/String;)V // method@aa5c
  INV 4c0230: 6e20 60aa 9100                         |00f2: invoke-virtual {v1, v9}, Ljava/lang/StringBuilder;.append:(I)Ljava/lang/StringBuilder; // method@aa60
  INV 4c023c: 6e20 65aa 1900                         |00f8: invoke-virtual {v9, v1}, Ljava/lang/StringBuilder;.append:(Ljava/lang/String;)Ljava/lang/StringBuilder; // method@aa65
  INV 4c0244: 6e10 77aa 0900                         |00fc: invoke-virtual {v9}, Ljava/lang/StringBuilder;.toString:()Ljava/lang/String; // method@aa77
  INV 4c025e: 7110 4caa 0200                         |0109: invoke-static {v2}, Ljava/lang/String;.valueOf:(Ljava/lang/Object;)Ljava/lang/String; // method@aa4c
  INV 4c0266: 7020 5caa 0100                         |010d: invoke-direct {v1, v0}, Ljava/lang/StringBuilder;.<init>:(Ljava/lang/String;)V // method@aa5c
  INV 4c026c: 6e20 65aa 3100                         |0110: invoke-virtual {v1, v3}, Ljava/lang/StringBuilder;.append:(Ljava/lang/String;)Ljava/lang/StringBuilder; // method@aa65
  INV 4c0274: 6e20 65aa 9000                         |0114: invoke-virtual {v0, v9}, Ljava/lang/StringBuilder;.append:(Ljava/lang/String;)Ljava/lang/StringBuilder; // method@aa65
  INV 4c027c: 6e10 77aa 0900                         |0118: invoke-virtual {v9}, Ljava/lang/StringBuilder;.toString:()Ljava/lang/String; // method@aa77

## openSkipObjects present=False invokes=0 strings=0

## showSkipPicker present=False invokes=0 strings=0

```

## refreshFarm: только статус

`refreshFarm` стартует поток `MainActivity$$ExternalSyntheticLambda70`, который вызывает `lambda$321$ru-mobile-slicer-MainActivity`. В этом лямбда-методе:

- читаются `ip:`, `serial:`, `SecretStore`, `mqttPin:`
- при пустых полях цикл `continue`
- иначе `PrinterStatus.read(ip, serial, secret, pin)`
- вызовов `PrintControl`, start/pause/stop/heat **нет**

`openSkipObjects` / `showSkipPicker` в этом APK **нет**. Текущие исходники после сборки содержат черновик пропуска — для этого QA они не судьи.

`openBambuHandy`: пакет `bbl.intl.bambulab.com`, иначе `market://details?id=bbl.intl.bambulab.com`, иначе HTTPS Play, иначе диалог «Bambu Handy не открылся».

`showCloudPanel` строки: «Интернет и облако», честный текст про отсутствие официального облачного входа, «Открыть Bambu Handy», «Подключить по Wi‑Fi», «Закрыть».

`showFarmBoard` строки: «Ферма», «Все принтеры и состояние. Печать отсюда не запускается.», группы «Печатают / Свободны / Нет связи / Другие марки», «Обновить ферму».