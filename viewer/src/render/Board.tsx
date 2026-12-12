import type { GameState, PlayerState } from "../model/engine";
import { EDGE_POINTS, SIZE, SQUARES, sideOf } from "../model/ports";
import { CELL, edgeTick, pointXY, squareOrigin, trailPath } from "./geometry";
import { Tile } from "./Tile";

const SPAN = SIZE * CELL;
const FRAME = 16; // board border around the grid
const MARGIN = FRAME + 38; // room for coordinates and markers that left the board
const OUTWARD: Record<string, [number, number]> = { bottom: [0, 1], right: [1, 0], top: [0, -1], left: [-1, 0] };

interface Props {
  state: GameState;
  colors: Record<string, string>;
  /** Who placed the most recent tile, to outline it in their colour. */
  placedBy: string | null;
  /** Animate this turn's new path pieces (only when stepping forward one move). */
  animate: boolean;
  /** Seconds per tile travelled while animating. */
  pace: number;
  label: string;
}

export function Board({ state, colors, placedBy, animate, pace, label }: Props) {
  return (
    <svg
      className="board"
      viewBox={`${-MARGIN} ${-MARGIN} ${SPAN + 2 * MARGIN} ${SPAN + 2 * MARGIN}`}
      role="img"
      aria-label={label}
    >
      <rect className="board-frame" x={-FRAME} y={-FRAME} width={SPAN + 2 * FRAME} height={SPAN + 2 * FRAME} rx={14} />
      {EDGE_POINTS.map(([sq, p]) => (
        <path key={`${sq}-${p}`} className="edge-tick" d={edgeTick(sq, p, 7)} />
      ))}
      <Coordinates />

      {Array.from({ length: SQUARES }, (_, sq) => {
        const [x, y] = squareOrigin(sq);
        const t = state.board[sq];
        return t ? (
          <Tile key={sq} ports={t.ports} x={x} y={y} />
        ) : (
          <rect key={sq} className="cell-empty" x={x + 3} y={y + 3} width={CELL - 6} height={CELL - 6} rx={6} />
        );
      })}

      {state.lastPlaced !== null && placedBy && (
        <rect
          className="last-placed"
          x={squareOrigin(state.lastPlaced)[0] + 1.5}
          y={squareOrigin(state.lastPlaced)[1] + 1.5}
          width={CELL - 3}
          height={CELL - 3}
          rx={8}
          style={{ stroke: colors[placedBy] }}
        />
      )}

      {state.players.map((p) => (
        <Trail key={p.id} player={p} fresh={state.fresh[p.id] ?? []} color={colors[p.id]!} animate={animate} turn={state.turn} pace={pace} />
      ))}
      {state.players.map((p) => (
        <Marker
          key={`${p.id}-${state.turn}`}
          player={p}
          color={colors[p.id]!}
          delay={animate ? (state.fresh[p.id]?.length ?? 0) * pace : 0}
        />
      ))}
    </svg>
  );
}

function Coordinates() {
  const cols = "ABCDEF".split("");
  return (
    <g className="coords" aria-hidden="true">
      {cols.map((c, i) => (
        <text key={c} x={i * CELL + CELL / 2} y={SPAN + FRAME + 30} textAnchor="middle">
          {c}
        </text>
      ))}
      {cols.map((_, i) => (
        <text key={i} x={-FRAME - 22} y={i * CELL + CELL / 2} textAnchor="middle" dominantBaseline="central">
          {i + 1}
        </text>
      ))}
    </g>
  );
}

interface TrailProps {
  player: PlayerState;
  fresh: PlayerState["trail"];
  color: string;
  animate: boolean;
  turn: number;
  pace: number;
}

function Trail({ player, fresh, color, animate, turn, pace }: TrailProps) {
  const settled = animate ? player.trail.slice(0, player.trail.length - fresh.length) : player.trail;
  return (
    <g className="trail" style={{ stroke: color }}>
      {settled.length > 0 && <path className="trail-line" d={trailPath(settled)} />}
      {animate && fresh.length > 0 && (
        <path
          key={turn}
          className="trail-line trail-fresh"
          d={trailPath(fresh)}
          pathLength={1}
          style={{ animationDuration: `${fresh.length * pace}s` }}
        />
      )}
    </g>
  );
}

function Marker({ player, color, delay }: { player: PlayerState; color: string; delay: number }) {
  let [x, y] = pointXY(player.at.sq, player.at.port);
  if (!player.alive) {
    // Show where the path left the board, just outside the frame.
    const [ox, oy] = OUTWARD[sideOf(player.at.port)]!;
    x += ox * FRAME;
    y += oy * FRAME;
  }
  return (
    <g
      className={`marker${player.alive ? "" : " marker-out"}${delay ? " marker-arrive" : ""}`}
      transform={`translate(${x} ${y})`}
      style={{ ["--marker" as string]: color, animationDelay: `${delay}s` }}
    >
      <circle className="marker-halo" r={13} />
      <circle className="marker-body" r={9.5} />
      {player.alive ? <circle className="marker-core" r={3.2} /> : <path className="marker-cross" d="M-4.5 -4.5 L4.5 4.5 M4.5 -4.5 L-4.5 4.5" />}
    </g>
  );
}
