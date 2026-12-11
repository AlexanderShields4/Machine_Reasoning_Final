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

    #Input a tile and self.connections[i] becomes self.connection(tile[i])
    def tile_placed(self, tile):
        new_connection = [0]*8
        for i in range(len(tile)):
            new_connection[i] = self.connection[tile[i]]
        self.connection = new_connection
        tile_set = set()
        for i in range(len(new_connection)):
            if(new_connection != -1):
                tile_set.add(new_connection[i])
        return tile_set

    #Our board should find the connections and update by tile recursively? 
    #Probably not recursively, just need to do this function twice for each tile placed
        #One for each side of each path perhaps
    
    #Should maybe return if the tile was updated at all
    def update_tunnels(self, new_connection):
        #We can probably not update every connection every time
        self.connection = new_connection

    #Returns indexes of all adjacent spaces to this tile
    #In port order: below, right, above, left (skipping any off the board)
    def adjacent_tiles(self):
        row, col = divmod(self.index, 6)
        adjacent = []
        if row < 5:
            adjacent.append(self.index + 6)
        if col < 5:
            adjacent.append(self.index + 1)
        if row > 0:
            adjacent.append(self.index - 6)
        if col > 0:
            adjacent.append(self.index - 1)
        return adjacent

    #Returns a list of spaces that are at the end of paths from this space
    def connected_tiles(self):
        tiles = set()
        for i in range(len(self.connection)):
            if not self.connection[i] == -1:
                tiles.add(self.connection[i][0])

        return list(tiles)

    def print_space(self):
        print(self.connection)
            
class GameBoard:
    def __init__(self): 
        self.board = []

        for i in range(0, 36):
            self.board.append(Space(i))


    #We here need to add a tile to the gameboard and then update the connections and adjacent tiles
    def add_tile(self, space, tile):
        center_tile = self.board[space]
        update_set = center_tile.tile_placed(tile)
        # spaces_to_update = set(center_tile.adjacent_tiles())
        # spaces_to_update.update(center_tile.connected_tiles())
        # spaces_to_update.append(space)

        for space_index in sorted(spaces_to_update):
            updating_space = self.board[space_index]
            old_connections = updating_space.connection
            new_connections = [0]*8
            #I think we are going to have a problem with looping back onto the same tile 
            for j in range(len(old_connections)):
                if(old_connections[j] == -1):
                    new_connections[j] = -1
                else:
                    #Loop check perhaps?
                    space = self.board[old_connections[j][0]]
                    new_connections[j] = space.connection[old_connections[j][1]]
                    # if(new_connections[j] == old_connections[j]):
                        #LOOP? PROBABLYU NOT?
            updating_space.update_tunnels(new_connections)

    def print_board(self):
        for i in range(0, 36):
            print(f"Tile {i}:")
            self.board[i].print_space()

    def print_space(self, index):
        print(f"Tile {index}:")
        self.board[index].print_space()


        


