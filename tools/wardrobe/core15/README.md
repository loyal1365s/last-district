# QuickFit 1.5 • Blender 4.3.2

For inspection, use the distributed Fitting.blend with Start.py, QuickFit.cmd, Thumbnails and Vazirmatn.ttf. See START.txt. The 1.4 archive and scenes are unchanged. This source directory excludes generated binaries.

## Authoring order

Use the original Forma asset pipeline and licensed inputs from 1.4. FIT_ROOT is the existing MPFB staging directory with bl_ext/local/mpfb and tailor.blend. FIT_OUT is a fresh staging directory with the 1.4 thumbnails, font and license. Use Blender 4.3.2 background with --python-exit-code 1 and -P for each step.

1. Run surface.py on FIT_ROOT/tailor.blend before destructive export masking. Run variants.py in six fresh factory sessions with -- Base, Masculine, Maturity, MassUp, MassDown and Athletic respectively.
2. Run body.py on the original QuickFit 1.4 Fitting.blend. Run patterns.py on FIT_OUT/Complete.blend, then finish.py on FIT_OUT/Patterns.blend. This embeds the extended UI, fitting code and procedural materials. Keep runtime.py, extend.py and designs.json alongside the builder.
3. On the new Fitting.blend run ease.py **once** and cards.py. Copy the launcher, Start.py and START.txt. Run check.py, evidence.py and inspection.py separately on Fitting.blend with FIT_OUT/Renders created. Use ../layers/compare.py for matched 1.4 and 1.5 comparison images.
4. Distribute only the final scene, thumbnails, launcher, font, notices, instructions, evidence and results. Intermediate .blend and numpy files are authoring data.

## Boundaries

The editable HeadSource mesh data block retains source_vertex indices. Forma uses one welded body at runtime. HeadInterface, NeckSeam and neck_edges mark the transfer region. Cheek is a local example corrective. Features carries the eyes, brow and lashes, hair objects share the original rig. A future importer must retopologize, reconcile head weights, fade replacement deltas to zero at the seam and reposition eyes and hair. There is no live head swapping or photo reconstruction.

The technical zones are opaque face material assignments on the actual continuous body. No substitute lining or missing-limb insert. The optional temporary mask hides only central patches under untransformed opaque bases. Clothing order and panel focus are independent. Standard bases are suppressed by the under slot. No arbitrary layer permutations.

Designs and translations are JSON. The first seven numeric values after each fabric identifier describe panel cuts in meters. Standard fit.py measurements and ease are in cm. Grading offsets, nearest-point transfer, taper and profile corrections are approximations. The cloth nodes, shape-key authoring, callbacks, BVH diagnostics, modifiers, UI and preview camera rely on Blender. Unreal needs its own material conversion, runtime deformation and UI. No Unreal build is included.
