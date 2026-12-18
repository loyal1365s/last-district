# Forma 01 · internal fitting asset

Source and rights

- Blender 4.3.2 Linux, MPFB2 revision 232321450cb8f1090efb30dd70465c6749dc94d6 from https://github.com/makehumancommunity/mpfb2/tree/232321450cb8f1090efb30dd70465c6749dc94d6 . Archive SHA-256 d1f46f86b23b30cbbf7131773d0d849148491aa1a9ab5b09502a4c928aba7f12 . The CC0 MakeHuman base, body targets and game_engine weights are used to fit an adult body. The Blender extension itself is an external tool and is not bundled.
- MakeHuman Community system assets by MakeHuman contributors, https://static.makehumancommunity.org/assets/assetpacks/makehuman_system_assets.html . Source https://files.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip . SHA-256 b542127a8e25547c7c29c19f2d1d2adb9a664c80396ecd694095dbc8028a0107 . CC0 1.0 https://creativecommons.org/publicdomain/zero/1.0/ permits commercial reuse, adaptation and redistribution without required attribution. Preserve these credits for provenance.
- Selected pack paths: skins/young_asian_female (diffuse), eyes/high-poly and eyes/materials/green_eye.png, eyebrows/eyebrow008, eyelashes/eyelashes03, hair/bob02, clothes/female_sportsuit01 (fitted base layer, diffuse, normal and AO). Meshes fitted and joined, covered geometry masked, UVs retained, weights transferred. Skin_NormalGL, Skin_Roughness and Knit_Roughness are original procedural maps. They are not captured skin scans.
- No retired project model, motion or game content is used. No MetaHuman dependency.

## Rebuild and import

From a product checkout use Python 3.11+ with numpy and scipy and Blender 4.3.2 on PATH. Run python tools/avatar/generate.py. The script downloads verified sources, stages six fitted forms and outputs dist/Forma. Compare Tapes.inl with app/FittingRoom/Source/FittingRoom/Tapes.inl when changing topology. Never mix tape data and geometry from different generations. Forma.blend is the packed editable subdivision master. Forma.fbx is the unsubdivided runtime export with the same morph basis. Keep the master outside Content.

For UE 5.8.4 set FORMA_DIR to the absolute folder containing Forma.fbx and Textures before launching the editor. Build the editor target and enable Python Editor Script Plugin in the evaluation project if available. Execute tools/avatar/import_ue.py from the editor in a clean /Game/Avatar destination. The import script has not run in UE. If Interchange ignores legacy FBX flags, explicitly choose Skeletal Mesh, centimetre scene conversion, new skeleton, morph targets on, animations off, and check all 14 targets in the mesh editor. Confirm the six material slots, transparent cutouts, normal green channel and 162 cm neutral stature before accepting. Save assets under /Game/Avatar/Forma. Use Git LFS for .uasset and .fbx. Do not commit cache files or temporary generation products.

## Controls and limits

Play in StudioMode. Up/down selects a row and left/right edits. Delete unlocks the current tape. R resets. F5 writes Saved/Forma-v1.txt and F9 restores. This unencrypted local file contains body dimensions. Delete it to erase the saved profile. A/D orbit, W/S zoom, 1 full body, 2 face, 3 feet and L lighting.

The profile slider interpolates two adult geometry fits on one topology. It does not infer gender identity. Age and kg are bounded priors, not calibrated physical predictions. Stature is floor-to-crown and shoulder span uses outer surface points. Chest, waist, hips and one upper thigh use neutral convex surface paths displaced by the same morph coefficients. They are approximate 3D tape lengths, not continuously resliced contours. Shoulder span is not clinical acromion breadth. Requested and achieved values can differ. Body editing is for a static fitting pose. Joint pivot recalibration, corrective poses, extreme combinations, hair edges, garment intersections, hands, toes and final visual quality require additional review. There is no sizing guarantee.
