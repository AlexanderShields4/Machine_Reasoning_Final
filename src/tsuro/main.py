#Play one full game with random choices and print every turn
#Run: uv run python -m tsuro.main          (new random game)
#     uv run python -m tsuro.main 42       (same game every time with seed 42)

import random
import sys

from tsuro.board import GameBoard
from tsuro.players import Player, deal, game_result, start_spots, take_turn
from tsuro.tiles import TileBag


def describe(player):
    if not player.alive:
        return f"{player.name} out"
    space, port = player.position
    return f"{player.name} at space {space} port {port}"


def main(seed=None):
    rng = random.Random(seed)
    board = GameBoard()
    bag = TileBag(seed=seed)

    #Two different starting spots on the edge of the board
    first, second = rng.sample(start_spots(board), 2)
    players = [Player("Player 1", *first), Player("Player 2", *second)]
    deal(players, bag)
    print("Start:", ", ".join(describe(p) for p in players))

    turn = 0
    while game_result(players) is None:
        active = players[turn % 2]
        #Every tile has been played and both players are still in: they share the win
        if not active.hand:
            print("All tiles placed. Draw.")
            return "draw"

        hand_index = rng.randrange(len(active.hand))
        rotation = rng.randrange(4)
        space = active.position[0]
        take_turn(board, players, active, hand_index, rotation, bag)
        turn += 1
        print(f"Turn {turn}: {active.name} plays on space {space}, rotation {rotation}. "
              + ", ".join(describe(p) for p in players)
              + f". Bag: {len(bag)}")

    result = game_result(players)
    print("Draw." if result == "draw" else f"{result.name} wins.")
    return result


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else None)
