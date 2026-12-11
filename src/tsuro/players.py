#Player tracking
#A player sits on the outside of a space, at one of its ports, waiting to enter it.
#When a tile is placed on the player's space, they ride the path to its end
#If the path ends at an exit (-1) the player is out

EXIT = -1


class Player:

    def __init__(self, name, space, port):
        self.name = name
        self.position = (space, port)
        self.alive = True

    #Ask the board where this player's path ends and move them there
    #Relies on board.path_end(space, port) -> (space, port) or EXIT
        #Needs to be written in board.py using the tunnel connections
    def move(self, board):
        if not self.alive:
            return
        end = board.path_end(*self.position)
        if end == EXIT:
            self.alive = False
        else:
            self.position = end


#All (space, port) spots on the outside of a fresh board, where players can start
def start_spots(board):
    return [
        (space.index, port)
        for space in board.board
        for port in range(8)
        if space.connection[port] == EXIT
    ]


#The only space a player can place a tile on: the empty one their marker faces
def space_in_front(player):
    return player.position[0]


#the active player places a tile on the space in front of them, then moves
#The other player only moves if their marker faces that same space
#Collisions need no special case: two paths that meet run back along each
#other's trails to the edge, so both players hit EXIT and it's a draw
def take_turn(board, players, active, tile):
    space = space_in_front(active)
    board.add_tile(space, tile)
    active.move(board)
    for player in players:
        if player is not active and player.alive and space_in_front(player) == space:
            player.move(board)


def alive_players(players):
    return [p for p in players if p.alive]


#Only 2 players, so da game ends as soon as anyone is out
def game_result(players):
    alive = alive_players(players)
    if len(alive) == len(players):
        return None
    if len(alive) == 1:
        return alive[0]
    return "draw"
