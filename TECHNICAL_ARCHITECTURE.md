# Runtime boundaries

Godot 4.8 compatibility renderer. Main scene owns simulation and input. District builder owns meshes and obstacles. Separate rules own weapons and inventory. Use planar distances on the level quay and ray tests against structures. Persist progression locally with versioned checkpoints. Expand to streamed cells and navigation regions before multi-level interiors.

## v0.1 scope

Port.tscn loads game.gd, which owns movement, camera, encounter state, AI and checkpoint arrays. port.gd builds geometry and tests sight lines. kit.gd holds ammunition and cash, hud.gd draws overlays and sound.gd caches synthesized shots. The qa method uses a separate save path. Schema validation remains limited.
