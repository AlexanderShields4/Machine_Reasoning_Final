#Tiles: loading them, rotating them, and the bag players draw from
#A tile is a length 8 list where tile[p] is the port that port p connects to
#Same port numbering as board.py: 0-1 bottom, 2-3 right, 4-5 top, 6-7 left

import ast
import random
from pathlib import Path

TILE_FILE = Path(__file__).parent / "tileArray.txt"


#Read the 35 tiles from tileArray.txt (every line that starts with '[')
def load_tiles(path=TILE_FILE):
    tiles = []
    for line in Path(path).read_text().splitlines():
        line = line.strip()
        if line.startswith("["):
            tiles.append(ast.literal_eval(line))
    return tiles


#Turn a tile a quarter turn, `times` times (rule from tileArray.txt):
#move every number two places to the right, then add 2 to each (mod 8)
def rotate(tile, times=1):
    for _ in range(times % 4):
        tile = [(tile[(p - 2) % 8] + 2) % 8 for p in range(8)]
    return tile

#return all possible tiles that could be drawn along with their rotation options
#Return empty array if no tiles are left
#There will be duplicates hmmmmmm. I'm saying we keep cuz probability right?
def all_configs(tile_list):
    if(not tile_list):
        return []
    final_list = tile_list.copy()
    for i in range(len(tile_list)):
        final_list.append(rotate(tile_list[i], 1))
        final_list.append(rotate(tile_list[i], 2))
        final_list.append(rotate(tile_list[i], 3))

    return final_list


#The shuffled pile of tiles nobody holds yet
#Pass a seed to get the same order every time (useful for testing agents)
class TileBag:

    def __init__(self, seed=None):
        self.tiles = load_tiles()
        self.seed = seed
        random.Random(seed).shuffle(self.tiles)

    #Take the top tile, or None if the bag is empty
    def draw(self):
        if not self.tiles:
            return None
        return self.tiles.pop()

    #Shuffle back tiles from eliminated player
    def add_back(self, tiles):
        new_tiles = self.tiles + tiles
        if isinstance(tiles[0], list):
            random.Random(self.seed).shuffle(new_tiles)
            self.tiles = new_tiles
        else:
            exit("Must pass a list of tiles")

    def __len__(self):
        return len(self.tiles)
