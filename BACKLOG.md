# PROJECT: LAST DISTRICT — Game Development

Initial issue specifications. Use GitHub for live status and link each item to its issue and subsequent PR. P0 blocks validation, P1 is high priority and P2 is planned. See [workflow](AGENTS.md).

| Milestone | Phase | Priority | Status | Issue | Acceptance evidence |
|---|---|---|---|---|---|
| Harbor validation | 1 | P0 | Todo | Verify Low Water on Windows 10 and 11 | Complete the mission offline on each OS. Record input, audio, death, retry and F5/F9 after restart. |
| Harbor validation | 1 | P0 | Todo | Review readability and combat | Capture 1080p day scenes, HUD, aiming and car exit. Record clipping and time a human playthrough. |
| Harbor validation | 1 | P1 | Todo | Profile the reference PC | Record CPU, RTX 2060, driver, RAM, load time, RSS, median and 1% low FPS on the same route three times. |
| Combat and navigation | 2 | P1 | Backlog | Test obstacle navigation | Check six warehouse corners and line of sight. Guards must route around cover and lose sight behind walls. |
| Combat and navigation | 2 | P1 | Backlog | Validate car collision and exit | Test forward, reverse and blocked doors at all sheds. No exit inside walls or stuck driver. |
| Save integrity | 2 | P1 | Backlog | Protect checkpoints against malformed data | Test truncated JSON, invalid slots and old schemas. Retain the last good state and show recovery guidance. |
| World expansion | 3 | P2 | Backlog | Plan the industrial connection | Map both directions, NPC paths and one secret. Measure streaming and return travel before adding more districts. |
| Campaign | 4 | P2 | Backlog | Model story decisions | Trace all three endings through dependencies. Verify save and reload at each branch. |
| Presentation | 5 | P2 | Backlog | Review art and audio sources | Inventory every new asset, record licenses and review silhouettes, lighting and audio on hardware. |
| Release checks | 6 | P2 | Backlog | Rebuild from a clean tag | Import in a fresh checkout, export Windows and record archive hash, notices and offline smoke results. |
| Distribution | 7 | P2 | Backlog | Prepare release candidate | Attach QA results and installation guide to a private review. Wait for explicit approval before public release. |
