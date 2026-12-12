# Tsuro viewer

A standalone web app for playing against the Python random bot and replaying games. It is separate
from the Python solver: nothing in `src/tsuro/` imports it. In Play it talks to `server/server.py`,
which runs the real Python game; in Replay it reads game files.

## Run it

Needs Node 20 or newer.

```bash
uv run python server/server.py     # from the repo root, only needed for Play
cd viewer
npm install
npm run dev                        # open the printed localhost address
```

- `npm test` checks the viewer against the Python project (same 35 tiles in the same order as
  `src/tsuro/tileArray.txt`, same rotation rule, same board and port numbering) and checks the replay rules.
- The games under Replay are in `src/demo/`, saved by the Python code:
  `uv run python -m tsuro.main 0 viewer/src/demo/safe-seed-0-win.json --p1 safe --p2 safe` (run from the repo root).
- `npm run build` makes a static site in `dist/`.
- Add `?sheet` to the address to see all 35 tiles in every rotation.

Play: click a dot on the edge to start, pick a tile (1–3), rotate it (Q and E), and press Enter or
**Place tile**. The dashed line shows where the tile would take you before you place it.

Replay: ← and → step through moves, space plays and pauses, Home and End jump to the start and end.
Links keep the game and move, e.g. `?game=safe-seed-0-win&move=10`.

## Game files

Use **Open game file** (or drop a file on the page) to view a game. A game file stores only the
decisions; the viewer replays the rest. The square a tile goes on is never stored, because by the
rules it is always the empty square in front of the player placing it.

```json
{
  "version": 1,
  "title": "You vs the random bot",
  "players": [
    { "id": "p1", "name": "Player 1", "agent": "human" },
    { "id": "p2", "name": "Player 2", "agent": "random" }
  ],
  "start": [
    { "player": "p1", "space": 5, "port": 3 },
    { "player": "p2", "space": 32, "port": 1 }
  ],
  "moves": [
    { "player": "p1", "tile": 12, "rotation": 1 }
  ]
}
```

| Field | Meaning |
| --- | --- |
| `space` | Square 0–35, row by row from the top-left (same as `board.py`) |
| `port` | 0–1 bottom, 2–3 right, 4–5 top, 6–7 left (same as `board.py`) |
| `tile` | Line number of the tile in `tileArray.txt`, counting from 0 |
| `rotation` | Quarter turns 0–3, using the rotation rule in `tileArray.txt` |
| `agent` | Free text naming the agent that played that side |

If a file breaks the rules (a start point not on the edge, a tile used twice, a move after the game
ended), the viewer says which move is wrong instead of showing it.
