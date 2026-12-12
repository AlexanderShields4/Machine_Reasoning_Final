import { describe, expect, it } from "vitest";
import { follow, replay, type Placed } from "../src/model/engine";
import type { GameRecord } from "../src/model/record";
import { TILES } from "../src/model/tiles";

const STRAIGHT = TILES.findIndex((t) => t.join() === "5,4,7,6,1,0,3,2");

function boardWith(tiles: Record<number, number[]>) {
  const board: (Placed | null)[] = Array(36).fill(null);
  for (const [sq, ports] of Object.entries(tiles)) board[+sq] = { id: -1, rotation: 0, ports };
  return board;
}

const game = (moves: GameRecord["moves"], start: GameRecord["start"]): GameRecord => ({
  version: 1,
  players: [
    { id: "a", name: "A", agent: "test" },
    { id: "b", name: "B", agent: "test" },
  ],
  start,
  moves,
});

describe("path following", () => {
  it("handles a path that loops back into the same tile", () => {
    // Found in board.py: leaving square 8 through port 0 must end at (13, 2), not (14, 2).
    const board = boardWith({ 15: [1, 0, 3, 2, 5, 4, 7, 6], 14: [6, 4, 7, 5, 1, 3, 0, 2] });
    expect(follow(board, { sq: 14, port: 5 }).end).toEqual({ sq: 13, port: 2 });
  });

  it("goes off the board across a row of straights", () => {
    const board = boardWith(Object.fromEntries([6, 7, 8, 9, 10, 11].map((s) => [s, [...TILES[STRAIGHT]!]])));
    const r = follow(board, { sq: 6, port: 7 });
    expect(r.out).toBe(true);
    expect(r.end).toEqual({ sq: 11, port: 2 });
    expect(r.trail).toHaveLength(6);
  });
});

describe("replay", () => {
  it("places tiles in front of the active player and moves them", () => {
    const states = replay(game([{ player: "a", tile: STRAIGHT, rotation: 0 }], [
      { player: "a", space: 6, port: 7 },
      { player: "b", space: 35, port: 2 },
    ]));
    expect(states[1]!.lastPlaced).toBe(6);
    expect(states[1]!.players[0]!.at).toEqual({ sq: 7, port: 7 });
    expect(states[1]!.result.kind).toBe("playing");
  });

  it("moves the other player too when they face the same square", () => {
    // a enters square 0 from the left, b from the top. Tile 5 joins 7-6 and 5-4: both U-turn off the board.
    const states = replay(game([{ player: "a", tile: 5, rotation: 0 }], [
      { player: "a", space: 0, port: 7 },
      { player: "b", space: 0, port: 5 },
    ]));
    const end = states[1]!;
    expect(end.players.every((p) => !p.alive)).toBe(true);
    expect(end.result).toEqual({ kind: "draw" });
  });

  it("rejects a record that starts off the edge", () => {
    expect(() => replay(game([], [
      { player: "a", space: 14, port: 0 },
      { player: "b", space: 35, port: 2 },
    ]))).toThrow(/not on the board edge/);
  });
});
