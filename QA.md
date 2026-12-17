# 0.1 • Phase report and release notes
## Phase 0
Linux, Git 2.56.1, Godot 4.8 stable, about 19 GB free. The initial workspace contained the brief only. Nine design documents define the proposed game. No runtime benchmark applies to planning. Mission names after Low Water are proposals.
## Phase 1 • Candidate
Port.tscn and game.gd integrate mission, camera, movement, damage, pursuit, store, JSON checkpoint and retry. port.gd builds the quay. kit.gd, sound.gd and hud.gd provide equipment, shot audio and overlay. project.godot and export_presets.cfg configure the build.

Headless Godot assertions passed for entry, acceleration, exit, salvage deduplication, purchase, locked objective, guard kills, weapon use, reload, officer spawn and timeout, save and restore, payout, death and reset. A separate simulated walk with direct aim and AI updates finished both objectives at 73 HP after moving the parked car clear of the return route. Test used method calls, not desktop input. Final integration run reached PASS at 1390 ms including one second of audio cleanup.

Windows x64 release export completed without logged errors. EXE 104544768 bytes, PCK 24756 bytes. Linux headless launch of exported PCK through ten frames including shutdown took 0.373 seconds with 96368 KiB peak RSS. These numbers do not measure Windows loading, playtime or GPU performance.

Virtual X display could not open a listening socket. No rendered review, audio listening test, Windows execution, controller feel, RTX frame rate or human timing verified. Early procedural models, simple collision and pursuit can clip or stick at corners. Single save slot, no corruption recovery. No civilian simulation, full campaign, interiors, soundtrack, graphics menu or weather. Next gate is a Windows visual and input playthrough followed by combat tuning, navigation and performance profiling before phase 2.

## v0.1 — Low Water baseline verification

On 2026-12-17 a clean git archive of the documented game was imported with Godot 4.8 stable on Linux. The debug integration test reported PASS at 1124 ms including its cleanup delay and completed the scripted route at 73 HP. The Windows x64 export succeeded. The resulting PCK ran for ten headless frames on Linux. These checks do not verify the Windows executable, rendered output, sound quality or human controls. Follow issues #1 through #3 for those checks. The snapshot is a development baseline.
