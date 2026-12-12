/**
 * The 35 path tiles, in the same order as src/tsuro/tileArray.txt (tile id = line order).
 * tile[p] is the port that port p is joined to.
 * test/compat.test.ts checks this list against the Python file.
 */
export type Tile = readonly number[];

export const TILES: readonly Tile[] = [
  [2, 6, 0, 7, 5, 4, 1, 3],
  [5, 7, 4, 6, 2, 0, 3, 1],
  [2, 6, 0, 5, 7, 3, 1, 4],
  [4, 3, 6, 1, 0, 7, 2, 5],
  [5, 2, 1, 7, 6, 0, 4, 3],
  [1, 0, 3, 2, 5, 4, 7, 6],
  [1, 0, 7, 5, 6, 3, 4, 2],
  [2, 7, 0, 5, 6, 3, 4, 1],
  [4, 5, 6, 7, 0, 1, 2, 3],
  [4, 6, 7, 5, 0, 3, 1, 2],
  [1, 0, 6, 4, 3, 7, 2, 5],
  [6, 5, 4, 7, 2, 1, 0, 3],
  [7, 2, 1, 4, 3, 6, 5, 0],
  [5, 4, 7, 6, 1, 0, 3, 2],
  [1, 0, 6, 5, 7, 3, 2, 4],
  [1, 0, 6, 7, 5, 4, 2, 3],
  [2, 5, 0, 6, 7, 1, 3, 4],
  [6, 2, 1, 4, 3, 7, 0, 5],
  [5, 4, 6, 7, 1, 0, 2, 3],
  [7, 6, 4, 5, 2, 3, 1, 0],
  [6, 2, 1, 5, 7, 3, 0, 4],
  [5, 2, 1, 4, 3, 0, 7, 6],
  [7, 5, 3, 2, 6, 1, 4, 0],
  [3, 6, 5, 0, 7, 2, 1, 4],
  [6, 7, 3, 2, 5, 4, 0, 1],
  [7, 5, 6, 4, 3, 1, 2, 0],
  [5, 2, 1, 6, 7, 0, 3, 4],
  [3, 6, 7, 0, 5, 4, 1, 2],
  [1, 0, 4, 6, 2, 7, 3, 5],
  [2, 3, 0, 1, 6, 7, 4, 5],
  [5, 7, 6, 4, 3, 0, 2, 1],
  [1, 0, 7, 6, 5, 4, 3, 2],
  [3, 2, 1, 0, 5, 4, 7, 6],
  [3, 2, 1, 0, 7, 6, 5, 4],
  [3, 5, 6, 0, 7, 1, 2, 4],
];

/** Quarter-turn rotation, same rule as tileArray.txt: shift two places right, add 2 (mod 8). */
export function rotate(tile: Tile, times = 1): number[] {
  let t = [...tile];
  for (let i = 0; i < ((times % 4) + 4) % 4; i++) {
    t = t.map((_, p) => (t[(p + 6) % 8]! + 2) % 8);
  }
  return t;
}

/** The 4 paths of a tile as port pairs [a, b] with a < b. */
export function pairs(tile: Tile): [number, number][] {
  const out: [number, number][] = [];
  tile.forEach((b, a) => {
    if (a < b) out.push([a, b]);
  });
  return out;
}
