# Machine_Reasoning_Final: Tsuro

Tsuro Engine in Python, built on tile port connections

## Layout

```
src/tsuro/  our game logic

(AI assisted code):
server/     local server so we can play Python bot
viewer/     browser app for replays/playing
```

## Info on UV

- [UV](https://docs.astral.sh/uv/)

## To run

```bash
uv run python -m tsuro.main     # new random game
uv run python -m tsuro.main 42  # set seed
uv run python -m tsuro.main 42  game.json # set seed and save it
uv run python -m tsuro.main --p1 random --p2 random # choose each players agent
```

## Play against the bot in browser

```bash
uv run python server/server.py
```

seperate terminal:

```bash
cd viewer && npm install && npm run dev   # open the address it prints
```

## The viewer

- **Play**: you against the python bot through the server

- **Replay**: step through any saved game
