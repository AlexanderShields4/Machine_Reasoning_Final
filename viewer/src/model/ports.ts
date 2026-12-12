/**
 * Board and port conventions, matching src/tsuro/board.py:
 *   squares 0-35, row-major from the top-left; square + 6 is the one below.
 *   ports 0-1 bottom, 2-3 right, 4-5 top, 6-7 left, counterclockwise from bottom-left.
 */
export const SIZE = 6;
export const SQUARES = SIZE * SIZE;

export type Side = "bottom" | "right" | "top" | "left";
export const SIDES: readonly Side[] = ["bottom", "right", "top", "left"];

export const sideOf = (port: number): Side => SIDES[Math.floor(port / 2)]!;

/** The port on the neighbouring square that touches this one: 0<->5, 1<->4, 2<->7, 3<->6. */
export const MIRROR = [5, 4, 7, 6, 1, 0, 3, 2] as const;

export const rowOf = (sq: number) => Math.floor(sq / SIZE);
export const colOf = (sq: number) => sq % SIZE;

/** Square and port on the other side of (sq, port), or null if that is the board edge. */
export function across(sq: number, port: number): [number, number] | null {
  const r = rowOf(sq);
  const c = colOf(sq);
  const side = sideOf(port);
  if (side === "bottom" && r === SIZE - 1) return null;
  if (side === "right" && c === SIZE - 1) return null;
  if (side === "top" && r === 0) return null;
  if (side === "left" && c === 0) return null;
  const step = { bottom: SIZE, right: 1, top: -SIZE, left: -1 }[side];
  return [sq + step, MIRROR[port]!];
}

/** All 48 start points: (square, port) pairs whose port faces off the board. */
export const EDGE_POINTS: readonly [number, number][] = Array.from({ length: SQUARES }, (_, sq) =>
  Array.from({ length: 8 }, (_, p) => [sq, p] as [number, number]),
)
  .flat()
  .filter(([sq, p]) => across(sq, p) === null);

/** Human name for a square: columns A-F left to right, rows 1-6 top to bottom. */
export const squareName = (sq: number) => `${"ABCDEF"[colOf(sq)]}${rowOf(sq) + 1}`;
