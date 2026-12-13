# Strategies that choose moves. I think an agent is any class with these two methods:
#  in my opinion both are strong determinants of who wins
#  choose_start(game, spots) -> (space, port), one of the free edge spots
#  choose_move(game, player) -> (hand_index, rotation) for player's turn
# To add one, write the class and add it to AGENTS. Then use it by name:
#  uv run python -m tsuro.main --p1 <name>      uv run python server/server.py --bot <name>

import copy

from tsuro.tiles import rotate
from tsuro.light_game import LightGame

MAX_DEPTH = 1

# Every move a player could make this turn: (hand_index, rotation)
def legal_moves(player):
    return [(i, r) for i in range(len(player.hand)) for r in range(4)]

#For making new game states a little more efficiently
def light_game_copy(game):
    new_board = copy.deepcopy(game.board)
    new_players = copy.deepcopy(game.players)
    return LightGame(new_board, game.turn, new_players)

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
        #Get all tiles that arent in my hand
        tiles = copy.copy(game.bag.tiles)
        for op in game.players:
            if op is not player and op.alive:
                tiles = tiles + list(op.hand)
        #Get length of tiles that could be drawn
        og_tiles_len = len(tiles)
        for i, tile in enumerate(player.hand):
            seen = set()
            for rots in range(4):
                candidate = tuple(rotate(tile, rots))
                if candidate in seen:
                    continue
                seen.add(candidate)
                game_with_tile = light_game_copy(game)
                playa = game_with_tile.active()
                my_player_index = game_with_tile.players.index(playa)
                #tile = tile gotten by (i, rots)
                rotated_tile = rotate(tile, rots)
                game_with_tile.simulated_play(rotated_tile)
                playa.hand.pop(i)
                
                if og_tiles_len == 0:
                    success = self.choose_move_helper(game_with_tile, playa, tiles)
                else:
                    success = 0
                    for j in range(len(tiles)):
                        #Deep copy of this every time seems hmmmm
                        drawn_game = light_game_copy(game_with_tile)
                        drawn_player = drawn_game.players[my_player_index]
                        new_tiles = copy.copy(tiles)
                        #Add drawn tile to hand
                        drawn_player.hand.append(tiles[j])
                        #remove it from copy of unkown tiles
                        new_tiles.pop(j)
                        pre_success = self.choose_move_helper(drawn_game, drawn_player, new_tiles)
                        success += pre_success/og_tiles_len
                if success == 1:
                    return (i, rots)
                if success > highest_success[0]:
                    highest_success = (success, (i, rots))

        return highest_success[1]

    #Just doing looking one ahead to see if it dies
    def choose_move_helper(self, game, player, tiles):
        res = game.result()
        if res is not None:
            if res == "draw":
                return 0
            if res == player:
                return 1
            else:
                return -1
        #This is assuming that the opponent has the worst possible tiles for us

        worst_move = 1
        if len(tiles) == 0:
            return 0
        for tile in tiles:
            seen = set()
            for rots in range(4):
                candidate = tuple(rotate(tile, rots))
                if candidate in seen:
                    continue
                seen.add(candidate)
                my_player_index = game.players.index(player)
                game_with_tile = light_game_copy(game)
                playa = game_with_tile.active()
                my_player_copy = game_with_tile.players[my_player_index]
                game_with_tile.simulated_play(rotate(tile, rots))
                res = game_with_tile.result()
                tile_result = 0
                if res is not None:
                    if res == playa:
                        return -0.99
                    elif res == my_player_copy:
                        tile_result = 0.99
                    else:
                        tile_result = 0
                else:
                        #Here is where we iterate baby
                    max_succ = -1

                    #Tiles copy and remove the tile just played
                    copy_tiles = copy.copy(tiles)
                    copy_tiles.remove(tile)
                        
                    og_tiles_len = len(copy_tiles)
                    #For each tile in my hand
                    for i in range(len(my_player_copy.hand)):
                        new_seen = set()
                    #For each rotation
                        for rots in range(4):
                            my_tile = my_player_copy.hand[i]

                            
                            candidate = tuple(rotate(my_tile, rots))
                            if candidate in new_seen:
                                continue
                            new_seen.add(candidate)
                            game_for_my_place = light_game_copy(game_with_tile)
                            my_player = game_for_my_place.active()
                            my_player_index = game_for_my_place.players.index(my_player)
                            #tile = tile gotten by (i, rots)
                            rotated_tile = rotate(my_tile, rots)
                            game_for_my_place.simulated_play(rotated_tile)
                            my_player.hand.pop(i)
                                            
                            if og_tiles_len == 0:
                                success = self.choose_move_helper(game_for_my_place, my_player, copy_tiles)
                            else:
                                success = 0
                                for j in range(len(copy_tiles)):
                                    #Deep copy of this every time seems hmmmm
                                    drawn_game = light_game_copy(game_for_my_place)
                                    drawn_player = drawn_game.players[my_player_index]
                                    new_tiles = copy.copy(copy_tiles)
                                    #Add drawn tile to hand
                                    drawn_player.hand.append(copy_tiles[j])
                                    #remove it from copy of unkown tiles
                                    new_tiles.pop(j)
                                    pre_success = self.choose_move_helper(drawn_game, drawn_player, new_tiles)
                                    success += pre_success/og_tiles_len
                                if success == 1:
                                    print(f"player {my_player_index} should win now")
                                    return 1

                                if max_succ < success:
                                    max_succ = success
                    tile_result = max_succ
                if tile_result < worst_move:
                    worst_move = tile_result
                
        return worst_move
    
