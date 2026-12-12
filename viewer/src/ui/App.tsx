import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { RecordError, replay } from "../model/engine";
import type { GameRecord } from "../model/record";
import { Board } from "../render/Board";
import { IconTheme } from "./icons";
import { MoveList } from "./MoveList";
import { PlayerCard } from "./PlayerCard";
import { Timeline } from "./Timeline";

const ORDER = ["greedy-vs-random", "greedy-vs-greedy", "random-vs-random"];
const params = new URLSearchParams(location.search);

const demos = Object.entries(
  import.meta.glob<GameRecord>("../demo/*.json", { eager: true, import: "default" }),
)
  .map(([path, record]) => ({ key: path.split("/").pop()!.replace(".json", ""), record }))
  .sort((a, b) => ORDER.indexOf(a.key) - ORDER.indexOf(b.key));

const COLORS = ["var(--p1)", "var(--p2)"];
const SECONDS_PER_MOVE = 1.1;

type Loaded = { key: string; title: string; record: GameRecord };

export function App() {
  const [game, setGame] = useState<Loaded>(() => {
    const d = demos.find((x) => x.key === params.get("game")) ?? demos[0]!;
    return { key: d.key, title: d.record.title ?? d.key, record: d.record };
  });
  const [error, setError] = useState<string | null>(null);
  // Current move and the one shown before it (to animate only single steps forward).
  const [pos, setPos] = useState(() => {
    const t = Number(params.get("move")) || 0;
    return { turn: t, prev: t };
  });
  const { turn, prev: prevTurn } = pos;
  const [playing, setPlaying] = useState(false);
  const [speed, setSpeed] = useState(1);
  const [theme, setTheme] = useState<"light" | "dark" | null>(null);
  const fileInput = useRef<HTMLInputElement>(null);

  const states = useMemo(() => replay(game.record), [game]);
  const last = states.length - 1;
  if (turn > last) setPos({ turn: last, prev: last });

  // Keep the address shareable: ?game=<demo>&move=<n>
  useEffect(() => {
    if (game.key.startsWith("file:")) return;
    const q = new URLSearchParams(location.search);
    q.set("game", game.key);
    if (turn) q.set("move", String(turn));
    else q.delete("move");
    history.replaceState(null, "", `?${q}`);
  }, [game, turn]);

  const setTurn = useCallback(
    (t: number) => {
      const next = Math.max(0, Math.min(last, t));
      setPos((cur) => ({ turn: next, prev: cur.turn }));
    },
    [last],
  );

  const colors = useMemo(
    () => Object.fromEntries(game.record.players.map((p, i) => [p.id, COLORS[i]!])),
    [game],
  );

  // Playback
  useEffect(() => {
    if (!playing) return;
    if (turn >= last) {
      setPlaying(false);
      return;
    }
    const id = window.setTimeout(() => setTurn(turn + 1), (SECONDS_PER_MOVE * 1000) / speed);
    return () => window.clearTimeout(id);
  }, [playing, turn, last, speed, setTurn]);

  // Keyboard: arrows step, space plays, Home/End jump
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      const el = e.target as HTMLElement;
      if (el.closest("input, select, textarea")) return;
      if (e.key === "ArrowRight") setTurn(turn + 1);
      else if (e.key === "ArrowLeft") setTurn(turn - 1);
      else if (e.key === "Home") setTurn(0);
      else if (e.key === "End") setTurn(last);
      else if (e.key === " " && !el.closest("button")) setPlaying((p) => !p && turn < last);
      else return;
      e.preventDefault();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [turn, last, setTurn]);

  useEffect(() => {
    if (theme) document.documentElement.dataset.theme = theme;
  }, [theme]);

  const load = (next: Loaded) => {
    setGame(next);
    setPos({ turn: 0, prev: 0 });
    setPlaying(false);
    setError(null);
  };

  const openFile = async (file: File) => {
    try {
      const record = JSON.parse(await file.text()) as GameRecord;
      replay(record); // validate before showing
      load({ key: `file:${file.name}`, title: record.title ?? file.name, record });
    } catch (e) {
      const why = e instanceof RecordError ? e.message : e instanceof SyntaxError ? "It is not valid JSON." : String(e);
      setError(`Couldn't open ${file.name}. ${why}`);
    }
  };

  const toggleTheme = () => {
    const dark = theme ? theme === "dark" : window.matchMedia("(prefers-color-scheme: dark)").matches;
    setTheme(dark ? "light" : "dark");
  };

  const state = states[turn]!;
  const pace = 0.32 / speed;
  const animate = turn === prevTurn + 1;
  const placedBy = turn > 0 ? game.record.moves[turn - 1]!.player : null;
  const result = state.result;
  const nameOf = (id: string) => game.record.players.find((p) => p.id === id)?.name ?? id;

  return (
    <div
      className="app"
      onDragOver={(e) => e.preventDefault()}
      onDrop={(e) => {
        e.preventDefault();
        const f = e.dataTransfer.files[0];
        if (f) void openFile(f);
      }}
    >
      <header className="top">
        <h1>Tsuro replay</h1>
        <div className="top-actions">
          <label className="picker">
            <span className="visually-hidden">Game</span>
            <select
              value={game.key}
              onChange={(e) => {
                const d = demos.find((x) => x.key === e.target.value);
                if (d) load({ key: d.key, title: d.record.title ?? d.key, record: d.record });
              }}
            >
              {!demos.some((d) => d.key === game.key) && <option value={game.key}>{game.title}</option>}
              {demos.map((d) => (
                <option key={d.key} value={d.key}>{d.record.title ?? d.key}</option>
              ))}
            </select>
          </label>
          <button className="btn" onClick={() => fileInput.current?.click()}>Open game file</button>
          <input
            ref={fileInput}
            type="file"
            accept="application/json,.json"
            hidden
            onChange={(e) => {
              const f = e.target.files?.[0];
              if (f) void openFile(f);
              e.target.value = "";
            }}
          />
          <button className="btn btn-icon" onClick={toggleTheme} aria-label="Switch light or dark theme" title="Switch theme">
            <IconTheme />
          </button>
        </div>
      </header>

      {error && (
        <p className="error" role="alert">
          {error}
          <button className="btn-link" onClick={() => setError(null)}>Dismiss</button>
        </p>
      )}

      <main className="layout">
        <section className="stage" aria-label="Board">
          <Board
            state={state}
            colors={colors}
            placedBy={placedBy}
            animate={animate}
            pace={pace}
            label={`Board after ${turn === 0 ? "setup" : `move ${turn}`}`}
          />
          <Timeline
            turn={turn}
            last={last}
            playing={playing}
            speed={speed}
            onTurn={(t) => {
              setPlaying(false);
              setTurn(t);
            }}
            onPlaying={(p) => {
              if (p && turn >= last) setPos({ turn: 0, prev: 0 });
              setPlaying(p);
            }}
            onSpeed={setSpeed}
          />
        </section>

        <aside className="rail">
          <div className="players">
            {game.record.players.map((p) => (
              <PlayerCard key={p.id} info={p} color={colors[p.id]!} states={states} turn={turn} />
            ))}
          </div>
          <p className="result" aria-live="polite">
            {result.kind === "win" && `${nameOf(result.winner)} wins on move ${turn}.`}
            {result.kind === "draw" && `Draw on move ${turn}.`}
          </p>
          <MoveList
            record={game.record}
            states={states}
            turn={turn}
            colors={colors}
            onSelect={(t) => {
              setPlaying(false);
              setTurn(t);
            }}
          />
        </aside>
      </main>
    </div>
  );
}
