# Product architecture and first visual milestone

## Proposed layout

Only documentation is present in Phase 0. Future paths are relative to the product branch.

| Path | Owned content |
|---|---|
| app/FittingRoom/Source | C++ domain modules, platform adapters and automated checks |
| app/FittingRoom/Content | Approved runtime avatars, garments, materials, studio, cameras and UI |
| contracts | Versioned body, landmark, garment, pose, look and quality schemas |
| catalog | Searchable metadata, thumbnails and approved asset IDs |
| art/manifests | Source location, licence scope, hashes, units, exporter settings, runtime derivations and review owner |
| tools | Import, mesh comparison, fit validation and package scripts |
| tests/fixtures | Synthetic measurement cases and approved reference poses |
| evidence | Capture manifests and trace links, no private user records |

Keep high-resolution masters, scans, patterns and simulation caches outside the application in versioned restricted storage. Store permitted large binaries through LFS only after verifying hosting limits, locking and a clean checkout. Exclude engine caches, cooked packages, logs and secrets.

## Nine independent responsibilities

1. **Digital human** owns topology ID, anatomical landmarks, bind pose, skin weights, facial rig, collision surface and LOD correspondence. Support separate adult male and female bases with a shared semantic landmark vocabulary. Require independent calibration and garment maps for each topology. Preserve identity across adjustments.
2. **Measurement solver** accepts centimetres, kilograms and adult age parameters. Age and weight are bounded shape priors. Explicit measurements override estimates. Output versioned shape coefficients, dependent joint transforms, achieved measures, residuals and validity. Never promise a unique body from height and weight alone.
3. **Garment fitting** reads a body snapshot and garment variant. Owns graded sizes, rest shape, construction seams, ease, layer order, wrap bindings, skin weights, corrective deltas, collision thickness and supported ranges. Return a valid fit, warning or unsupported result.
4. **Cloth** consumes fitted rest geometry, material presets and current colliders. Simulate a welded proxy, transfer deformation to render geometry, reset after large changes. Keep a validated static fit when simulation is unavailable. Never infer physical pressure or comfort from visual drape.
5. **Catalog** resolves item, variant, material and accessory socket IDs asynchronously. Filter by topology, size, coverage, layer conflicts and rights. Lazy-load selected assets only. New items register through manifests without modifying avatar code.
6. **Studio** owns calibrated floor, scale marker, light presets, background, reflection captures and fixed exposure. Test mirrors separately for rendering cost.
7. **Inspection** owns orbit, pan, zoom, framing and landmark focus. Preserve camera and exposure between comparisons. Provide front, profile, back, face, hands and feet views.
8. **Looks** persists versioned body parameters, garment IDs and sizes, material overrides, studio and camera state. Resolve missing assets explicitly. Compare A/B using identical pose and framing. Avoid storing raw scans.
9. **Settings** selects texture residency, LOD, hair, lighting, cloth and display budgets. No quality preset changes measurements or silently replaces a garment size.

## Shape and fit sequence

Use neutral standing posture, bare-foot floor origin, explicit left/right markers and centimetres. Define stature floor to crown, inseam crotch to floor, shoulder breadth between acromia, and chest, waist and hip loops at documented anatomical planes. Exclude hair, accessories and clothing from all measurements. Store barycentric landmarks on a stable reference surface and verify closed intersection loops.

Fit constrained coefficients by minimizing weighted squared measurement residuals plus a calibrated shape prior and penalties for collapsed or inverted geometry. Recompute landmarks after joint-length and local girth changes. Return nearest supported values with residuals for conflicting inputs. Never silently clamp. Apply one consistent rest-pose transform to skeleton, skin, body correctives, attachment sockets and collision proxies. Validate elbow, hip, shoulder and knee bends after solving. Track revision IDs so late asynchronous garment loads cannot overwrite a newer fit.

Choose a graded garment using actual finished dimensions and intended ease. Bind its pattern or fitted cage to the supported body topology. Apply size deltas, local correctives and layer clearance before skinning and drape. Test stretch along warp and weft, seam continuity, hem length and body penetration across poses. Reject invalid combinations. During a slider drag use the verified fitted mesh. On release refresh collision shapes, rebuild or select a precomputed cloth rest variant, settle and publish atomically. If runtime rest changes fail, restrict simulation to verified variants. A shared skeleton alone does not establish fit.

## Milestones and stop conditions

| Order | Deliverable | Evidence needed to proceed |
|---|---|---|
| 0 | Documentation and engine decision | Historical refs intact and feasibility limits recorded |
| 1A | Windows workstation and neutral studio | Clean cooked launch, actual GPU inventory and repeatable scale, exposure and camera settings |
| 1B | One fully detailed adult with fitted opaque base layer | Full rotation, close-ups, lighting pair, surface and anatomical review |
| 1C | Adjustable proportions and pose corrections | Measured residuals, deformation sweep and performance captures on target |
| 2 | One graded test garment | Size matrix, layer clearance, movement and settling evidence before catalog expansion |
| 3 | Second adult body configuration and accessory anchors | Independent calibration plus the same fit tests |
| 4 | Wardrobe, comparison, saved looks and Windows deployment | Offline load, version migration, memory stress, privacy and rights review |

### Avatar implementation sequence

1. Select one rights-cleared adult source with detailed eyelids, tear line, lips, ears, fingers, toes and nails. Inspect source topology and texture provenance. Reject stylized anatomy and any licence that blocks morphing or distribution.
2. Preserve the master sculpt. Retopologize around joints and facial landmarks, unwrap and bake base colour without lighting, micro-normal, roughness, cavity and thickness. Inspect seams and tangent consistency. Build separate cornea, iris, lashes, brows, hairline and silhouette cards. Match root colour and directional highlights.
3. Fit joints, author corrective shapes and build a close-up runtime mesh first. Derive lower LODs with landmark and morph transfer. Compare projected silhouettes and facial detail before approving each reduction.
4. Calibrate stature, shoulder breadth, waist, hips and inseam independently. Exercise minimum, midpoint, maximum and mixed extremes in neutral, arm raise, bend and seated poses. Proposed engineering tolerances are 0.5 cm for linear values and 1 cm for girths on supported profiles. Report outliers and repeatability. Validate against independent reference measurements before making sizing claims.
5. Capture lossless 1080p front, rear, side, face, hairline, hands and feet under neutral and warm lighting. Record an uninterrupted orbit and proportion sweep. Reject visible intersections, joint collapse, texture swimming, floating feet, abrupt LOD changes or inconsistent identity. Review anatomy, materials and deformation separately. Missing evidence leaves the milestone open.

### Performance experiment

Start at native 1080p with one avatar, baked studio lighting plus limited movable key and fill, reflection captures, hair cards and streamed textures. Keep hardware ray tracing, Lumen, strand simulation and live mirrors off initially. Preserve close-up face and hand detail. Reduce room effects before avatar fidelity. Add one cost at a time. Use separate garment simulation proxies, bounded iterations and sleeping when settled.

On Windows 10 and 11 x64 run three identical packaged 60-second passes after warmup covering zoom, orbit, morph drag and pose changes. Separately log cold start and shader compilation. Record build SHA, exact hardware, OS, driver, renderer, screen percentage, quality profile, CPU/GPU times, median and p99 frame times, dedicated memory budget and peak residency, RAM and morph latency. Compare unrecorded timings with separately captured video. Proposed target is 16.7 ms median and 33.3 ms p99, with 20% dedicated budget headroom. These are objectives only. Escalate image loss or persistent stalls before selecting a shipping profile.
