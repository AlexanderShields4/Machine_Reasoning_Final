#Play one full game between two agents and print every turn
#Run: uv run python -m tsuro.main (new random game)
#     uv run python -m tsuro.main 42 (same game every time with seed 42)
#     uv run python -m tsuro.main 42 game.json (also save it to open in the viewer)
#     uv run python -m tsuro.main --p1 random --p2 random   (choose each player's agent, for when we expand past random)

import argparse

from tsuro.agents import AGENTS
from tsuro.game import Game


def describe(player):
    if not player.alive:
        return f"{player.name} out"
    space, port = player.position
    return f"{player.name} at space {space} port {port}"


def main(seed=None, save_to=None, p1="random", p2="random"):
    agents = [AGENTS[p1](), AGENTS[p2]()]
    game = Game(seed=seed, agents=(p1, p2))
    for agent in agents:
        game.add_player(*agent.choose_start(game, game.free_start_spots()))
    print("Start:", ", ".join(describe(p) for p in game.players))

    while game.result() is None:
        active = game.active()
        space = active.position[0]
        hand_index, rotation = agents[game.turn % 2].choose_move(game, active)
        game.play(hand_index, rotation)
        print(f"Turn {game.turn}: {active.name} plays on space {space}, rotation {rotation}. "
              + ", ".join(describe(p) for p in game.players)
              + f". Bag: {len(game.bag)}")

    result = game.result()
    print("All tiles placed. Draw." if result == "draw" else f"{result.name} wins.")
    if save_to:
        game.save(save_to)
        print("Saved to", save_to)
    return result



if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Play one game of Tsuro between two agents")
    parser.add_argument("seed", nargs="?", type=int, help="same seed, same game")
    parser.add_argument("save_to", nargs="?", help="save the game to this JSON file")
    parser.add_argument("--p1", default="random", choices=AGENTS, help="Player 1's agent")
    parser.add_argument("--p2", default="random", choices=AGENTS, help="Player 2's agent")
    args = parser.parse_args()
    main(args.seed, args.save_to, args.p1, args.p2)
