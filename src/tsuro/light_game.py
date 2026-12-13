
#This class is for storing board, players and hand for iterative algorithms
from tsuro.players import HAND_SIZE, Player, game_result, space_in_front

class LightGame:

    def __init__(self, board, turn, players):
        self.board = board
        self.players = players
        self.turn = turn


    def active(self):
        return self.players[self.turn % 2]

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