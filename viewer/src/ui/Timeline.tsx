import { IconBack, IconEnd, IconForward, IconPause, IconPlay, IconStart } from "./icons";

interface Props {
  turn: number;
  last: number;
  playing: boolean;
  speed: number;
  onTurn: (t: number) => void;
  onPlaying: (p: boolean) => void;
  onSpeed: (s: number) => void;
}

export const SPEEDS = [0.5, 1, 2, 4];

export function Timeline({ turn, last, playing, speed, onTurn, onPlaying, onSpeed }: Props) {
  const pct = last ? (turn / last) * 100 : 0;
  return (
    <div className="timeline">
      <div className="transport" role="group" aria-label="Playback">
        <button className="ctl" onClick={() => onTurn(0)} disabled={turn === 0} aria-label="First move" title="First move (Home)"><IconStart /></button>
        <button className="ctl" onClick={() => onTurn(turn - 1)} disabled={turn === 0} aria-label="Previous move" title="Previous move (←)"><IconBack /></button>
        <button
          className="ctl ctl-play"
          onClick={() => onPlaying(!playing)}
          disabled={last === 0}
          aria-label={playing ? "Pause" : "Play"}
          title={playing ? "Pause (space)" : "Play (space)"}
        >
          {playing ? <IconPause /> : <IconPlay />}
        </button>
        <button className="ctl" onClick={() => onTurn(turn + 1)} disabled={turn === last} aria-label="Next move" title="Next move (→)"><IconForward /></button>
        <button className="ctl" onClick={() => onTurn(last)} disabled={turn === last} aria-label="Last move" title="Last move (End)"><IconEnd /></button>
      </div>

      <div className="scrub">
        <input
          type="range"
          min={0}
          max={last}
          step={1}
          value={turn}
          onChange={(e) => onTurn(Number(e.target.value))}
          aria-label="Move"
          aria-valuetext={turn === 0 ? "Start" : `Move ${turn} of ${last}`}
          style={{ ["--pct" as string]: `${pct}%` }}
        />
        <div className="ticks" aria-hidden="true">
          {Array.from({ length: last + 1 }, (_, i) => (
            <span key={i} className={i <= turn ? "on" : ""} />
          ))}
        </div>
      </div>

      <p className="counter">
        {turn === 0 ? "Start" : <>Move <strong>{turn}</strong> of {last}</>}
      </p>

      <label className="speed">
        <span className="visually-hidden">Playback speed</span>
        <select value={speed} onChange={(e) => onSpeed(Number(e.target.value))}>
          {SPEEDS.map((s) => (
            <option key={s} value={s}>{s}×</option>
          ))}
        </select>
      </label>
    </div>
  );
}
