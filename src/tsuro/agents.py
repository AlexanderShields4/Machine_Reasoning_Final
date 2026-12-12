# Strategies that choose moves. I think an agent is any class with these two methods:
#  in my opinion both are strong determinants of who wins
#  choose_start(game, spots) -> (space, port), one of the free edge spots
#  choose_move(game, player) -> (hand_index, rotation) for player's turn
# To add one, write the class and add it to AGENTS. Then use it by name:
#  uv run python -m tsuro.main --p1 <name>      uv run python server/server.py --bot <name>

# Every move a player could make this turn: (hand_index, rotation)
def legal_moves(player):
    return [(i, r) for i in range(len(player.hand)) for r in range(4)]


# Uses the game's random generator, so a seed always replays the same game
class RandomAgent:
    def choose_start(self, game, spots):
        return game.rng.choice(spots)

    def choose_move(self, game, player):
        return game.rng.choice(legal_moves(player))


AGENTS = {"random": RandomAgent}
