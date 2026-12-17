# PROJECT: LAST DISTRICT

**v0.1 — Low Water** · Windows x64 target · Godot 4.8 stable · GDScript · Compatibility renderer

Mara Vale signed a vacancy survey for a pier that was still occupied. In this offline, single-player crime thriller, she must recover the register that proves it and reach June's radio station before the story disappears.

This development snapshot covers one playable harbor encounter. Windows playability and presentation still need human verification. See [QA and limitations](QA.md).

## Run from source

Clone [the official repository](https://github.com/loyal1365s/last-district), open project.godot in Godot 4.8 stable and press F5 in the editor. For the command line, run these commands at the repository root with Godot on PATH.

```sh
godot --headless --editor --import
godot --path .
```

## Play Low Water
Press Enter to start. North is up. The white marker is Mara. Sprint north between the warehouses. Aim at the red guards with your mouse and hold left click. Press F on foot at the gold register after clearing both. Return south, then east along the waterfront and press F at the gold radio. Blue police follow gunfire. Use cover and keep moving until the search clock expires.

WASD moves, Shift sprints. 1 selects pistol, 2 automatic, 3 close-range heavy weapon. R reloads. E enters the turquoise coupe or exits it. W accelerates, S reverses, A/D steer and Space brakes. Avoid walls. Exit to shoot or interact. Mint cases yield cash with F. Spend $40 at the starting crate to restore health, reserve ammo and armor.

F5 replaces one local checkpoint on foot outside searches. F9 restores it, including after death. Guard positions reset. Enter after death restarts the shift. Esc pauses or resumes. Q quits from a menu. There is no autosave.

## Test and export

Use the editor binary with assertions enabled. The test writes a separate user://qa.json. Check for the PASS line and a clean log. Create a build directory beside the checkout and install matching Godot 4.8 stable export templates.

```sh
godot --headless -- --qa
godot --headless --editor --export-release Windows ../build/LastDistrict.exe
```

Keep LastDistrict.exe and LastDistrict.pck together. Include the [license notices](ASSET_LICENSES.md) with distributions. Extract the full archive before launching LastDistrict.exe on Windows. No public release is implied by the version tag.

## What comes next

First validate the harbor on Windows. Then address navigation and save recovery before expanding the city, branching story and presentation. Track work in [Issues](https://github.com/loyal1365s/last-district/issues), [milestone plan](BACKLOG.md) and the [roadmap](DEVELOPMENT_ROADMAP.md).

- [Design](GAME_DESIGN.md) · [Rules](GAMEPLAY_SYSTEMS.md) · [World](WORLD_DESIGN.md)
- [Story](STORY_BIBLE.md) · [Cast](CHARACTER_DESIGN.md) · [Missions](MISSION_LIST.md)
- [Architecture](TECHNICAL_ARCHITECTURE.md) · [Development agreement](AGENTS.md) · [MIT license](LICENSE)
