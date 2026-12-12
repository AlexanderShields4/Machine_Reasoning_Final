import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { describe, expect, it } from "vitest";
import { across, EDGE_POINTS, MIRROR, SQUARES } from "../src/model/ports";
import { rotate, TILES } from "../src/model/tiles";

const pythonTiles = readFileSync(fileURLToPath(new URL("../../src/tsuro/tileArray.txt", import.meta.url)), "utf8")
  .split("\n")
  .map((l) => l.trim())
  .filter((l) => l.startsWith("["))
  .map((l) => JSON.parse(l) as number[]);

describe("matches the Python project", () => {
  it("has the same 35 tiles in the same order as tileArray.txt", () => {
    expect(TILES).toEqual(pythonTiles);
    expect(TILES).toHaveLength(35);
  });

  it("every tile joins all 8 ports in 4 pairs", () => {
    for (const t of TILES) for (let p = 0; p < 8; p++) {
      expect(t[t[p]!]).toBe(p);
      expect(t[p]).not.toBe(p);
    }
  });

  it("no two tiles are rotations of each other", () => {
    const key = (t: readonly number[]) => [0, 1, 2, 3].map((k) => rotate(t, k).join("")).sort()[0];
    expect(new Set(TILES.map(key)).size).toBe(35);
  });

  it("rotation follows the tileArray.txt rule and 4 turns is a full circle", () => {
    for (const t of TILES) {
      const once = rotate(t);
      for (let p = 0; p < 8; p++) expect(once[(p + 2) % 8]).toBe((t[p]! + 2) % 8);
      expect(rotate(t, 4)).toEqual([...t]);
    }
  });

  it("neighbour ports match board.py's Space.connection", () => {
    // board.py: bottom ports 0,1 -> (i+6, 5), (i+6, 4); right 2,3 -> (i+1, 7), (i+1, 6); etc.
    expect([...MIRROR]).toEqual([5, 4, 7, 6, 1, 0, 3, 2]);
    expect(across(14, 0)).toEqual([20, 5]);
    expect(across(14, 2)).toEqual([15, 7]);
    expect(across(14, 4)).toEqual([8, 1]);
    expect(across(14, 6)).toEqual([13, 3]);
  });

  it("links go both ways and the board has 48 edge points", () => {
    for (let sq = 0; sq < SQUARES; sq++) for (let p = 0; p < 8; p++) {
      const n = across(sq, p);
      if (n) expect(across(n[0], n[1])).toEqual([sq, p]);
    }
    expect(EDGE_POINTS).toHaveLength(48);
    // Right column uses ports 2 and 3 (board.py currently sets 3 and 4).
    expect(EDGE_POINTS.filter(([sq]) => sq === 11).map(([, p]) => p)).toEqual([2, 3]);
  });
});
