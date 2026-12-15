#Position heuristics: score a player's position from 0 (bad) to 1 (good)
#Search agents use them for positions where the game isn't over yet

from tsuro.tiles import rotate


#Empty squares the player can reach from the square they face, moving through empty squares only
def open_space(board, player):
    start = player.position[0]
    seen, frontier = {start}, [start]
    while frontier:
        nxt = []
        for sq in frontier:
            row, col = sq // 6, sq % 6
            for n, inside in ((sq - 6, row > 0), (sq + 6, row < 5), (sq - 1, col > 0), (sq + 1, col < 5)):
                if inside and n not in seen and not board.board[n].placed_tile:
                    seen.add(n)
                    nxt.append(n)
        frontier = nxt
    return len(seen) / 36


#Share of the player's tile/rotation choices that keep them on the board next turn
def safe_options(board, player):
    from tsuro.agents import end_if_placed  #imported here so agents.py can import this file
    options = [rotate(tile, r) for tile in player.hand for r in range(4)]
    if not options:
        return 1
    return sum(end_if_placed(board, player, t) != -1 for t in options) / len(options)


#Best mix in testing: mostly safe options, a little open space
def position_score(board, player):
    return 0.8 * safe_options(board, player) + 0.2 * open_space(board, player)
