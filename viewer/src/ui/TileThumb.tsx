import { CELL } from "../render/geometry";
import { Tile } from "../render/Tile";

export function TileThumb({ ports, size = 30 }: { ports: readonly number[]; size?: number }) {
  return (
    <svg className="thumb" viewBox={`0 0 ${CELL} ${CELL}`} width={size} height={size} aria-hidden="true">
      <Tile ports={ports} />
    </svg>
  );
}
