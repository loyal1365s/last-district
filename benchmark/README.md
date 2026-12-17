# Berth 07 · internal environment study

Tracks #12. In progress. The campaign entry point remains Night.tscn. No final art approval or public distribution.

## Reproduce

From the repository root with Godot 4.8 stable, import first and run the inspection scene.

```sh
godot --headless --editor --import
godot --headless --fixed-fps 60 -s tests/berth_route.gd
godot benchmark/Berth.tscn
```

Mouse turns the inspection camera. WASD moves and Shift runs. Walk forward along the road, turn right toward the yellow control on the warehouse wall and press F within reach. Enter through the raised shutter and follow the amber map dot. L switches Persian and English. R returns to the street without closing the gate. Escape releases the pointer, click captures it again and a second Escape quits.

## Windows evidence run

Install matching 4.8 stable export templates. From a Windows PowerShell console in the checkout, adjust the editor path and run

```powershell
.\benchmark\Compare.ps1 -Godot 'C:\Godot\Godot_v4.8-stable_win64.exe'
```

The temporary project exports only the inspection scene and its font. Keep the printed temporary directory, GPU driver version, OS build and commit ID together. Inspect both logs, four paired PNGs, raw JSON and comparison.csv. Check the same GPU and actual 1920 × 1080 frames. Each view discards 180 frames and samples 240 frame intervals. These are stationary throughput samples. Repeat three times and inspect shadows, rust aliasing, water stability, RTL shaping and doorway exposure while walking separately. Estimated video memory is engine telemetry and may be unsupported. Do not rank renderers from a failed run.

## Evidence and limits

Godot 4.8 stable Linux headless, code at 63eee61 and route test at 957d1d2. The automated route drove the physical capsule through the production movement function at 60 ticks per second. Remote switch use failed as expected, the closed shutter blocked passage at x 8.54 and after activation the capsule reached x 16.04 on the interior floor. Physical keyboard and mouse input remain unverified. Capture refused a headless run with exit 2. Isolated Windows release export produced PE32+ x86-64 and separate PCK. Linux Godot loaded the pack for 30 frames.

Windows execution, PowerShell automation, GPU shaders, screenshots, performance and visual quality remain unverified. This scene has no hero rig, crowd, drivable vehicle or combat HUD. Geometry and shader are authored here. The existing project font is reused. Review font notices before redistributing. Keep the milestone open.
