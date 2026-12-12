import { rotate, TILES } from "../model/tiles";
import { CELL } from "./geometry";
import { Tile } from "./Tile";

/** Design check: all 35 tiles in all 4 rotations. Open with ?sheet */
export function TileSheet() {
  const gap = 16;
  const w = 4 * (CELL + gap);
  const cols = 5;
  return (
    <svg
      className="sheet"
      viewBox={`0 0 ${cols * w} ${Math.ceil(TILES.length / cols) * (CELL + gap * 2)}`}
      role="img"
      aria-label="All 35 tiles in each rotation"
    >
      {TILES.map((t, i) => (
        <g key={i} transform={`translate(${(i % cols) * w} ${Math.floor(i / cols) * (CELL + gap * 2)})`}>
          {[0, 1, 2, 3].map((r) => (
            <Tile key={r} ports={rotate(t, r)} x={r * (CELL + 4)} />
          ))}
        </g>
      ))}
    </svg>
  );
}
