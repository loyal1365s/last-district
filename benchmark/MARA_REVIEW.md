# Mara 01 · internal Windows x64 inspection

Extract the entire folder. Run Mara.cmd for Compatibility or Mara-Forward.cmd for Forward+ at a requested 1920×1080. Keep the EXE and PCK together. The standalone EXE opens the unchanged Night Tide campaign. Berth.cmd opens playable Berth 07 with Mara. Godot and Blender are not needed to play. Keep the log beside the launcher for renderer checks.

V cycles front, profile, rear, face, hair, jacket and footwear. Hold A or D to orbit. L switches harbor light and daylight. Space freezes motion. H hides the caption. Keys 1–8 select idle, walk, jog, sprint, ready, aim, driving and interaction. These are raw clips in place. Driving and interaction have no seat or prop in this view.

Tab enters playable Berth. F8 returns to inspection. Use WASD, Ctrl to walk, Shift to sprint, right mouse to aim, G to ready, Q for shoulder and F at the customs panel. Check acceleration and stopping from the side. Watch for sliding boots, bent wrists, hair gaps, cloth penetrating skin, eye highlights and clipped shadows. Record view, clip, renderer and lighting with each issue. No gun is mounted. No visual score has been awarded.

## راهنمای فارسی

پوشه را کامل استخراج کنید. فایل‌های EXE و PCK باید کنار هم بمانند. برای بررسی شخصیت با رندرر Compatibility فایل Mara.cmd و برای Forward+ فایل Mara-Forward.cmd را اجرا کنید. برای ورود مستقیم به اسکله با مارا از Berth.cmd استفاده کنید. اجرای مستقیم فایل EXE بازی قبلی را باز می‌کند. نصب گودوت و بلندر لازم نیست.

با V نمای روبه‌رو، نیم‌رخ، پشت، صورت، مو، کت و کفش را عوض کنید. با A و D دور شخصیت بچرخید. با L نور روز و بندر را مقایسه کنید. فاصله حرکت را متوقف می‌کند و H نوشته را پنهان می‌کند. کلیدهای ۱ تا ۸ به‌ترتیب ایستادن، راه رفتن، دویدن آرام، دویدن سریع، آماده‌باش، نشانه‌گیری، رانندگی و تعامل را نشان می‌دهند. رانندگی و تعامل در این نما فقط نمایش حرکت بدن هستند.

با Tab وارد اسکله و با F8 به بررسی شخصیت برگردید. حرکت با WASD، راه رفتن با Ctrl، دویدن سریع با Shift، نشانه‌گیری با کلیک راست، آماده‌باش با G، تغییر شانه با Q و پنل انبار با F است. لغزش پا، زاویه مچ، مو، نفوذ لباس در بدن و سایه‌ها را بررسی کنید. همراه هر ایراد، نما، حرکت، نور و رندرر را ثبت کنید. سلاح هنوز به دست وصل نشده است.

## Source reproduction

Use a fresh development checkout, Blender 4.3.2 Linux, Python 3 and Godot 4.8. Unset MARA_CACHE. Run from the repository root.

```sh
python art/mara/build.py
godot --headless --editor --import
godot --headless --fixed-fps 60 -s tests/mara.gd
```

The generated benchmark/cast/MaraBody.glb must match 3d8de65c8215202ee637d00acf7742e52ed488b368a4aa789dc49affd67968bf. Source hashes are in build.py. The optional cache is unnecessary. Other Blender builds can produce different bytes and will fail closed. The MPFB archive, CC0 MakeHuman pack and two Quaternius files are downloaded over HTTPS. See benchmark/README.md for rights and author details.

For an evaluation export only, copy the imported project to staging, change run/main_scene in the staged project.godot to res://benchmark/Evaluation.tscn and use godot --headless --editor --export-release Windows ../LastDistrict.exe with matching templates. Pass -- mara or -- berth after engine options. Preserve the project and runtime notices.
