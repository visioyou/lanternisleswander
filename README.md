[![make.fun · best-open-world-game-20261224-0000](https://make.fun/badge/best-open-world-game-20261224-0000.svg)](https://make.fun/bounty/best-open-world-game-20261224-0000?utm_source=github&utm_medium=readme&utm_campaign=best-open-world-game-20261224-0000)
[![rank](https://make.fun/badge/best-open-world-game-20261224-0000/visioyou/lanternisleswander/rank.svg)](https://make.fun/bounty/best-open-world-game-20261224-0000/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=best-open-world-game-20261224-0000)
[![reward](https://make.fun/badge/best-open-world-game-20261224-0000/visioyou/lanternisleswander/reward.svg)](https://make.fun/bounty/best-open-world-game-20261224-0000?utm_source=github&utm_medium=readme&utm_campaign=best-open-world-game-20261224-0000)

# Lantern Isles

A cozy open-world lantern hunt in a single HTML file — no dependencies, runs
fully offline. A storm scattered the twelve festival lanterns across a dusk-lit
island. Explore the village, flower meadow, pine forest, rocky highlands, east
cove and central shrine; ask the islanders for hints; dodge the patrolling
shadow wisps; and relight all 12 lanterns to bring the festival back.

Features: a seeded island larger than the viewport with smooth camera follow,
collision with trees/rocks/houses/water, stamina sprinting, three NPCs with
dialogue and heart-mending, six patrolling wisps (touch = lose a heart +
knockback, three hearts total), a live minimap with lantern markers, an
objective compass hint, fireflies and particle bursts, WebAudio sound effects,
a timer with an S/A/B/C win rating, and basic touch controls.

## Objective

Collect all **12 lost lanterns**. Golden dots on the minimap mark the ones
still missing, and the objective line points toward the nearest glow. If the
wisps snuff all three of your hearts, your light goes out — islanders can
mend one heart each the first time you talk with them.

## Controls

- **WASD / Arrow keys** — move
- **Shift** — sprint (drains stamina)
- **E** — talk to islanders
- **M** — mute / unmute
- **R** — restart
- **Enter** — start
- **Touch** — left joystick to move, SPRINT and TALK buttons

## Run

```sh
python3 main.py
```

This writes `index.html` into `$MAKEFUN_OUTPUT_DIR` (or `/output` if unset).
Open that file in any browser to play — it needs no network access.

## License

MIT — see [LICENSE](LICENSE).
