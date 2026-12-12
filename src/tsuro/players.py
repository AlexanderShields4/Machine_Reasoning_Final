#Player tracking
#A player sits on the outside of a space, at one of its ports, waiting to enter it.
#When a tile is placed on the player's space, they ride the path to its end
#If the path ends at an exit (-1) the player is out

from tsuro.tiles import rotate

EXIT = -1
HAND_SIZE = 3


class Player:

    def __init__(self, name, space, port):
        self.name = name
        self.position = (space, port)
        self.alive = True
        #Tiles this player is holding (up to HAND_SIZE)
        self.hand = []

    #Take a tile from the bag if there is one left
    def draw(self, bag):
        tile = bag.draw()
        if tile is not None:
            self.hand.append(tile)

    #Ask the board where this player's path ends and move them there
    #board.traverse(space, port) returns the (space, port) they end up facing, or EXIT
    def move(self, board):
        if not self.alive:
            return
        end = board.traverse(*self.position)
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


#Start of the game: every player draws HAND_SIZE tiles
def deal(players, bag):
    for _ in range(HAND_SIZE):
        for player in players:
            player.draw(bag)


#One turn: the active player picks a tile from their hand (by index) and a rotation (0-3),
#places it on the space in front of them, then moves
#The other player only moves if their marker faces that same space
#Collisions need no special case: two paths that meet run back along each
#other's trails to the edge, so both players hit EXIT and it's a draw
#Afterwards the active player draws a new tile, so they hold 3 again (if they're still in)
def take_turn(board, players, active, hand_index, rotation, bag):
    tile = rotate(active.hand.pop(hand_index), rotation)
    space = space_in_front(active)
    board.add_tile(space, tile)
    active.move(board)
    for player in players:
        if player is not active and player.alive and space_in_front(player) == space:
            player.move(board)
    if active.alive:
        active.draw(bag)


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
