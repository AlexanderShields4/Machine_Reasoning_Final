#Play one full game with random choices and print every turn
#Run: uv run python -m tsuro.main                 (new random game)
#     uv run python -m tsuro.main 42              (same game every time with seed 42)
#     uv run python -m tsuro.main 42 game.json    (also save it to open in the viewer)

import sys

from tsuro.game import Game


def describe(player):
    if not player.alive:
        return f"{player.name} out"
    space, port = player.position
    return f"{player.name} at space {space} port {port}"


def main(seed=None, save_to=None):
    game = Game(seed=seed)
    #Two different starting spots on the edge of the board
    for space, port in game.rng.sample(game.free_start_spots(), 2):
        game.add_player(space, port)
    print("Start:", ", ".join(describe(p) for p in game.players))

    while game.result() is None:
        active = game.active()
        space = active.position[0]
        hand_index, rotation = game.random_move()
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
    main(int(sys.argv[1]) if len(sys.argv) > 1 else None,
         sys.argv[2] if len(sys.argv) > 2 else None)
