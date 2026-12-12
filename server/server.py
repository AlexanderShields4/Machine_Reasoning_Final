#Local web server so the viewer can play against a bot
#Kept outside src/tsuro on purpose: the game logic doesn't know this exists
#Run (from the repo root): uv run python server/server.py
#     or pick the bot's agent: uv run python server/server.py --bot random
#     then in another terminal: cd viewer && npm run dev
#Only listens on this computer (127.0.0.1) and keeps one game at a time

import argparse
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

from tsuro.agents import AGENTS
from tsuro.game import ALL_TILES, Game

PORT = 8765
HUMAN = 0  #you are Player 1 and move first; the bot is Player 2

game = None
bot_name = "random"  #set from --bot when the server starts
bot = None


#Everything the viewer needs to draw the game and your hand
def state():
    if game is None:
        return {"phase": "none"}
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
        "hand": [{"tile": ALL_TILES.index(t), "ports": t} for t in game.hands[HUMAN]],
        "bag": len(game.bag),
        "result": outcome,
        #Where Python says each marker is (the viewer compares this with its own replay)
        "players": [{"id": f"p{i + 1}", "alive": p.alive, "at": list(p.position)}
                    for i, p in enumerate(game.players)],
    }


def new_game(body):
    global game, bot
    game = Game(seed=body.get("seed"), agents=("human", bot_name))
    bot = AGENTS[bot_name]()


#You pick your start spot, then the bot picks from the free ones
def start(body):
    game.add_player(body["space"], body["port"])
    game.add_player(*bot.choose_start(game, game.free_start_spots()))


#You play a tile, then the bot answers right away (unless the game just ended)
def move(body):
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
        game.play(*bot.choose_move(game, game.active()))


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
