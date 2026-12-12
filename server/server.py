#Local web server so the viewer can play against a bot
#Kept outside src/tsuro on purpose: the game logic doesn't know this exists
#Run (from the repo root): uv run python server/server.py
#     or pick the default bot: uv run python server/server.py --bot safe
#     (the viewer can also pick the bot for each new game)
#     then in another terminal: cd viewer && npm run dev
#Only listens on this computer (127.0.0.1) and keeps one game at a time

import argparse
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

from tsuro.agents import AGENTS
from tsuro.game import ALL_TILES, Game

PORT = 8765
HUMAN = 0  #you are Player 1 and move first; the bot is Player 2
BOT = 1

game = None
bot_name = "random"  #default bot, set from --bot when the server starts
bot = None
last_bot_move = None  #the hand the bot chose from and what it played, so the viewer can show it


def tiles(hand):
    return [{"tile": ALL_TILES.index(t), "ports": t} for t in hand]


#Everything the viewer needs to draw the game and your hand
def state():
    if game is None:
        return {"phase": "none", "agents": list(AGENTS)}
    result = game.result()
    if len(game.players) < 2:
        phase = "start"
    elif result is not None:
        phase = "over"
    else:
        phase = "your_turn"

    if result == "draw":
        outcome = {"kind": "draw"}
    elif result is not None:
        outcome = {"kind": "win", "winner": f"p{game.players.index(result) + 1}"}
    else:
        outcome = {"kind": "playing"}

    return {
        "phase": phase,
        "record": game.record,
        "startSpots": game.free_start_spots() if phase == "start" else [],
        "hand": tiles(game.hands[HUMAN]),
        #The bot's tiles are hidden in the real game; shown here to watch it decide
        "bot": {"agent": game.agents[BOT], "hand": tiles(game.hands[BOT]), "lastMove": last_bot_move},
        "agents": list(AGENTS),
        "bag": len(game.bag),
        "result": outcome,
        #Where Python says each marker is (the viewer compares this with its own replay)
        "players": [{"id": f"p{i + 1}", "alive": p.alive, "at": list(p.position)}
                    for i, p in enumerate(game.players)],
    }


def new_game(body):
    global game, bot, last_bot_move
    agent = body.get("agent", bot_name)
    if agent not in AGENTS:
        raise ValueError(f"Unknown agent {agent!r}. Choose from: {', '.join(AGENTS)}")
    game = Game(seed=body.get("seed"), agents=("human", agent))
    bot = AGENTS[agent]()
    last_bot_move = None


#You pick your start spot, then the bot picks from the free ones
def start(body):
    game.add_player(body["space"], body["port"])
    game.add_player(*bot.choose_start(game, game.free_start_spots()))


#You play a tile, then the bot answers right away (unless the game just ended)
def move(body):
    global last_bot_move
    if len(game.players) < 2:
        raise ValueError("Pick a start spot first")
    if game.result() is not None:
        raise ValueError("The game is over. Start a new game")
    if game.active() is not game.players[HUMAN]:
        raise ValueError("It's not your turn")
    hand_index, rotation = body["hand_index"], body["rotation"]
    if not 0 <= hand_index < len(game.players[HUMAN].hand):
        raise ValueError(f"hand_index must be 0 to {len(game.players[HUMAN].hand) - 1}")
    if rotation not in range(4):
        raise ValueError("rotation must be 0 to 3")
    game.play(hand_index, rotation)
    if game.result() is None:
        hand = tiles(game.hands[BOT])  #before it plays and draws
        hand_index, rotation = bot.choose_move(game, game.active())
        game.play(hand_index, rotation)
        last_bot_move = {"turn": game.turn, "hand": hand, "handIndex": hand_index, "rotation": rotation}


ACTIONS = {"/api/new": new_game, "/api/start": start, "/api/move": move}


class Handler(BaseHTTPRequestHandler):

    def reply(self, code, data):
        body = json.dumps(data).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/api/state":
            self.reply(200, state())
        else:
            self.reply(404, {"error": "Not found"})

    def do_POST(self):
        action = ACTIONS.get(self.path)
        if action is None:
            return self.reply(404, {"error": "Not found"})
        try:
            length = int(self.headers.get("Content-Length", 0))
            body = json.loads(self.rfile.read(length) or b"{}")
            if game is None and action is not new_game:
                raise ValueError("Start a new game first")
            action(body)
        except KeyError as e:
            return self.reply(400, {"error": f"Missing field {e}"})
        except (ValueError, TypeError) as e:
            return self.reply(400, {"error": str(e)})
        self.reply(200, state())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Local server for playing Tsuro in the viewer")
    parser.add_argument("--bot", default="random", choices=AGENTS, help="the bot's agent")
    bot_name = parser.parse_args().bot
    print(f"Tsuro server running on http://127.0.0.1:{PORT} against the {bot_name} bot (Ctrl+C to stop)")
    HTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
