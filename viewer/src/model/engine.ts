import { across, squareName, SQUARES } from "./ports";
import type { GameRecord } from "./record";
import { rotate, TILES } from "./tiles";

/** One pass through a tile: entered at `from`, left at `to`. */
export interface Segment {
  sq: number;
  from: number;
  to: number;
}

export interface Point {
  sq: number;
  port: number;
}

export interface PlayerState {
  id: string;
  /** While alive: the point the marker sits on, facing the empty square `sq`.
   *  Once out: the edge point where the path left the board. */
  at: Point;
  alive: boolean;
  start: Point;
  trail: Segment[];
}

export interface Placed {
  id: number;
  rotation: number;
  ports: number[];
}

export type Result = { kind: "playing" } | { kind: "win"; winner: string } | { kind: "draw" };

export interface GameState {
  /** Number of moves applied. */
  turn: number;
  board: (Placed | null)[];
  players: PlayerState[];
  /** Square of the tile placed on this turn, if any. */
  lastPlaced: number | null;
  /** Trail segments added on this turn, per player id. */
  fresh: Record<string, Segment[]>;
  result: Result;
}

export class RecordError extends Error {}

function initial(record: GameRecord): GameState {
  if (record.players.length !== 2) throw new RecordError(`Expected 2 players, found ${record.players.length}.`);
  const players = record.players.map((info) => {
    const s = record.start.find((st) => st.player === info.id);
    if (!s) throw new RecordError(`No start point for player "${info.id}".`);
    if (across(s.space, s.port) !== null) {
      throw new RecordError(`Start point ${squareName(s.space)} port ${s.port} is not on the board edge.`);
    }
    const at = { sq: s.space, port: s.port };
    return { id: info.id, at, start: at, alive: true, trail: [] };
  });
  const [a, b] = players;
  if (a!.at.sq === b!.at.sq && a!.at.port === b!.at.port) {
    throw new RecordError("Both players start on the same point.");
  }
  return {
    turn: 0,
    board: Array<Placed | null>(SQUARES).fill(null),
    players,
    lastPlaced: null,
    fresh: {},
    result: { kind: "playing" },
  };
}

/** Follow a path from `at` through placed tiles until an empty square or the board edge. */
export function follow(board: (Placed | null)[], at: Point): { end: Point; out: boolean; trail: Segment[] } {
  const trail: Segment[] = [];
  let { sq, port } = at;
  for (let guard = 0; guard < SQUARES * 8; guard++) {
    const tile = board[sq];
    if (!tile) return { end: { sq, port }, out: false, trail };
    const exit = tile.ports[port]!;
    trail.push({ sq, from: port, to: exit });
    const next = across(sq, exit);
    if (!next) return { end: { sq, port: exit }, out: true, trail };
    [sq, port] = next;
  }
  throw new RecordError("Path did not end; the board is in an impossible state.");
}

function apply(prev: GameState, record: GameRecord): GameState {
  const move = record.moves[prev.turn]!;
  const n = prev.turn + 1;
  if (prev.result.kind !== "playing") throw new RecordError(`Move ${n} comes after the game ended.`);
  const active = prev.players.find((p) => p.id === move.player);
  if (!active) throw new RecordError(`Move ${n} is by unknown player "${move.player}".`);
  if (!active.alive) throw new RecordError(`Move ${n} is by a player who is already out.`);
  const base = TILES[move.tile];
  if (!base) throw new RecordError(`Move ${n} uses tile ${move.tile}; tiles are 0-34.`);
  if (move.hand && !move.hand.includes(move.tile)) {
    throw new RecordError(`Move ${n} plays tile ${move.tile}, which is not in the hand it lists.`);
  }
  const used = prev.board.some((t) => t?.id === move.tile);
  if (used) throw new RecordError(`Move ${n} uses tile ${move.tile}, which is already on the board.`);

  const sq = active.at.sq;
  const board = [...prev.board];
  board[sq] = { id: move.tile, rotation: move.rotation, ports: rotate(base, move.rotation) };

  const fresh: Record<string, Segment[]> = {};
  const players = prev.players.map((p) => {
    // Every marker facing the new tile follows it, not just the active player's.
    if (!p.alive || p.at.sq !== sq) return p;
    const { end, out, trail } = follow(board, p.at);
    fresh[p.id] = trail;
    return { ...p, at: end, alive: !out, trail: [...p.trail, ...trail] };
  });

  const alive = players.filter((p) => p.alive);
  let result: Result = { kind: "playing" };
  if (alive.length === 1) result = { kind: "win", winner: alive[0]!.id };
  else if (alive.length === 0) result = { kind: "draw" };
  // All 35 tiles down with both players still on the board: they share the win.
  else if (board.filter(Boolean).length === TILES.length) result = { kind: "draw" };

  return { turn: n, board, players, lastPlaced: sq, fresh, result };
}

/** Every state of the game: index 0 is the start, index k is after k moves. */
export function replay(record: GameRecord): GameState[] {
  const states = [initial(record)];
  for (let i = 0; i < record.moves.length; i++) states.push(apply(states[i]!, record));
  return states;
}
