import type { GameState } from "../model/engine";
import type { PlayerInfo } from "../model/record";

interface Props {
  info: PlayerInfo;
  color: string;
  states: GameState[];
  turn: number;
}

export function PlayerCard({ info, color, states, turn }: Props) {
  const now = states[turn]!;
  const me = now.players.find((p) => p.id === info.id)!;
  const outOn = me.alive ? null : states.findIndex((s) => !s.players.find((p) => p.id === info.id)!.alive);
  const won = now.result.kind === "win" && now.result.winner === info.id;
  const tied = now.result.kind === "draw";

  let status = "On the board";
  if (won) status = "Winner";
  else if (tied) status = me.alive ? "Tied, all tiles placed" : `Out on move ${outOn}, tied`;
  else if (!me.alive) status = `Out on move ${outOn}`;

  return (
    <article className={`player${me.alive ? "" : " player-out"}${won ? " player-won" : ""}`} style={{ ["--marker" as string]: color }}>
      <svg className="player-swatch" viewBox="-14 -14 28 28" width="28" height="28" aria-hidden="true">
        <circle r={11} className="swatch-body" />
        <circle r={3.2} className="swatch-core" />
      </svg>
      <div className="player-text">
        <div className="player-head">
          <h2>{info.name}</h2>
          <span className="agent" title="Agent that played this side">{info.agent}</span>
        </div>
        <p className="player-status">{status}</p>
        <p className="player-meta">
          {me.trail.length === 1 ? "Travelled 1 tile" : `Travelled ${me.trail.length} tiles`}
        </p>
      </div>
    </article>
  );
}
