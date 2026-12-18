# QuickFit 1.4 • reproducible build and inspection

Keep 1.3 unchanged. Use Blender 4.3.2. FIT_ROOT is the absolute MPFB work directory prepared as described in tools/avatar/ASSETS.md, with bl_ext/local/mpfb and extracted art. FIT_OUT is a new absolute folder with Renders, the 1.3 Thumbnails directory and its Vazirmatn.ttf and OFL.txt. For each step use blender -b INPUT --python-exit-code 1 -P tools/wardrobe/layers/SCRIPT.

1. Run extract.py with no input, then build.py with 1.3 Fitting.blend. This writes Stage.blend outside the original.
2. Run finish.py on Stage.blend. compose.py extends the 1.3 visual/preview13.py text and embeds the resulting script and labels. It does not need the repository at runtime.
3. Run catalog.py on the new Fitting.blend, followed by tests.py, regression.py and gallery.py separately. Run compare.py and micro.py on each version. The hair thumbnails use the actual hair mesh on the head. Include the launcher, font, full thumbnail directory and Fitting.blend in the same directory.
4. Adding hair requires a verified source, extraction entry, style and labels in appearance.json, then another build and thumbnail pass. The original bob remains part of Forma under a visibility mask. New designs use independent meshes, scalp-relative morph transfer and head rig weights. The appearance panel uses the catalog and tint control for each style.

## Rights
MakeHuman Community system pack, CC0 1.0, SHA-256 b542127a8e25547c7c29c19f2d1d2adb9a664c80396ecd694095dbc8028a0107. See ASSETS.md for source URL, license, MPFB revision and credits. New files are hair/{ponytail01,short02,braid01,long01} from that same pack, including their corresponding diffuse maps. Adapted for Forma, head binding, UV-based tint and thumbnail generation. Each .mhclo includes a CC0 statement. No new external UI assets. Font license is in OFL.txt.

## Geometry and rendering
The source skin has no vertices in the 20–80 cm lower-leg interval of the original Forma object. The short-hem leg section remains separate. Two opaque liners share existing garment mesh data and shape keys with object-specific materials and a 0.9 mm garment separation. The base garment is removed from the worn set without destroying catalog geometry. At full transparency only the lining is shown. Covered layers are excluded from active fitting and diagnostics. Skin uses the same 2048-square albedo, 1024-square normal and roughness PNGs as 1.3 with a second procedural pore bump, oil variation, roughness limits and revised subsurface response. The five tones still use a common source map.

Jacket tailoring uses localized falloffs in waist, chest, shoulder and cuff zones, moderated by outer size and inner shirt. The blazer uses a lighter correction. Tucked hems and boot shafts adjust geometry independently. Physical order constraints remain. This is static fitting with no dynamic hair or cloth simulation.
