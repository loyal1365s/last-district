# PROJECT: LAST DISTRICT — Game Development

Initial issue specifications. Use GitHub for live status and link each item to its issue and subsequent PR. P0 blocks validation, P1 is high priority and P2 is planned. See [workflow](AGENTS.md).

| Milestone | Phase | Priority | Status | Issue | Acceptance evidence |
|---|---|---|---|---|---|
| Harbor validation | 1 | P0 | Todo | [#1 Verify Low Water on Windows 10 and 11](https://github.com/loyal1365s/last-district/issues/1) | Complete the mission offline on each OS. Record input, audio, death, retry and F5/F9 after restart. |
| Harbor validation | 1 | P0 | Todo | [#2 Review readability and combat](https://github.com/loyal1365s/last-district/issues/2) | Capture 1080p day scenes, HUD, aiming and car exit. Record clipping and time a human playthrough. |
| Harbor validation | 1 | P1 | Todo | [#3 Profile the reference PC](https://github.com/loyal1365s/last-district/issues/3) | Record CPU, RTX 2060, driver, RAM, load time, RSS, median and 1% low FPS on the same route three times. |
| Combat and navigation | 2 | P1 | Backlog | [#4 Test obstacle navigation](https://github.com/loyal1365s/last-district/issues/4) | Check six warehouse corners and line of sight. Guards must route around cover and lose sight behind walls. |
| Combat and navigation | 2 | P1 | Backlog | [#5 Validate car collision and exit](https://github.com/loyal1365s/last-district/issues/5) | Test forward, reverse and blocked doors at all sheds. No exit inside walls or stuck driver. |
| Save integrity | 2 | P1 | Backlog | [#6 Protect checkpoints against malformed data](https://github.com/loyal1365s/last-district/issues/6) | Test truncated JSON, invalid slots and old schemas. Retain the last good state and show recovery guidance. |
| World expansion | 3 | P2 | Backlog | [#7 Plan the industrial connection](https://github.com/loyal1365s/last-district/issues/7) | Map both directions, NPC paths and one secret. Measure streaming and return travel before adding more districts. |
| Campaign | 4 | P2 | Backlog | [#8 Model story decisions](https://github.com/loyal1365s/last-district/issues/8) | Trace all three endings through dependencies. Verify save and reload at each branch. |
| Presentation | 5 | P2 | Backlog | [#9 Review art and audio sources](https://github.com/loyal1365s/last-district/issues/9) | Inventory every new asset, record licenses and review silhouettes, lighting and audio on hardware. |
| Release checks | 6 | P2 | Backlog | [#10 Rebuild from a clean tag](https://github.com/loyal1365s/last-district/issues/10) | Import in a fresh checkout, export Windows and record archive hash, notices and offline smoke results. |
| Distribution | 7 | P2 | Backlog | [#11 Prepare release candidate](https://github.com/loyal1365s/last-district/issues/11) | Attach QA results and installation guide to a private review. Wait for explicit approval before public release. |
