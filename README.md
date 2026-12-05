# Skill Hunt

A small 3D browser game built with three.js. A little engineer grows into an agentic engineer: collect hard and soft skills to fill the skill rose, survive waves of "hype bugs", pick upgrades and weapons, and beat four promotion bosses and a final interview.

It is a single `index.html` with no build step. three.js loads from the jsDelivr CDN. Music and sound effects are synthesized live with the Web Audio API, so there are no audio files.

## Play

- **GitHub Pages:** push this folder and turn on Pages (Settings → Pages → Deploy from branch → `main` / root).
- **Locally:** open it through any static server, for example `python3 -m http.server 8000`, then go to http://localhost:8000.

## Controls

| Action | Keyboard | Touch |
| --- | --- | --- |
| Move | WASD / arrow keys, or click the floor | Drag anywhere (virtual stick) |
| Jump (double jump with an upgrade) | Space | Jump button |
| Dash (brief invulnerability) | Shift | Dash button |
| Pick upgrade card | 1 / 2 / 3 or click | Tap |
| Pause menu (resume, restart, quit, volume) | Esc / P, or the Pause button | Pause button |
| Music on/off | M or the Music button | Music button |

Shooting is automatic: every weapon targets the nearest threat.

## Leaderboard

- On GitHub Pages there is no backend, so scores are saved in each player's browser (`localStorage`).
- For a shared leaderboard, run the bundled server, which serves the game and a small JSON API (`GET/POST /api/scores`, stored in `scores.json`):

  ```
  python3 server.py 3001
  ```

  The game uses the API when it is there and falls back to browser storage when it is not. Scores are computed in the browser and the server only checks ranges, so it is not cheat-proof.

## Tuning

All balance values are near the top of the script in `index.html`:

- `MIN_T`: minimum seconds per career level before the boss review
- `LVL_AT`: skill totals needed for each review
- `BOSSES`: boss HP, speed and attack patterns
- `ED`: regular enemies
- `UPS` and `WPN`: upgrade cards and weapons