class Expectidepth:
    def choose_start(self, game, spots):
        return game.rng.choice(spots)

    #JAMES REMEMBER get rid of the worst two probabilities for opponent because they wont pick that tile
    def choose_move(self, game, player):
        highest_success = (-1, (0,0))
        #Get all tiles that arent in my hand
        tiles = copy.copy(game.bag.tiles)
        for op in game.players:
            if op is not player and op.alive:
                tiles = tiles + list(op.hand)
        #Get length of tiles that could be drawn
        og_tiles_len = len(tiles)
        for i, tile in enumerate(player.hand):
            seen = set()
            for rots in range(4):
                candidate = tuple(rotate(tile, rots))
                if candidate in seen:
                    continue
                seen.add(candidate)
                game_with_tile = light_game_copy(game)
                playa = game_with_tile.active()
                my_player_index = game_with_tile.players.index(playa)
                #tile = tile gotten by (i, rots)
                rotated_tile = rotate(tile, rots)
                game_with_tile.simulated_play(rotated_tile)
                playa.hand.pop(i)
                
                if og_tiles_len == 0:
                    success = self.choose_move_helper(game_with_tile, playa, tiles, depth=1)
                else:
                    success = 0
                    remaining = og_tiles_len
                    for j in range(len(tiles)):
                        #Deep copy of this every time seems hmmmm
                        drawn_game = light_game_copy(game_with_tile)
                        drawn_player = drawn_game.players[my_player_index]
                        new_tiles = copy.copy(tiles)
                        #Add drawn tile to hand
                        drawn_player.hand.append(tiles[j])
                        #remove it from copy of unkown tiles
                        new_tiles.pop(j)
                        pre_success = self.choose_move_helper(drawn_game, drawn_player, new_tiles, depth=1)
                        success += pre_success/og_tiles_len
                        remaining-=1
                        if success + remaining / og_tiles_len <= highest_success[0]:
                            break
                if success == 1:
                    return (i, rots)
                if success > highest_success[0]:
                    highest_success = (success, (i, rots))

        return highest_success[1]

    #Just doing looking one ahead to see if it dies
    def choose_move_helper(self, game, player, tiles, depth):
        res = game.result()
        if res is not None:
            if res == "draw":
                return 0
            if res == player:
                return 1
            else:
                return -1
        #This is assuming that the opponent has the worst possible tiles for us

        worst_move = 1
        if len(tiles) == 0:
            return 0
        for tile in tiles:
            seen = set()
            for rots in range(4):
                candidate = tuple(rotate(tile, rots))
                if candidate in seen:
                    continue
                seen.add(candidate)
                my_player_index = game.players.index(player)
                game_with_tile = light_game_copy(game)
                playa = game_with_tile.active()
                my_player_copy = game_with_tile.players[my_player_index]
                game_with_tile.simulated_play(rotate(tile, rots))
                res = game_with_tile.result()
                tile_result = 0
                if res is not None:
                    if res == playa:
                        return -0.99
                    elif res == my_player_copy:
                        tile_result = 0.99
                    else:
                        tile_result = 0
                else:
                    #Here is where we iterate baby
                    if depth >= MAX_DEPTH:
                        tile_result = 0
                    else:
                        
                        max_succ = -1

                        #Tiles copy and remove the tile just played
                        copy_tiles = copy.copy(tiles)
                        copy_tiles.remove(tile)
                            
                        og_tiles_len = len(copy_tiles)
                        #For each tile in my hand
                        for i in range(len(my_player_copy.hand)):
                            new_seen = set()
                        #For each rotation
                            for rots in range(4):
                                my_tile = my_player_copy.hand[i]

                                
                                candidate = tuple(rotate(my_tile, rots))
                                if candidate in new_seen:
                                    continue
                                new_seen.add(candidate)
                                game_for_my_place = light_game_copy(game_with_tile)
                                my_player = game_for_my_place.active()
                                my_player_index = game_for_my_place.players.index(my_player)
                                #tile = tile gotten by (i, rots)
                                rotated_tile = rotate(my_tile, rots)
                                game_for_my_place.simulated_play(rotated_tile)
                                my_player.hand.pop(i)
                                                
                                if og_tiles_len == 0:
                                    success = self.choose_move_helper(game_for_my_place, my_player, copy_tiles, depth+1)
                                else:
                                    success = 0
                                    remaining = og_tiles_len
                                    for j in range(len(copy_tiles)):
                                        #Deep copy of this every time seems hmmmm
                                        drawn_game = light_game_copy(game_for_my_place)
                                        drawn_player = drawn_game.players[my_player_index]
                                        new_tiles = copy.copy(copy_tiles)
                                        #Add drawn tile to hand
                                        drawn_player.hand.append(copy_tiles[j])
                                        #remove it from copy of unkown tiles
                                        new_tiles.pop(j)
                                        pre_success = self.choose_move_helper(drawn_game, drawn_player, new_tiles, depth+1)
                                        success += pre_success/og_tiles_len
                                        remaining-=1
                                        if success + remaining / og_tiles_len <= max_succ:
                                            break


                                    if max_succ < success:
                                        max_succ = success
                                        if max_succ >= .99:
                                            break
                        tile_result = max_succ
                        if tile_result <= -.99:
                            break
                if tile_result < worst_move:
                    worst_move = tile_result
                
        return worst_move
    


AGENTS = {"random": RandomAgent, "expectimax": Expectimax, "expectidepth": Expectidepth}
