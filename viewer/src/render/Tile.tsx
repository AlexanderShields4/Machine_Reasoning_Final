import { pairs } from "../model/tiles";
import { CELL, curve } from "./geometry";

interface Props {
  ports: readonly number[];
  x?: number;
  y?: number;
}

/**
 * One placed tile. Each path is drawn as a wide stroke in the tile colour, then the line itself,
 * so where paths cross the later one appears to pass over the earlier one.
 */
export function Tile({ ports, x = 0, y = 0 }: Props) {
  return (
    <g transform={`translate(${x} ${y})`} className="tile">
      <rect className="tile-face" x={2} y={2} width={CELL - 4} height={CELL - 4} rx={7} />
      {pairs(ports).map(([a, b]) => {
        const d = curve(a, b);
        return (
          <g key={`${a}-${b}`}>
            <path className="tile-gap" d={d} />
            <path className="tile-line" d={d} />
          </g>
        );
      })}
    </g>
  );
}
