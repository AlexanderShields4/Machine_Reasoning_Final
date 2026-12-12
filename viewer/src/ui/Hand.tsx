import { rotate } from "../model/tiles";
import { IconRotateLeft, IconRotateRight } from "./icons";
import { TileThumb } from "./TileThumb";

interface Props {
  hand: { tile: number; ports: number[] }[];
  selected: number;
  rotation: number;
  bag: number;
  disabled: boolean;
  warning: string | null;
  /** Show the tiles only (before you pick a start point). */
  readOnly?: boolean;
  /** Index of the tile being dragged, to dim it in the hand. */
  dragging?: number | null;
  onSelect: (i: number) => void;
  /** Quarter turns to add: 1 turns left (counterclockwise), 3 turns right. */
  onRotate: (turns: number) => void;
  onPlace: () => void;
  onDragStart: (i: number, e: React.PointerEvent<HTMLButtonElement>) => void;
}

export function Hand(props: Props) {
  const { hand, selected, rotation, bag, disabled, warning, readOnly, dragging } = props;
  return (
    <section className="hand" aria-label="Your tiles">
      <div className="hand-head">
        <h2>Your tiles</h2>
        <span className="hand-bag">{bag === 1 ? "1 tile in the bag" : `${bag} tiles in the bag`}</span>
      </div>

      <div className="hand-tiles" role={readOnly ? undefined : "radiogroup"} aria-label={readOnly ? undefined : "Choose a tile"}>
        {hand.map((h, i) =>
          readOnly ? (
            <div key={`${h.tile}-${i}`} className="hand-tile hand-tile-static">
              <TileThumb ports={h.ports} size={84} />
            </div>
          ) : (
            <button
              key={`${h.tile}-${i}`}
              className={`hand-tile${dragging === i ? " hand-tile-dragging" : ""}`}
              role="radio"
              aria-checked={i === selected}
              aria-label={`Tile ${i + 1}`}
              title={`Tile ${i + 1} (${i + 1}). Drag it onto the board, or select it and press Place tile.`}
              disabled={disabled}
              onClick={() => props.onSelect(i)}
              onPointerDown={(e) => props.onDragStart(i, e)}
            >
              <TileThumb ports={i === selected ? rotate(h.ports, rotation) : h.ports} size={84} />
            </button>
          ),
        )}
      </div>

      {readOnly ? (
        <p className="hand-note">These are your tiles. Pick a start point that suits them.</p>
      ) : (
        <div className="hand-actions">
          <button className="ctl" onClick={() => props.onRotate(1)} disabled={disabled} aria-label="Rotate left" title="Rotate left (Q)">
            <IconRotateLeft />
          </button>
          <button className="ctl" onClick={() => props.onRotate(3)} disabled={disabled} aria-label="Rotate right" title="Rotate right (E)">
            <IconRotateRight />
          </button>
          <button className="btn btn-primary" onClick={props.onPlace} disabled={disabled} title="Place tile (Enter)">
            Place tile
          </button>
        </div>
      )}

      {!readOnly && warning && <p className="hand-warning">{warning}</p>}
    </section>
  );
}
