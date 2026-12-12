# Strategies that choose moves. I think an agent is any class with these two methods:
#  in my opinion both are strong determinants of who wins
#  choose_start(game, spots) -> (space, port), one of the free edge spots
#  choose_move(game, player) -> (hand_index, rotation) for player's turn
# To add one, write the class and add it to AGENTS. Then use it by name:
#  uv run python -m tsuro.main --p1 <name>      uv run python server/server.py --bot <name>

import copy

from tsuro.tiles import all_configs, rotate

# Every move a player could make this turn: (hand_index, rotation)
def legal_moves(player):
    return [(i, r) for i in range(len(player.hand)) for r in range(4)]


# Uses the game's random generator, so a seed always replays the same game
class RandomAgent:
    def choose_start(self, game, spots):
        return game.rng.choice(spots)

    def choose_move(self, game, player):
        return game.rng.choice(legal_moves(player))


class Expectimax:
    def choose_start(self, game, spots):
        return game.rng.choice(spots)

    #JAMES REMEMBER get rid of the worst two probabilities for opponent because they wont pick that tile
    def choose_move(self, game, player):
        highest_success = (-1, (0,0))
        for i, tile in enumerate(player.hand):
            seen = set()
            for rots in range(4):
                candidate = tuple(rotate(tile, rots))
                if candidate in seen:
                    continue
                seen.add(candidate)
                game_with_tile = copy.deepcopy(game)
                playa = game_with_tile.active()
                game_with_tile.play(i, rots)
                success = self.choose_move_helper(game_with_tile, playa)
                if success == 1:
                    return (i, rots)
                if success > highest_success[0]:
                    highest_success = (success, (i, rots))

        return highest_success[1]

    #Just doing looking one ahead to see if it dies
    def choose_move_helper(self, game, player):
        res = game.result()
        if res is not None:
            if res == "draw":
                return 0
            if res == player:
                return 1
            else:
                return -1
        #This is assuming that the opponent has the worst possible tiles for us
        tile_bag = game.bag
        tiles = tile_bag.tiles
        for op in game.players:
            if op != player:
                tiles = tiles + op.hand

        worst_move = 1
        for tile in tiles:
            seen = set()
            for rots in range(4):
                candidate = tuple(rotate(tile, rots))
                if candidate in seen:
                    continue
                seen.add(candidate)
                my_player_index = game.players.index(player)
                game_with_tile = copy.deepcopy(game)
                playa = game_with_tile.active()
                my_player_copy = game_with_tile.players[my_player_index]
                game_with_tile.simulated_play(rotate(tile, rots))
                res = game_with_tile.result()
                tile_result = 0
                if res is not None:
                    if res == playa:
                        return -1
                    elif res == my_player_copy:
                        tile_result = 1
                    else:
                        tile_result = 0
                if tile_result < worst_move:
                    worst_move = tile_result
                
        return worst_move
    


AGENTS = {"random": RandomAgent, "expectimax": Expectimax}
