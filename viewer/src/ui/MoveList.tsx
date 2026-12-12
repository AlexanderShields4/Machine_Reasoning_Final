import { useEffect, useRef } from "react";
import type { GameState } from "../model/engine";
import { squareName } from "../model/ports";
import type { GameRecord } from "../model/record";
import { TileThumb } from "./TileThumb";

interface Props {
  record: GameRecord;
  states: GameState[];
  turn: number;
  colors: Record<string, string>;
  onSelect: (turn: number) => void;
}

const nameOf = (record: GameRecord, id: string) => record.players.find((p) => p.id === id)?.name ?? id;

function note(record: GameRecord, before: GameState, after: GameState): string {
  const fell = after.players.filter((p) => !p.alive && before.players.find((q) => q.id === p.id)!.alive);
  const moved = Object.keys(after.fresh);
  if (fell.length === 2) return "Both out";
  if (fell.length === 1) return `${nameOf(record, fell[0]!.id)} out`;
  if (after.result.kind === "draw") return "All tiles placed";
  if (moved.length === 2) return "Moves both";
  return "";
}

export function MoveList({ record, states, turn, colors, onSelect }: Props) {
  const active = useRef<HTMLButtonElement>(null);
  const list = useRef<HTMLElement>(null);

  // Keep the current move in view by scrolling the list only, never the page.
  useEffect(() => {
    const el = active.current;
    const box = list.current;
    if (!el || !box) return;
    const top = el.offsetTop - box.offsetTop;
    if (top < box.scrollTop) box.scrollTop = top - 8;
    else if (top + el.offsetHeight > box.scrollTop + box.clientHeight) box.scrollTop = top + el.offsetHeight - box.clientHeight + 8;
  }, [turn]);

  return (
    <nav className="moves" aria-label="Moves" ref={list}>
      <ol>
        <li>
          <button ref={turn === 0 ? active : undefined} className="move" aria-current={turn === 0 ? "step" : undefined} onClick={() => onSelect(0)}>
            <span className="move-n" />
            <span className="move-start">Start</span>
            <span className="move-note">
              {states[0]!.players.map((p) => `${nameOf(record, p.id)} ${squareName(p.start.sq)}`).join(", ")}
            </span>
          </button>
        </li>
        {record.moves.map((m, i) => {
          const after = states[i + 1]!;
          const n = i + 1;
          return (
            <li key={n}>
              <button ref={turn === n ? active : undefined} className="move" aria-current={turn === n ? "step" : undefined} onClick={() => onSelect(n)}>
                <span className="move-n">{n}</span>
                <span className="move-chip" style={{ background: colors[m.player] }} aria-label={nameOf(record, m.player)} />
                <TileThumb ports={after.board[after.lastPlaced!]!.ports} />
                <span className="move-sq">{squareName(after.lastPlaced!)}</span>
                <span className="move-note">{note(record, states[i]!, after)}</span>
              </button>
            </li>
          );
        })}
      </ol>
    </nav>
  );
}
