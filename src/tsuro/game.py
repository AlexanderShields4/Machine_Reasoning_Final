#One game of Tsuro between two players. Used by main.py and server.py
#Keeps a record of every move in the viewer's game-file format (see viewer/README.md),
#so any game can be saved and replayed in the viewer

import json
import random

from tsuro.board import GameBoard
from tsuro.players import HAND_SIZE, Player, game_result, start_spots, take_turn, space_in_front
from tsuro.tiles import TileBag, load_tiles

#Tile ids are line order in tileArray.txt, same as the viewer
ALL_TILES = load_tiles()


class Game:

    def __init__(self, seed=None, agents=("random", "random")):
        self.rng = random.Random(seed)
        self.board = GameBoard()
        self.bag = TileBag(seed=seed)
        #Deal before anyone picks a start spot, so players see their tiles first (as in the rules)
        #Same order as deal(): one tile each, three times
        self.hands = [[], []]
        for _ in range(HAND_SIZE):
            for hand in self.hands:
                hand.append(self.bag.draw())
        self.agents = agents
        self.players = []
        self.turn = 0
        self.record = {
            "version": 1,
            "players": [
                {"id": f"p{i + 1}", "name": f"Player {i + 1}", "agent": agent}
                for i, agent in enumerate(agents)
            ],
            "start": [],
            "moves": [],
        }

    #Edge spots nobody has started on yet
    def free_start_spots(self):
        taken = [p.position for p in self.players]
        return [spot for spot in start_spots(self.board) if spot not in taken]

    #Put the next player's marker on an edge spot; they pick up the hand dealt to them
    def add_player(self, space, port):
        if (space, port) not in self.free_start_spots():
            raise ValueError(f"({space}, {port}) is not a free spot on the edge of the board")
        index = len(self.players)
        player = Player(f"Player {index + 1}", space, port)
        player.hand = self.hands[index]
        self.players.append(player)
        self.record["start"].append({"player": f"p{index + 1}", "space": space, "port": port})

    #Whose turn it is
    def active(self):
        return self.players[self.turn % 2]

    #None while playing, the winning Player, or "draw"
    def result(self):
        if len(self.players) < 2:
            return None
        outcome = game_result(self.players)
        if outcome is not None:
            return outcome
        #Every tile has been played and both players are still in: they share the win
        if not self.active().hand:
            return "draw"
        return None

    #The active player plays a tile from their hand at a rotation (0-3)
    def play(self, hand_index, rotation):
        if self.result() is not None:
            raise ValueError("The game is over")
        active = self.active()
        #The tiles they chose from, so the viewer can show each decision
        hand = [ALL_TILES.index(t) for t in active.hand]
        take_turn(self.board, self.players, active, hand_index, rotation, self.bag)
        self.record["moves"].append({"player": f"p{self.turn % 2 + 1}", "tile": hand[hand_index],
                                     "rotation": rotation, "hand": hand})
        self.turn += 1

    def simulated_play(self, tile):
        if self.result() is not None:
            raise ValueError("The game is over")
        active = self.active()
        space = space_in_front(active)
        self.board.add_tile(space, tile)
        active.move(self.board)
        for player in self.players:
            if player is not active and player.alive and space_in_front(player) == space:
                player.move(self.board)
        self.turn += 1

    def save(self, path):
        with open(path, "w") as f:
            json.dump(self.record, f, indent=1)
