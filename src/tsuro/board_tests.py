from board import GameBoard
newBoard = GameBoard()
# newBoard.print_board()

lattice_tile = [5, 4, 7, 6, 1, 0, 3, 2]
death_tile = [1, 0, 3, 2, 7, 6, 5, 4]

newBoard.print_space(0)
newBoard.print_space(1)
newBoard.print_space(6)

newBoard.add_tile(0, lattice_tile)

newBoard.print_space(0)
newBoard.print_space(1)
newBoard.print_space(6)

newBoard.add_tile(1, death_tile)

newBoard.print_space(0)
newBoard.print_space(1)
newBoard.print_space(6)