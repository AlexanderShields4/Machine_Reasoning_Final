from board import GameBoard
newBoard = GameBoard()
# newBoard.print_board()

lattice_tile = [5, 4, 7, 6, 1, 0, 3, 2]
death_tile = [7, 2, 1, 4, 3, 6, 5, 0]
orb_tile = [1, 0, 3, 2, 5, 4, 7, 6]
switch_tile = [4, 5, 3, 2, 0, 1, 7, 6]

# newBoard.print_space(0)
# newBoard.print_space(1)
# newBoard.print_space(6)

newBoard.add_tile(0, lattice_tile)

# newBoard.print_space(0)
# newBoard.print_space(1)

newBoard.add_tile(1, death_tile)

new_space = newBoard.traverse(0, 7)

# newBoard.print_space(0)
# newBoard.print_space(1)

newBoard.add_tile(7, orb_tile)

# newBoard.print_space(0)
# newBoard.print_space(1)
# newBoard.print_space(7)

newBoard.add_tile(2, switch_tile)

# newBoard.print_space(0)
# newBoard.print_space(1)
# newBoard.print_space(2)
# newBoard.print_space(6)
# newBoard.print_space(7)

newBoard.add_tile(6, orb_tile)

newBoard.traverse(6, 3)

# newBoard.print_space(6)