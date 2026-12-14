# Strategies that choose moves. I think an agent is any class with these two methods:
#  in my opinion both are strong determinants of who wins
#  choose_start(game, spots) -> (space, port), one of the free edge spots
#  choose_move(game, player) -> (hand_index, rotation) for player's turn
# To add one, write the class and add it to AGENTS. Then use it by name:
#  uv run python -m tsuro.main --p1 <name>      uv run python server/server.py --bot <name>

import copy
import math

from tsuro.tiles import rotate
from tsuro.light_game import LightGame
from tsuro.heuristics import position_score

MAX_DEPTH = 1
MONTECARLOSIMULATIONS = 400

# Every move a player could make this turn: (hand_index, rotation)
def legal_moves(player):
    return [(i, r) for i in range(len(player.hand)) for r in range(4)]

#For making new game states a little more efficiently
def light_game_copy(game):
    new_board = copy.deepcopy(game.board)
    new_players = copy.deepcopy(game.players)
    return LightGame(new_board, game.turn, new_players)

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


class Expectimax:
    def choose_start(self, game, spots):
        return game.rng.choice(spots)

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
                        tile_result = position_score(game_with_tile.board, my_player_copy) - position_score(game_with_tile.board, playa)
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

class SafeAgent:
    def choose_start(self, game, spots):
        return game.rng.choice(spots)

    def choose_move(self, game, player):
        moves = legal_moves(player)
        safe = [(i, r) for i, r in moves
                if end_if_placed(game.board, player, rotate(player.hand[i], r)) != -1]
        return game.rng.choice(safe or moves)



# Looks one move ahead: plays the move that leaves it with the best position_score.
# Knocking the opponent out is best, going out itself is worst. Quick way to test heuristics
class HeuristicAgent:
    def choose_start(self, game, spots):
        return game.rng.choice(spots)

    def choose_move(self, game, player):
        seat = game.players.index(player)
        best, best_moves = None, []
        for i, r in legal_moves(player):
            trial = light_game_copy(game)
            trial.simulated_play(rotate(trial.players[seat].hand[i], r))
            trial.players[seat].hand.pop(i)
            me, others = trial.players[seat], [p for p in trial.players if p is not trial.players[seat]]
            if not me.alive:
                value = 0 if not any(p.alive for p in others) else -1
            elif not any(p.alive for p in others):
                value = 2
            else:
                value = position_score(trial.board, me)
            if best is None or value > best:
                best, best_moves = value, [(i, r)]
            elif value == best:
                best_moves.append((i, r))
        return game.rng.choice(best_moves)

