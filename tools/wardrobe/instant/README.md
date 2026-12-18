# QuickFit 1.2 build

Keep the original QuickFit 1.1 master. Use Blender 4.3.2 and two absolute paths in the environment. FIT_ROOT is the working directory prepared by tools/avatar/generate.py with the pinned MPFB extension, the complete art pack and tailor.blend preserved before cleanup. FIT_OUT is an empty build folder. Use blender -b [input] --python-exit-code 1 -P tools/wardrobe/instant/[script] in this order.

1. extract.py without input writes extra.blend under FIT_ROOT.
2. assemble.py on the 1.1 Fitting.blend writes Stage.blend.
3. bake.py on Stage.blend writes Baked.blend.
4. legs.py on FIT_ROOT/tailor.blend exports the original unmasked lower legs.
5. restore.py on Baked.blend rebinds lower clothing using the sports base and attaches the leg section, producing Ready.blend.
6. calibrate.py on Ready.blend uses the previous solver for reference-size upper hem contact corrections, producing Calibrated.blend.
7. finish.py on Calibrated.blend embeds scripts, initializes masks and writes Fitting.blend.
8. Run test12.py and views.py separately on Fitting.blend. Ship the packed project beside QuickFit.cmd, Start.py and START.txt. Keep build intermediates outside Git.

## Provenance

The avatar, original UVs and clothing come from the same CC0 pack pinned in tools/avatar/ASSETS.md. SHA-256 b542127a8e25547c7c29c19f2d1d2adb9a664c80396ecd694095dbc8028a0107. Data Collection AB, Joel Palmius and Jonas Hauquier are credited by the pack. CC0 1.0 permits modification and commercial redistribution without attribution. Retain the source notes. Original graphic marks need review before public branding.

- female_casualsuit01 provides tee and jeans. male_casualsuit03 provides the shirt. male_casualsuit05 supplies the field jacket after removing the original inner shirt panels.
- male_elegantsuit01 supplies formal trousers and the jacket with its built-in shirt and tie. male_casualsuit02 supplies the long-sleeve sweatshirt. female_casualsuit02 supplies shorts and female_elegantsuit01 supplies the skirt.
- fedora01 and fedora_cocked supply the hats. shoes01 and shoes03 supply shoes and boots with their integral socks.

Modifications include connected-component separation, new fabric shading and shell thickness, neutral-size relaxation, and morph transfer. Catalog entries extend the 1.1 metadata. The over table declares legal inner layers. The sports kit uses independent mask groups. Empty slots are excluded from sizing and intersection scans. The panel reuses baked sizes and bound deltas and coalesces rapid edits on Blender's main thread. The interactive path does not run the full 1.1 contact solver per edit. Use Triangle overlaps to inspect the current evaluated surfaces. Static corrections cannot prevent all intersections.
