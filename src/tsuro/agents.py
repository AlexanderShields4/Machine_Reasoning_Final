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
MONTECARLOSIMULATIONS = 2000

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

class MonteCarloNode:
    def __init__(self, game, player, move, tiles, friendly):
        self.game = game
        self.player = player
        self.move = move
        self.tiles = tiles
        self.children = []
        self.visits = 0
        self.value = 0
        self.terminal = False
        self.friendly= friendly

class MonteCarloAgent:
    def choose_start(self, game, spots):
            return game.rng.choice(spots)
        
    def choose_move(self, game, player):
        tiles = copy.copy(game.bag.tiles)
        rng = game.rng
        for op in game.players:
            if op is not player and op.alive:
                tiles = tiles + list(op.hand)

        seen = set()
        sims = 0
        monte_nodes = []
        for i, tile in enumerate(player.hand):
            for rots in range(4):
                candidate = tuple(rotate(tile, rots))
                if candidate in seen:
                    continue
                seen.add(candidate)

                rotated_tile = rotate(tile, rots)
                game_with_tile, playa = self.place_and_copy(game, rotated_tile, i)

                new_tiles = copy.copy(tiles)
                monte_nodes.append(MonteCarloNode(game_with_tile, playa, (i, rots), new_tiles, True))
                res = game_with_tile.result()
                if res is not None:
                    if res == "draw":
                        monte_nodes[-1].value = 0.5
                        monte_nodes[-1].visits+=1
                        monte_nodes[-1].terminal = True
                        sims+=1
                    elif res == playa:
                        return monte_nodes[-1].move
                    else:
                        monte_nodes[-1].value = 0
                        monte_nodes[-1].visits+=1
                        monte_nodes[-1].terminal = True
                        sims+=1

                else:
                    rollout_player_index = game_with_tile.players.index(playa)
                    rollout_game = light_game_copy(game_with_tile)
                    rollout_player = rollout_game.players[rollout_player_index]
                    score = self.simulate(rollout_game, rollout_player, new_tiles.copy(), rng)
                    #Update scores after each one
                    monte_nodes[-1].visits+=1
                    monte_nodes[-1].value +=score
                    sims+=1

        while sims < MONTECARLOSIMULATIONS:
            #Select best node out of theose left
            index = self.select(monte_nodes, sims)
            if index is None:
                break
            up_val, new_sims = self.iterate_nodes(monte_nodes[index], rng, sims)
            monte_nodes[index].value+=up_val
            sims +=new_sims
            monte_nodes[index].visits+=new_sims


        #Make final decicion based on all nodes
        max_val = ((0,0), 0)
        for node in monte_nodes:
            avg = node.value/node.visits
            if (avg) > max_val[1]:
                max_val = (node.move, avg)
        return max_val[0]

    def iterate_nodes(self, parent, rng, sims):
        #These are mean nodes
        tiles = parent.tiles
        game = parent.game
        new_sims = 0
        if not parent.children:
            if(parent.friendly):
                #Go through every possible mean tile that could be placed
                seen = set()
                for tile in tiles:
                    for rots in range(4):
                        candidate = tuple(rotate(tile, rots))
                        if candidate in seen:
                            continue
                        seen.add(candidate)

                        rotated_tile = rotate(tile, rots)
                        game_with_tile, playa = self.future_place(game, parent.player, rotated_tile)
                        
                        new_tiles = copy.copy(tiles)
                        new_tiles.remove(tile)
                        parent.children.append(MonteCarloNode(game_with_tile, playa, (tile, rots), new_tiles, False))
                        res = game_with_tile.result()
                        if res is not None:
                            if res == "draw":
                                parent.children[-1].value = 0.5
                                parent.children[-1].visits+=1
                                parent.children[-1].terminal = True
                            elif res == playa:
                                parent.children[-1].value = 1
                                parent.children[-1].visits+=1
                                parent.children[-1].terminal = True
                            else:
                                parent.children[-1].value = 0
                                parent.children[-1].visits+=1
                                parent.children[-1].terminal = True
                        else:
                            rollout_player_index = game_with_tile.players.index(playa)
                            rollout_game = light_game_copy(game_with_tile)
                            rollout_player = rollout_game.players[rollout_player_index]
                            score = self.opposition_simulate(rollout_game, rollout_player, new_tiles.copy(), rng)
                            #Update scores after each one
                            parent.children[-1].visits+=1
                            parent.children[-1].value +=score
                        new_sims += 1
                child_total = 0
                for child in parent.children:
                    child_total+=child.value
                return child_total, new_sims
            else:
                seen = set()
                tiles = parent.player.hand + tiles

                for tile in tiles:
                    for rots in range(4):
                        candidate = tuple(rotate(tile, rots))
                        if candidate in seen:
                            continue
                        seen.add(candidate)  

                        rotated_tile = rotate(tile, rots)
                        game_with_tile, playa = self.future_place(game, parent.player, rotated_tile)
                        new_tiles = copy.copy(tiles)
                        new_tiles.remove(tile)
                        parent.children.append(MonteCarloNode(game_with_tile, playa, (tile, rots), new_tiles, True))
                        res = game_with_tile.result()
                        if res is not None:
                            if res == "draw":
                                parent.children[-1].value = 0.5
                                parent.children[-1].visits+=1
                                parent.children[-1].terminal = True
                            elif res == playa:
                                parent.children[-1].value = 1
                                parent.children[-1].visits+=1
                                parent.children[-1].terminal = True
                            else:
                                parent.children[-1].value = 0
                                parent.children[-1].visits+=1
                                parent.children[-1].terminal = True       
                        else:
                            rollout_player_index = game_with_tile.players.index(playa)
                            rollout_game = light_game_copy(game_with_tile)
                            rollout_player = rollout_game.players[rollout_player_index]
                            score = self.simulate(rollout_game, rollout_player, new_tiles.copy(), rng)
                            #Update scores after each one
                            parent.children[-1].visits+=1
                            parent.children[-1].value +=score
                        new_sims += 1
                child_total = 0
                for child in parent.children:
                    child_total+=child.value
                return child_total, new_sims
        else:
            children = parent.children
            index = self.select(children, sims)
            if index is None:
                parent.terminal = True
                return 0, 0
            selected_child = children[index]
            up_val, new_sims = self.iterate_nodes(children[index], rng, sims)
            move_score = 0
            selected_child.value+=up_val
            selected_child.visits += new_sims
            return up_val, new_sims




    
    def place_and_copy(self, game, tile, i):
        game_with_tile = light_game_copy(game)
        playa = game_with_tile.active()
        game_with_tile.simulated_play(tile)
        playa.hand.pop(i)

        return game_with_tile, playa

    def future_place(self, game, player, tile):
        my_player_index = game.players.index(player)
        game_with_tile = light_game_copy(game)
        playa = game_with_tile.players[my_player_index]
        game_with_tile.simulated_play(tile)

        return game_with_tile, playa
    
    def simulate(self, game, player, tiles, rng):
        done = None
        while done is None:
            done = self.sim_enemy(game, player, tiles, rng)
            if done is not None:
                return done
            
            done = self.sim_player(game, player, tiles, rng)

        return done

    def opposition_simulate(self, game, player, tiles, rng):
        done = None
        while done is None:
            done = self.sim_player(game, player, tiles, rng)
            if done is not None:
                return done
            
            done = self.sim_enemy(game, player, tiles, rng)

        return done

    def sim_enemy(self, game, player, tiles, rng):
        res = game.result()
        if res is not None:
            if res == "draw":
                return 0.5
            if res == player:
                return 1
            else:
                return 0
        if not tiles:
            return 0.5
        rand_tile = rng.choice(tiles)
        tiles.remove(rand_tile)
        rand_rotation = rng.randint(0,3)
        rand_tile = rotate(rand_tile, rand_rotation)
        game.simulated_play(rand_tile)

        return None

    def sim_player(self, game, player, tiles, rng):
        res = game.result()
        if res is not None:
            if res == "draw":
                return 0.5
            if res == player:
                return 1
            else:
                return 0
        if(len(tiles) > 3):
            while(len(player.hand) < 3):
                rand_tile = rng.choice(tiles)
                tiles.remove(rand_tile)
                player.hand.append(rand_tile)
        rand_tile = rng.choice(player.hand)
        rand_rotation = rng.randint(0,3)
        game.simulated_play(rotate(rand_tile, rand_rotation))
        player.hand.remove(rand_tile)

        return None

    def select(self, nodes, sims):
        log_all = 2*math.log(sims)
        max_score = (-1,0)
        for i in range(len(nodes)):
            node = nodes[i]
            if(node.terminal == True):
                continue
            #Choose node is mean value + sqrt(2ln(allnode simulation#)/simulation of this node)
            avg = node.value/node.visits
            if(avg > 1):
                exit("WEEEWOOOBIG ISSUE")
            if (node.friendly):
                score = avg + math.sqrt(log_all/node.visits)
            else:
                score = 1-avg + math.sqrt(log_all/node.visits)
            if(score > max_score[1]):
                max_score = (i, score)
        if(max_score[0] == -1):
            return None
        return max_score[0]

    
    
AGENTS = {"random": RandomAgent, "expectimax": Expectimax, "expectidepth": Expectidepth, "safe": SafeAgent,
          "heuristic": HeuristicAgent, "montecarlo": MonteCarloAgent}