class MonteCarloAgent:
    def choose_start(self, game, spots):
        return game.rng.choice(spots)
    
    def choose_move(self, game, player):
        #Collect list of all moves I can make
        #Get all tiles that arent in my hand
        tiles = copy.copy(game.bag.tiles)
        rng = game.rng
        for op in game.players:
            if op is not player and op.alive:
                tiles = tiles + list(op.hand)
            #Get length of tiles that could be drawn
        seen = set()
        moves = []
        sims = 0
        for i, tile in enumerate(player.hand):
            for rots in range(4):
                candidate = tuple(rotate(tile, rots))
                if candidate in seen:
                    continue
                seen.add(candidate)

                game_with_tile = light_game_copy(game)
                playa = game_with_tile.active()
                #tile = tile gotten by (i, rots)
                rotated_tile = rotate(tile, rots)
                game_with_tile.simulated_play(rotated_tile)
                playa.hand.pop(i)
                #Run each one once (Random moves after)
                new_tiles = copy.copy(tiles)
                #game, player, number of times simulated, score, child moves, move, tiles, #terminal
                moves.append([game_with_tile, playa, 0, 0, [], (i, rots), new_tiles, False])
                res = game_with_tile.result()
                if res is not None:
                    if res == "draw":
                        moves[-1][3] = 0.5
                        moves[-1][7] = True
                    elif res == playa:
                        return moves[-1][5]
                    else:
                        moves[-1][3] = 0
                        moves[-1][7] = True
                else:
                    rollout_player_index = game_with_tile.players.index(playa)
                    rollout_game = light_game_copy(game_with_tile)
                    rollout_player = rollout_game.players[rollout_player_index]
                    score = self.simulate(rollout_game, rollout_player, new_tiles.copy(), rng)
                    #Update scores after each one
                    moves[-1][2]+=1
                    moves[-1][3] +=score
                    sims+=1
        
        while(sims < MONTECARLOSIMULATIONS):
            #Select best node out of theose left
            index = self.select(moves, sims)
            if index is None:
                break
            moves[index], new_sims = self.choose_move_helper_op(moves[index], rng, sims)
            sims +=new_sims
        best_move = ((0,0), 0)
        for move in moves:
            if move[3] > best_move[1]:
                best_move = (move[5], move[3])
        return best_move[0]

    def choose_move_helper_nice(self, move, rng, sims):
        player = move[1]
        game = move[0]
        tiles = move[6]
        new_sims = 0
        res = game.result()
        if res is not None:
            move[7] = True
            move[3] = 0.5 if res == "draw" else int(res == player)
            return move, new_sims
        if not move[4]:
            seen = set()
            for i, tile in enumerate(player.hand):
                for rots in range(4):
                    rotated_tile = rotate(tile, rots)
                    candidate = tuple(rotated_tile)
                    if candidate in seen:
                        continue
                    seen.add(candidate)

                    game_with_tile = light_game_copy(game)
                    playa = game_with_tile.active()
                    #tile = tile gotten by (i, rots)
                    game_with_tile.simulated_play(rotated_tile)
                    playa.hand.pop(i)
                    #Run each one once (Random moves after)
                    new_tiles = copy.copy(tiles)
                    #game, player, number of times simulated, score, child moves, move, tiles, #terminal
                    move[4].append([game_with_tile, playa, 0, 0, [], (i, rots), new_tiles, False])
                    res = game_with_tile.result()
                    if res is not None:
                        move[4][-1][2] += 1
                        new_sims += 1
                        if res == "draw":
                            move[4][-1][3] = 0.5
                            move[4][-1][7] = True
                        elif res == playa:
                            move[7] = True
                            move[3] = 1
                            move[4][-1][7] = True
                            move[4][-1][3] = 1
                            move[2] += new_sims

                            return move, new_sims
                        else:
                            move[4][-1][3] = 0
                            move[4][-1][7] = True
                    else:
                        rollout_player_index = game_with_tile.players.index(playa)
                        rollout_game = light_game_copy(game_with_tile)
                        rollout_player = rollout_game.players[rollout_player_index]
                        score = self.simulate(rollout_game, rollout_player, new_tiles.copy(), rng)
                        #Update scores after each one
                        move[4][-1][2]+=1
                        move[4][-1][3] +=score
                        new_sims+=1
            move_score = 0
            for next_move in move[4]:
                if next_move[7] and next_move[3] == 0:
                    move[3] = 0
                    move[7] = True
                    break
                move_score = move_score+next_move[3]
            move[3] = move[3] + move_score
            move[2] = move[2] + new_sims
            return move, new_sims
        return       

    #Run every child of that selected node and update parent with the stats
    def choose_move_helper_op(self, move, rng, sims):
        #If we need to explore every opponent move
        player = move[1]
        game = move[0]
        tiles = move[6]
        new_sims = 0
        if not move[4]:
            seen = set()
            #Go through all children nodes
            for tile in tiles:
                for rots in range(4):
                    candidate = tuple(rotate(tile, rots))
                    if candidate in seen:
                        continue
                    seen.add(candidate)

                    my_player_index = game.players.index(player)
                    game_with_tile = light_game_copy(game)
                    my_player_copy = game_with_tile.players[my_player_index]
                    game_with_tile.simulated_play(rotate(tile, rots))
                    new_tiles = copy.copy(tiles)
                    new_tiles.remove(tile)

                    res = game_with_tile.result()
                    score = 0
                    terminal = False
                    if res is not None:
                        if res == "draw":
                            score = 0.5
                            terminal = True
                        elif res == my_player_copy:
                            score = 1
                            terminal = True
                        else:
                            score = 0
                            terminal = True
                    else:
                        if(len(new_tiles) > 3):
                            rand_tile = rng.choice(new_tiles)
                            new_tiles.remove(rand_tile)
                            my_player_copy.hand.append(rand_tile)
                        rand_tile = rng.choice(my_player_copy.hand)
                        rand_rotation = rng.randint(0,3)
                        game_with_tile.simulated_play(rotate(rand_tile, rand_rotation))
                        my_player_copy.hand.remove(rand_tile)
                        res = game_with_tile.result()
                        if res is not None:
                            if res == "draw":
                                score = 0.5
                            elif res == my_player_copy:
                                score = 1
                            else:
                                score = 0
                            terminal = True
                        else:
                            rollout_game = light_game_copy(game_with_tile)
                            rollout_player = rollout_game.players[my_player_index]
                            score = self.simulate(rollout_game, rollout_player, new_tiles.copy(), rng)
                    
                    move[4].append([game_with_tile, my_player_copy, 1, score, [], candidate, new_tiles, terminal]) 
                    new_sims+=1

            move_score = 0
            for next_move in move[4]:
                if next_move[7] and next_move[3] == 0:
                    move[3] = 0
                    move[7] = True
                    break
                move_score = move_score+next_move[3]
            move[3] = move[3] + move_score
            move[2] = move[2] + new_sims
            return move, new_sims

        else:
            index = self.select(move[4], sims)
            if index is None:
                move[7] = True
                return move, 0
            move[4][index], new_sims = self.choose_move_helper_nice(move[4][index], rng, sims)
            move_score = 0
            for next_move in move[4][index][4]:
                if next_move[7] and next_move[3] == 1:
                    move[4][index][3] = 1
                    move[4][index][7] = True
                    break
                move_score = move_score+next_move[3]
            move[4][index][3] = move[4][index][3] + move_score
            move[4][index][2] = move[4][index][2] + new_sims
            move[3] = move[3] + move_score
            move[2] = move[2] + new_sims
            return move, new_sims

        
        #Should return score given to that game for the given player /1
    
    def simulate(self, game, player, tiles, rng):
        res = game.result()
        if res is not None:
            if res == "draw":
                return 0.5
            if res == player:
                return 1
            else:
                return 0
        if(len(tiles) > 3):
            rand_tile = rng.choice(tiles)
            tiles.remove(rand_tile)
            player.hand.append(rand_tile)
        if not tiles:
            return 0.5
        rand_tile = rng.choice(tiles)
        tiles.remove(rand_tile)
        rand_rotation = rng.randint(0,3)
        rand_tile = rotate(rand_tile, rand_rotation)
        game.simulated_play(rand_tile)
        res = game.result()
        if res is not None:
            if res == "draw":
                return 0.5
            if res == player:
                return 1
            else:
                return 0
        rand_tile = rng.choice(player.hand)
        rand_rotation = rng.randint(0,3)
        game.simulated_play(rotate(rand_tile, rand_rotation))
        player.hand.remove(rand_tile)
        return self.simulate(game, player, tiles, rng)

    def select(self, moves, sims):
        if sims == 0:
            sims = 0.0000000001
        log_all = 2*math.log(sims)
        #i, score
        max_score = (-1,0)
        for i in range(len(moves)):
            if(moves[i][7] == True):
                continue
            #Choose node is mean value + sqrt(2ln(allnode simulation#)/simulation of this node)
            score = moves[i][3]/moves[i][2] + math.sqrt(log_all/moves[i][2])
            if(score > max_score[1]):
                max_score = (i, score)
        if(max_score[0] == -1):
            return None
        return max_score[0]

    def evil_select(self, moves, sim):
        return 1-self.select(moves, sim)  





AGENTS = {"random": RandomAgent, "expectimax": Expectimax, "expectidepth": Expectidepth, "safe": SafeAgent,
          "heuristic": HeuristicAgent, "montecarlo": MonteCarloAgent}
