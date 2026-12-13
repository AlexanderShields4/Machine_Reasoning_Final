import type { HandTile } from "../api";
import { rotate } from "../model/tiles";
import { TileThumb } from "./TileThumb";

interface Props {
  title: string;
  agent: string;
  hand: HandTile[];
  /** Player color, used to outline the tile that was played. */
  color: string;
  /** The tile it played, shown highlighted at its rotation. */
  chose: { handIndex: number; rotation: number } | null;
  thinking?: boolean;
  /** What to say before it has played. */
  idle: string;
}

/** A player's tiles, face up, so you can see what it chose from and what it played. */
export function HeldTiles({ title, agent, hand, color, chose, thinking = false, idle }: Props) {
  const note = thinking
    ? "Choosing…"
    : chose
      ? `Played tile ${chose.handIndex + 1}${chose.rotation ? `, rotated ${chose.rotation * 90}°` : ""}`
      : idle;
  return (
    <section className="hand held-tiles" aria-label={title} style={{ "--played": color } as React.CSSProperties}>
      <div className="hand-head">
        <h2>{title}</h2>
        <span className="hand-bag">{agent}</span>
      </div>
      <div className="hand-tiles">
        {hand.map((h, i) => {
          const played = !thinking && chose?.handIndex === i;
          return (
            <div
              key={`${h.tile}-${i}`}
              className={`hand-tile hand-tile-static${played ? " held-played" : ""}${chose && !thinking && !played ? " held-passed" : ""}`}
              aria-label={`Tile ${i + 1}${played ? ", played" : ""}`}
            >
              <TileThumb ports={played ? rotate(h.ports, chose!.rotation) : h.ports} size={64} />
            </div>
          );
        })}
      </div>
      <p className={`hand-note${thinking ? " held-thinking" : ""}`} aria-live="polite">{note}</p>
    </section>
  );
}
