/**
 * Hand-built tile geometry. One square is CELL units wide; ports sit at 1/3 and 2/3 along each side.
 * Every path is one cubic Bézier whose control points push straight in from each port,
 * so straights stay straight, turns are near-circular and same-side U-turns are round.
 */
import { colOf, rowOf, sideOf } from "../model/ports";

export const CELL = 100;
const T = CELL / 3;

type Vec = [number, number];

/** Port positions inside one square, counterclockwise from bottom-left (same numbering as board.py). */
export const PORT_XY: readonly Vec[] = [
  [T, CELL], [2 * T, CELL],   // bottom
  [CELL, 2 * T], [CELL, T],   // right
  [2 * T, 0], [T, 0],         // top
  [0, T], [0, 2 * T],         // left
];

const INWARD: Record<string, Vec> = { bottom: [0, -1], right: [-1, 0], top: [0, 1], left: [1, 0] };
const KAPPA = 0.5523; // control-point factor for a circular quarter arc

function reach(a: number, b: number): [number, number] {
  const sa = sideOf(a);
  const sb = sideOf(b);
  if (sa === sb) return [T * 0.9, T * 0.9];
  const vertical = (s: string) => s === "left" || s === "right";
  if (vertical(sa) === vertical(sb)) return [CELL * 0.42, CELL * 0.42]; // opposite sides
  // Adjacent sides: each port's reach is a quarter-arc of its distance from the shared corner.
  const [ax, ay] = PORT_XY[a]!;
  const [bx, by] = PORT_XY[b]!;
  const corner: Vec = vertical(sa) ? [ax, by] : [bx, ay];
  return [KAPPA * Math.hypot(ax - corner[0], ay - corner[1]), KAPPA * Math.hypot(bx - corner[0], by - corner[1])];
}

const fmt = (n: number) => Math.round(n * 100) / 100;

/** Curve from port a to port b inside a square whose top-left is (ox, oy). `move` starts a new subpath. */
export function curve(a: number, b: number, ox = 0, oy = 0, move = true): string {
  const [ax, ay] = PORT_XY[a]!;
  const [bx, by] = PORT_XY[b]!;
  const [ka, kb] = reach(a, b);
  const na = INWARD[sideOf(a)]!;
  const nb = INWARD[sideOf(b)]!;
  const p = (x: number, y: number) => `${fmt(ox + x)} ${fmt(oy + y)}`;
  return `${move ? `M${p(ax, ay)} ` : ""}C${p(ax + na[0] * ka, ay + na[1] * ka)} ${p(bx + nb[0] * kb, by + nb[1] * kb)} ${p(bx, by)}`;
}

export const squareOrigin = (sq: number): Vec => [colOf(sq) * CELL, rowOf(sq) * CELL];

/** Absolute position of a point on the board. */
export function pointXY(sq: number, port: number): Vec {
  const [ox, oy] = squareOrigin(sq);
  const [x, y] = PORT_XY[port]!;
  return [ox + x, oy + y];
}

/** One continuous path through a list of tile passes (each pass ends where the next begins). */
export function trailPath(segments: { sq: number; from: number; to: number }[]): string {
  return segments
    .map((s, i) => {
      const [ox, oy] = squareOrigin(s.sq);
      return curve(s.from, s.to, ox, oy, i === 0);
    })
    .join(" ");
}

/** Short tick pointing off the board at an edge point. */
export function edgeTick(sq: number, port: number, length: number): string {
  const [x, y] = pointXY(sq, port);
  const [nx, ny] = INWARD[sideOf(port)]!;
  return `M${fmt(x - nx * 4)} ${fmt(y - ny * 4)} L${fmt(x - nx * (4 + length))} ${fmt(y - ny * (4 + length))}`;
}

/** The square under a point on the screen, or null if it's off the grid. */
export function squareAtScreen(svg: SVGSVGElement, clientX: number, clientY: number): number | null {
  const m = svg.getScreenCTM();
  if (!m) return null;
  const p = new DOMPoint(clientX, clientY).matrixTransform(m.inverse());
  const span = 6 * CELL;
  if (p.x < 0 || p.y < 0 || p.x >= span || p.y >= span) return null;
  return Math.floor(p.y / CELL) * 6 + Math.floor(p.x / CELL);
}
