#This is an implimentation for the Tsuro game board, you can place tiles and move around it

#This class is each of the 36 spaces of the game board
class Space:


    def __init__(self, index):
        self.index = index

        #This gives inside peices and most of outside
        self.edge = False
        #Middle position, can be used later
        self.position = 'm'
        #This is whether or not a tile is in this place yet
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
            self.connection[2] = (-1)
            self.connection[3] = (-1)

    
    #Replace connection with new one
    def update_tunnels(self, new_connection):
        self.connection = new_connection

    #This switch should be flicked when a tile is placed
    def tile_placed(self):
        self.placed_tile = True

    def print_space(self):
        print(self.connection)

#Implimentation of the board. This is the forward facing class
class GameBoard:
    def __init__(self): 
        self.board = []
        for i in range(0, 36):
            self.board.append(Space(i))


    #We here need to add a tile to the gameboard and then update the connections
    #Parameters of space where tile is, 8 length array representing a tile
    def add_tile(self, space, tile):
        center_tile = self.board[space]
        center_tile.tile_placed()
        old_connections = center_tile.connection.copy()

        #Where you end up leaving this space through exit. If the path comes back
        #into this space, keep following it through the new tile.
        #None means the tile closed the path into a loop that touches no edge (nobody can be on it)
        def far_end(exit):
            target = old_connections[exit]
            for _ in range(8):
                if target == -1 or target[0] != space:
                    return target
                target = old_connections[tile[target[1]]]
            return None

        new_connections = [far_end(tile[enter]) for enter in range(8)]

        #Each tile path joins two far ends: point them at each other
        for enter in range(8):
            start, end = far_end(enter), new_connections[enter]
            if start not in (-1, None):
                self.board[start[0]].connection[start[1]] = end

        center_tile.update_tunnels(new_connections)

    #Take a tile and walk through placed tiles. 
    # Parameters of starting space and edge. 
    # Return end space and edge.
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
                    raise RuntimeError("Attempting to traverse in a loop")
                space_edge_map.append((space, edge))
                
        return space, edge

    def print_board(self):
        for i in range(0, 36):
            print(f"Tile {i}:")
            self.board[i].print_space()

    def print_space(self, index):
        print(f"Tile {index}:")
        self.board[index].print_space()


        


