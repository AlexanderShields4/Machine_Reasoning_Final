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
            self.connection[4] = (-1)
            self.connection[5] = (-1)
        #Bottom row
        if index >= 30:
            self.edge = True
            self.connection[0] = (-1)
            self.connection[1] = (-1)
        #Left side
        if index%6 == 0:
            self.edge = True
            self.connection[6] = (-1)
            self.connection[7] = (-1)
        #Right side
        if (index+1)%6 == 0:
            self.edge = True
            self.connection[3] = (-1)
            self.connection[4] = (-1)

    #Input a tile and self.connections[i] becomes self.connection(tile[i])
    def tile_placed(self, tile):
        return 0

    #Our board should find the connections and update by tile recursively? 
    def update_tunnels(self, new_connection):
        self.connection = new_connection
            

            

class GameBoard:
    def __init__(self): 
        self.board = []

        for i in range(0, 36):
            self.board.append(Space(i))
