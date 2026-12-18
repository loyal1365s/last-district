# Berth 07 · internal development only

[Issue 12](https://github.com/loyal1365s/last-district/issues/12) remains open. Night.tscn is still the campaign entry. This study has no approved humans. It must not be sent as a candidate.

## Local reproduction

From an imported Godot 4.8 stable checkout run

```sh
godot --headless --editor --import
godot --headless --fixed-fps 60 -s tests/berth_route.gd
godot --headless --fixed-fps 60 -s tests/berth_motion.gd
godot --headless --fixed-fps 60 -s tests/berth_drive.gd
godot benchmark/Berth.tscn
```

WASD jogs, Ctrl walks and Shift sprints. Aiming limits movement to walking speed. Use F at the yellow customs control. Enter through the raised shutter and follow the amber dot. L changes language. R returns to the street on foot. Escape releases the mouse, click recaptures it, second Escape quits. Approach the estate at (2, 0, 17) from the side. E enters or exits when stopped, W/S accelerate or reverse, A/D steer and Space brakes. The cyan dot marks the vehicle.

The unpopulated scene defaults to inspection view. Four self-contained UAL-compatible scenes under benchmark/cast named mara, foreman, courier and watch (.tscn) enable the shoulder camera. RMB aims, G toggles weapon stance and Q changes shoulder. Delivery still requires hero assets, distinct crew, correct skin weights and rest poses, weapon sockets, driver and entry animations, close camera and occlusion review, grounded turns, health and ammunition integration. No scores are assigned.

## Test-only skeletal fixture

Use an isolated copy of the project outside version control. Copy the two glTF files from [the Quaternius Standard mirror](https://github.com/J-Ponzo/gltf-universal-animation-library/tree/HEAD/glTF) under fixtures/ at that copy's root. Verify SHA-256 before importing. Keep this directory out of all game exports.

| File | SHA-256 |
| --- | --- |
| AnimationLibrary_Godot_Standard.gltf | 0ff075c7ad6855c5c2c37a171592ee8f0d6ab2f58259e2be77a9b63dd8027765 |
| AnimationLibrary_Godot_Standard.bin | 6e65377d81558333c4093dbb144a48fd19019343d82b1a3a7992a98ec0e0543c |

Run the import command above and repeat the test command with tests/berth_rig.gd and tests/berth_cast.gd. Missing fixtures exit with code 2. These checks cover animation tracks, upper-body masking parameters, camera transition, crew proximity response and a full scripted route. The mannequin never becomes production art.

## Windows evidence protocol

Requires an interactive Windows session, Godot 4.8 editor and matching Windows export templates. Stage on a connected workstation. Only staging needs downloads. From the checkout run

```powershell
.\benchmark\Compare.ps1 -Godot 'C:\Godot\Godot_v4.8-stable_win64.exe' -StudyOnly
```

Omit -StudyOnly for a future candidate. Missing cast files must block that run. Preserve the printed temporary directory, exact branch commit, OS build, drivers.json, editor and binary hashes. Match the adapter reported by Godot to the correct driver entry, especially on hybrid systems. Reject ambiguous adapters. Inspect logs and decode both AVI files end to end before accepting evidence. Check for stutter, clipping, RTL readability, reflections, door motion, shadow acne, visible texture repetition, foot sliding and audio dropouts. The static views isolate architecture. The moving route exercises the player physics and installed cast. It is not a recorded human play session. Capture a separate manual drive and close-up inspection before approval.

Both renderers use the same EXE. Each still drops 180 warmup frames and samples 240 intervals. Moving runs drop 180 frames and then run 640 physics ticks. Average FPS is one million divided by mean frame microseconds. The 1% low uses the mean duration of the slowest ceiling(N/100) intervals. P99 uses nearest rank. Individual intervals are retained. The final draw call count and estimated video memory are snapshots, not peaks. Zero or unavailable telemetry is unknown. Movies use separate fixed 30 FPS runs excluded from statistics. Repeat three times under identical power and thermal conditions. Compare 1080p PNGs manually. No Windows automation, film, performance or shader output has been validated here.

## Provenance and disposition

- [Poly Haven Asphalt 02](https://polyhaven.com/a/asphalt_02), [CC0](https://polyhaven.com/license). Windows staging checks SHA-256 for untouched 2048 × 2048 diffuse, OpenGL normal and packed AO/roughness/metallic JPEGs. The road shader adjusts wetness and uses the first two packed channels. Local checkouts without downloads use the old procedural shader. The Windows comparison rejects that fallback.
- [Quaternius Universal Animation Library](https://quaternius.itch.io/universal-animation-library), CC0 per the mirror README and LICENSE. Unmodified Godot standard fixture, 53 bones. Imported loop names lose the suffix. Runtime graph blends idle, walk, jog and sprint with spine-filtered pistol stances. No mannequin redistribution planned.
- Original project geometry, estate loft, trim, wheel assemblies and temporary synthesized mono cues. No third-party samples. Replace these audio drafts after listening trials. No final vehicle finish, suspension, opening doors or cockpit approval.
- Existing Vazirmatn from [Google Fonts](https://github.com/google/fonts/tree/main/ofl/vazirmatn), unmodified SIL OFL 1.1. Preserve reborn/OFL.txt and all engine notices with any future distribution.
- [MakeHuman exports](https://static.makehumancommunity.org/oldsite/faq/can_i_sell_models_created_with_makehuman.html) remain a human source candidate only. Audit every add-on, clothing mesh, hair and texture individually and retarget to the tested rest pose. [Khronos Car Concept](https://github.com/KhronosGroup/glTF-Sample-Assets/blob/main/Models/CarConcept/LICENSE.md) was not imported. Its concept design and attribution/trademark review make it unsuitable for the current unmarked working estate. No new external prop pack was imported.

## Evidence ledger

Linux Godot 4.8 headless. 0569a1c and 6bd3302 introduced sound and motion tests. The route measured 44.22 m with 50 step triggers, gate movement and store bus transition. 38141ba exercised proximity, chase camera, steering, moving exit rejection, braking and return to foot at 30, 60 and 120 simulated frame schedules. b42af96 and e11913c introduced the rig and bone checks. The four-instance test observed 1.85 m NPC travel, approach stop and 48 degree aim. These tests do not establish animation or sound quality. Normal test cleanup succeeded. An abrupt --quit-after pack probe still warns about eight live audio objects. Investigate shutdown in native Windows before acceptance. The tree-sitter PowerShell grammar parsed Compare.ps1 only. Native execution remains outstanding.

## Shoulder and gait regression checks

0bc2cb7 and 6f6e701 cover the warehouse west wall at x 8.625. The old aim origin reached x 8.720 inside the wall. A lateral sphere sweep now limits it to x 8.495. The opposite shoulder opens up and the rear boom retracts to 0.293 m when turned into the wall. Four fixture rigs completed the gate route at simulated 30, 60 and 120 frame schedules in headless Godot 4.8. Check near-plane visibility and character occlusion visually on Windows.

0624006 and d85cccb exercise manual movement separately from fixed route velocities. At 60 physics ticks per second diagonal travel reached 1.55, 3.2 and 6 m/s then stopped within the acceleration bound. Route, motion, driving and cast tests passed headless. The fixture run does not demonstrate natural foot placement or final character appearance.

## Mara artwork candidate 01

From the repository root run `python art/mara/build.py` with Blender 4.3.2 on PATH or BLENDER set to the executable. Use a fresh checkout. The script generates or replaces benchmark/cast/MaraBody.glb and mara.tscn. Run the Godot import above before opening Berth.tscn. Generated binaries are local. A bare clone still opens in inspection view. Do not install the mannequin fixture in the character checkout. One actor activates the playable camera but does not satisfy the four-role Windows gate.

- [MPFB revision](https://github.com/makehumancommunity/mpfb2/tree/232321450cb8f1090efb30dd70465c6749dc94d6) provides the CC0 base and the Blender authoring tool. [MakeHuman system pack](https://static.makehumancommunity.org/assets/assetpacks/makehuman_system_assets.html) provides CC0 young_caucasian_female skin, high-poly eyes with brown material, eyebrow004, eyelashes01, ponytail01, male_casualsuit05 and shoes04. These CC0 assets require no attribution. The tool itself is not shipped. Body proportions, garment fitting and material assembly are in sculpt.py and retarget.py.
- The CC0 Quaternius Standard motion source listed above supplies eight clips, baked to the fitted rig. No external Mixamo motion or mannequin geometry is included. The two nominal pistol clips are poses, with weapon attachment still pending. Driving and Interact are imported but not wired to gameplay.
- Blender 4.3.2 exported 33,084 triangles, seven meshes, 52 joints and nine image maps. Skin and garment colour are 2048 square. Clothing normal is 4096 square. Roughness is constant per material. No dedicated skin micro-normal, facial performance, finger animation or foot locking is claimed.
- Rebuilt using MARA_CACHE containing mp.zip, art.zip and both AnimationLibrary_Godot_Standard files. SHA-256 of the local GLB was 3d8de65c8215202ee637d00acf7742e52ed488b368a4aa789dc49affd67968bf. Cold download path unverified. Godot 4.8 headless loaded the same asset in an isolated Berth copy and completed 640 movement ticks. No visual approval. Check elbow and hand orientation, boot contact, hair transparency, fabric intersections and face close-ups before reuse for crew.
