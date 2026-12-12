#Thoughts
#I think this list will just be an array. Can change to a dict if it gets confusing
    #I think it would be less complicated in code to make
    #Indexed like
        #0 1 2 3 4 5
        #6 7 8 9 etc.
#Make a list of 35 game board pieces
#Each piece has a length 8 array (Kinda like the tiles)
#The length 8 array represents the entry and exits
    #init has exits already there
    #Rest of them point at the next tile they share the exit with on the init
        #Prolly like a tuple [tile, position]
#Each time a time is place it replaces the tuples with tuples that they now tunnel to
    #If there is a loop, we can make the tile -2 and if -2 and a peice is there kill 
    #the program
        #Or just whatever i dont care
    #Exits are just -1? Can we even do an int and compare? idk

class Space:

    def __init__(self, index):
        self.index = index

        #This gives inside peices and most of outside
        self.edge = False
        self.position = 'm'
        self.placed_tile = False
        self.connection = [
            (index+6, 5),
            (index+6, 4),
            (index+1, 7),
            (index+1, 6),
            (index-6, 1),
            (index-6, 0),
            (index-1, 3),
            (index-1, 2),
        ]

        #Top row
        if index <= 5:
            self.edge = True
            self.position = 't'
            self.connection[4] = (-1)
            self.connection[5] = (-1)
        #Bottom row
        if index >= 30:
            self.edge = True
            self.position = 'b'
            self.connection[0] = (-1)
            self.connection[1] = (-1)
        #Left side
        if index%6 == 0:
            self.edge = True
            self.position = 'l'
            self.connection[6] = (-1)
            self.connection[7] = (-1)
        #Right side
        if (index+1)%6 == 0:
            self.edge = True
            self.position = 'r'
            self.connection[3] = (-1)
            self.connection[4] = (-1)

    
    #Should maybe return if the tile was updated at all
    def update_tunnels(self, new_connection):
        #We can probably not update every connection every time
        self.connection = new_connection

    def tile_placed(self):
        self.placed_tile = True

    def print_space(self):
        print(self.connection)

#Ok so you need to go on a chain 
class GameBoard:
    def __init__(self): 
        self.board = []

        for i in range(0, 36):
            self.board.append(Space(i))


    #We here need to add a tile to the gameboard and then update the connections and adjacent tiles
    def add_tile(self, space, tile):
        center_tile = self.board[space]
        center_tile.tile_placed()
        old_connections = center_tile.connection.copy()
        new_connections = [old_connections[exit] for exit in tile]

        for exit, target in enumerate(new_connections):
            if target == -1:
                continue

            neighbor_index, neighbor_enterance = target
            self.board[neighbor_index].connection[neighbor_enterance] = old_connections[exit]

        center_tile.update_tunnels(new_connections)

    def traverse(self, space, edge):
        space_edge_map = [(space, edge)]
        while(self.board[space].placed_tile == True):
            next = self.board[space].connection[edge]
            if(next == -1):
                return -1
            else:
                space = next[0]
                edge = next[1]
                if((space, edge) in space_edge_map):
                    exit("ERROR, ATTEMPTING TO TRAVERSE IN LOOP")
                

        return space, edge

    def print_board(self):
        for i in range(0, 36):
            print(f"Tile {i}:")
            self.board[i].print_space()

    def print_space(self, index):
        print(f"Tile {index}:")
        self.board[index].print_space()


        


