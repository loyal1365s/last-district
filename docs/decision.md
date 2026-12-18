# Phase 0 · decision record · 2026-12-18

## Repository boundary

GitHub REST returned two branches and one tag before creation. main and v0.1 resolve to bd6f265b0406b2f62cd2a926b7332d3c0b7d8841 (Low Water). development/v0.2-harbor-reborn ends at f5a22da4c2711a3fc9000c2c7a692bbc8b2bfb66 (Mara review guide), following 4eec0af (evaluation routing) and b6d8ded (character checks). Treat both lines as read-only history. Neither branch was reported protected by GitHub. This is a working agreement, not a server lock.

Start product/virtual-fitting-room at 5bfe5779c34f60fd8aab3eb47761aea35a58e458, the verified LICENSE-only initial commit. Preserve MIT text. Do not merge the retired application into this branch. No reuse of Mara, characters, scripts, shaders, game assets or test fixtures is approved. A separate provenance and visual review is required even for assets previously described as CC0.

The mounted workspace contains exported source directories and packages without a .git worktree. No local branch, origin, index or dirty-state comparison is available. Git 2.56.1 ls-remote against the official HTTPS URL failed certificate verification. TLS verification stayed enabled. GitHub API and connector supplied refs and commit evidence. No changes to local exports or historical refs.

## Execution host versus target

Debian 13 Linux, Intel Xeon Platinum 8573C, 9 logical processors available to nproc, 9.7 GiB reported RAM, 17 GiB free on a 20 GiB workspace at inspection. No exposed NVIDIA or DRI node, nvidia-smi, measurable VRAM or Windows installation. Godot 4.8 stable 6b1d9928d, Blender 4.3.2 and GCC 14 found. No UnrealEditor found. No MSBuild, CMake, Clang or dotnet on PATH. Windows SDK and MSVC unavailable here. No Windows GPU host was inspected.

Reference deployment is Windows 10/11 x64 at 1920×1080. Treat the supplied RTX 2060 8 GB description as unverified. Record exact adapter, dedicated memory, driver, OS build, CPU and RAM via DXGI and dxdiag before benchmarking. Test 6 GiB as a separate fallback if detected. Never infer dedicated memory from shared memory.

## Decision

Use Unreal Engine **5.8.4** for the first Windows feasibility trial. Pin the installed build identifier, plugin versions, SDK and driver alongside the first captures. No engine project yet. This sandbox cannot establish feasibility. If the target cannot sustain the baseline while preserving close-up detail, repeat the identical asset and camera trial in a clean Godot 4.8 stable project before committing to production.

| Concern | UE 5.8.4 | Godot 4.8 stable |
|---|---|---|
| Human appearance | Start with skin subsurface profile, separate cornea and iris, hair cards, cloth sheen and detail normals. Evaluate strands separately. | StandardMaterial3D and custom shaders can support PBR and skin. Budget custom eye, hair and fabric shading and authoring tools. |
| Shape | Skeletal morph targets and joint offsets with corrective poses. Test imported deltas at every LOD. | MeshInstance3D blend shapes and Skeleton3D modifiers. Same inverse measurement solver needed. |
| Fit and cloth | Author size-specific meshes and Chaos Cloth panels, weight maps and collisions. Validate runtime rest-shape changes before relying on them. | SoftBody3D supports deformable surfaces. Garment pattern, calibration, collision and rest-shape tooling need separate engineering. |
| Creation | Blender masters, controlled FBX import, materials and Dataflow assets. Higher import and shader iteration costs. | Blender to glTF, scriptable import, easier text scene reviews. Existing harbor scenes have no validated fit model. |
| Target | Strongest integrated character tools, highest rendering and memory risk. Measure packaged DX12. | Test Forward+ with matched lights. Compatibility changes shading, so validate separately. Neither has measured performance. |
| Deployment | Win64 development then shipping through UAT BuildCookRun. Include prerequisites, test offline on both OS versions. | Matching export templates, Windows EXE and PCK, headless export. Verify shader differences on hardware. |
| Collaboration | Git LFS and locks for binary content. Review exported manifests and imagery alongside changes. | Text scenes and scripts, LFS for meshes and textures. Both require pinned imports and GPU review. |

## Provisioning and legal checks

Proposed workstation budget, not measured minimums: Windows 11 x64, 64 GiB RAM, 250 GiB free SSD, discrete graphics with current drivers. Separate low-end target from authoring. Install UE 5.8.4 with Windows platform support, VS 2026 18.x Game Development with C++, MSVC 14.50, Windows SDK 10.0.26100, engine prerequisites, UBT/UAT, Blender 4.3.2, Git and Git LFS. Verify compiler selection with a blank Win64 package and record exact versions. No paid DCC dependency required in Phase 0. Epic lists RTX 3070-class or above for MetaHuman Creator and recommends 16 physical high-performance cores and 32 GB RAM. Keep Creator optional and off the reference machine.

Before distribution classify internal, client and consumer delivery under the current Epic EULA. Check seats, royalties, runtime redistribution and third-party terms. Keep restricted sources in access-controlled storage, never in a public Git history. Require written scan consent, commercial modification rights, runtime redistribution terms, attribution, provenance, hashes and retention rules. The inherited MIT licence cannot grant rights to external assets. Keep identifiable measurements local by default with explicit deletion and opt-in export.

## Primary references

- [Epic 5.8.4 hotfix](https://forums.unrealengine.com/t/5-8-4-hotfix-released/2842775)
- [UE 5.8 Windows toolchain](https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-up-visual-studio-development-environment-for-cplusplus-projects-in-unreal-engine?application_version=5.8)
- [MetaHuman hardware](https://dev.epicgames.com/documentation/metahuman/metahuman-hardware-requirements-in-unreal-engine)
- [Chaos Cloth 5.8](https://dev.epicgames.com/community/learning/tutorials/Wb2V/unreal-engine-chaos-cloth-updates-5-8)
- [Godot mesh morphs](https://docs.godotengine.org/en/4.8/classes/class_meshinstance3d.html) and [soft bodies](https://docs.godotengine.org/en/4.8/classes/class_softbody3d.html)
- [Epic licensing](https://www.unrealengine.com/license) and [Godot licence](https://godotengine.org/license/)
