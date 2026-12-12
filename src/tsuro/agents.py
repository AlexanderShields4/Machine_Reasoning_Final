# Strategies that choose moves. I think an agent is any class with these two methods:
#  in my opinion both are strong determinants of who wins
#  choose_start(game, spots) -> (space, port), one of the free edge spots
#  choose_move(game, player) -> (hand_index, rotation) for player's turn
# To add one, write the class and add it to AGENTS. Then use it by name:
#  uv run python -m tsuro.main --p1 <name>      uv run python server/server.py --bot <name>

from tsuro.tiles import rotate


# Every move a player could make this turn: (hand_index, rotation)
def legal_moves(player):
    return [(i, r) for i in range(len(player.hand)) for r in range(4)]


# Where player would end up if this tile were placed in front of them, without placing it:
# (space, port) facing an empty square, or -1 for off the board.
# An empty square's connection[p] already holds the far end of the path leaving through p
# (the board updates every path as tiles go down), so this is a lookup, not a copy
def end_if_placed(board, player, tile):
    space, port = player.position
    conn = board.board[space].connection
    end = conn[tile[port]]
    # The path can leave this square and come back into it through the new tile
    while end != -1 and end[0] == space:
        end = conn[tile[end[1]]]
    return end


# Uses the game's random generator, so a seed always replays the same game
class RandomAgent:
    def choose_start(self, game, spots):
        return game.rng.choice(spots)

    def choose_move(self, game, player):
        return game.rng.choice(legal_moves(player))


# Random, but never sends itself off the board when another move keeps it on
# (the official rule); if every move loses, it plays a random one
class SafeAgent:
    def choose_start(self, game, spots):
        return game.rng.choice(spots)

    def choose_move(self, game, player):
        moves = legal_moves(player)
        safe = [(i, r) for i, r in moves
                if end_if_placed(game.board, player, rotate(player.hand[i], r)) != -1]
        return game.rng.choice(safe or moves)


AGENTS = {"random": RandomAgent, "safe": SafeAgent}
