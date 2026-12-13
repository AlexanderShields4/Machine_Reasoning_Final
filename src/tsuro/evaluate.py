#Play many games between two agents and count wins
#Run: uv run python -m tsuro.evaluate random safe
#Each seed is played twice, once with each agent going first, so going first can't favor either

import sys

from tsuro.agents import AGENTS
from tsuro.game import Game


def play_game(seed, p1, p2):
    agents = [AGENTS[p1](), AGENTS[p2]()]
    game = Game(seed=seed, agents=(p1, p2))
    for agent in agents:
        game.add_player(*agent.choose_start(game, game.free_start_spots()))
    while game.result() is None:
        game.play(*agents[game.turn % 2].choose_move(game, game.active()))
    return game.result()


def evaluate(a, b, seeds=500):
    wins = {a: 0, b: 0, "draw": 0}
    for seed in range(seeds):
        for p1, p2 in ((a, b), (b, a)):
            result = play_game(seed, p1, p2)
            if result == "draw":
                wins["draw"] += 1
            else:
                wins[p1 if result.name == "Player 1" else p2] += 1
    print(wins)


if __name__ == "__main__":
    evaluate(sys.argv[1], sys.argv[2])
