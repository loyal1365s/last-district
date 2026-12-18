# Forma 01 • fitting lab

Open Fitting.blend in Blender 4.3.2. Review the embedded preview.py and fit.py before running code. In Scripting → Text Editor select preview.py and Run Script once (Alt P). Return to Layout, press N if needed, open Forma. No global auto-run permission is required. Orbit with middle mouse, zoom with the wheel, use Material Preview or F12 for shader detail. Click a field to cycle values. Choose body, top and its size, bottom and its size, then Apply fitting. Adjust the six relative sliders to switch to a custom body. Reset restores the average shape. Reapply after each manual change. Reload the original file to reset.

در بلندر فایل Fitting.blend را باز کنید. در بخش Scripting متن preview.py را بررسی و با Alt P اجرا کنید. در Layout پنل Forma را باز کنید. زبان را به فارسی تغییر دهید. فرم بدن و لباس و سایز هر بخش را انتخاب کنید و اعمال تغییرات را بزنید. اعداد آزادی لباس بر حسب سانتی‌متر تقریبی هستند.

## Sizing assumptions

catalog.json rows contain slot, pattern, size M target circumferences in cm, stiffness coefficient and shell thickness in metres. S/M/L/XL use −5/0/+5/+10 cm, multiplied by 0.55 at the thigh. These are illustrative design targets independent of the actual simulated circumference. Ease = target minus estimated body tape. Regular means 3–10 cm except trouser/jean waist and thigh (1–6). Smaller is tight and larger is loose. Below −3 or above regular maximum +12 is unsupported. Results are regional. The preview still allows inspection of unsupported choices. Never use this demo as a sizing guarantee.

The shape transfer uses nearby skin displacement plus radial grading and short gravity, edge-length and rest-pose relaxation with contact projection. No calibrated bending or moving cloth. Collision counts in new checks.json runs are body and lower-layer polygon overlaps on evaluated viewport surfaces. FBX files are separate static M samples. Rebuild shaders and bind to the body before Unreal deployment. Profile values follow Forma's neutral tape vectors. The jacket includes an inner shirt.

## Rebuild and rights

From the offline source archive run python tools/wardrobe/reproduce.py with Blender 4.3.2 on PATH and Python 3.11+. Output goes under dist/phase-2a. Use python tools/wardrobe/test_fit.py with NumPy. For a Git-only rebuild follow ../avatar/ASSETS.md, copy the 1C master to inputs/Forma.blend and place its two pinned archives in inputs/mp.zip and inputs/art.zip. reproduce.py validates those hashes before preparing patterns. No Blender add-on installation required.

All four source sets come from the MakeHuman Community system pack identified in ../avatar/ASSETS.md, CC0 1.0. Credits include Data Collection AB, Joel Palmius and Jonas Hauquier. Paths under clothes/ are female_casualsuit01 (tee and jeans), male_casualsuit03 (shirt), male_elegantsuit01 (trousers) and male_casualsuit05 (jacket). Original UVs, diffuse and available normal maps retained. Changes include refitting to Forma, separating connected panels, adding thickness, procedural roughness and bump, size grading and collision corrections. No endorsement implied. The original logo is part of the source texture and needs brand review before commercial deployment.

## QuickFit launcher

Copy QuickFit.cmd, Start.py and START.txt beside the rebuilt Fitting.blend. For an existing 2A file, set FIT_OUT to a separate folder and run blender -b Fitting.blend -P tools/wardrobe/pack.py to refresh the embedded scripts and labels. Use the matching files together. Test with blender -b --factory-startup --disable-autoexec Fitting.blend --python-exit-code 1 -P Start.py -P tools/wardrobe/smoke.py. Use shell_check.py in a separate Blender run with FIT_OUT set for evaluated viewport shell intersections. QuickFit reports evaluated viewport counts after shell correction. Render subdivisions may differ.
