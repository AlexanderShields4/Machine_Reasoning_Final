import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { RecordError, replay } from "../model/engine";
import { TILES } from "../model/tiles";
import type { GameRecord } from "../model/record";
import { Board } from "../render/Board";
import { HeldTiles } from "./HeldTiles";
import { IconTheme } from "./icons";
import { MoveList } from "./MoveList";
import { PlayerCard } from "./PlayerCard";
import { PlayView } from "./PlayView";
import { Timeline } from "./Timeline";

const params = new URLSearchParams(location.search);

const demos = Object.entries(
  import.meta.glob<GameRecord>("../demo/*.json", { eager: true, import: "default" }),
)
  .map(([path, record]) => ({ key: path.split("/").pop()!.replace(".json", ""), record }))
  .sort((a, b) => a.key.localeCompare(b.key, undefined, { numeric: true }));

const COLORS = ["var(--p1)", "var(--p2)"];
const SECONDS_PER_MOVE = 1.1;

type Loaded = { key: string; title: string; record: GameRecord };
type Mode = "replay" | "play";

export function App() {
  // Opens on Play; a link to a saved game (?game=...) or ?mode=replay opens Replay.
  const [mode, setMode] = useState<Mode>(() =>
    params.get("mode") === "replay" || params.has("game") ? "replay" : "play",
  );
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

  // Keep the address shareable: ?game=<saved game>&move=<n> in Replay, plain address in Play
  useEffect(() => {
    if (mode === "play") {
      history.replaceState(null, "", location.pathname);
      return;
    }
    const q = new URLSearchParams();
    if (!demos.some((d) => d.key === game.key)) {
      history.replaceState(null, "", "?mode=replay");
      return;
    }
    q.set("game", game.key);
    if (turn) q.set("move", String(turn));
    else q.delete("move");
    history.replaceState(null, "", `?${q}`);
  }, [mode, game, turn]);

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

  // Keyboard: arrows step, space plays, Home/End jump (replay mode only)
  useEffect(() => {
    if (mode === "play") return;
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
  }, [mode, turn, last, setTurn]);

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

  // Tiles of whoever made the move on screen (or is about to, at the start), if the file has them
  const heldMove = game.record.moves[Math.max(turn - 1, 0)];
  const held = heldMove?.hand && {
    player: game.record.players.find((p) => p.id === heldMove.player)!,
    hand: heldMove.hand.map((id) => ({ tile: id, ports: [...TILES[id]!] })),
    chose: turn > 0 ? { handIndex: heldMove.hand.indexOf(heldMove.tile), rotation: heldMove.rotation } : null,
  };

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
        <div className="top-title">
          <h1>Tsuro</h1>
          <div className="modes" role="group" aria-label="Mode">
            {(["play", "replay"] as const).map((m) => (
              <button
                key={m}
                className="mode"
                aria-pressed={mode === m}
                onClick={() => {
                  setPlaying(false);
                  setMode(m);
                }}
              >
                {m === "play" ? "Play" : "Replay"}
              </button>
            ))}
          </div>
        </div>
        <div className="top-actions">
          {mode === "replay" && (
            <>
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
            </>
          )}
          <button className="btn btn-icon" onClick={toggleTheme} aria-label="Switch light or dark theme" title="Switch theme">
            <IconTheme />
          </button>
        </div>
      </header>

      {mode === "play" && (
        <PlayView
          onOpenReplay={(record) => {
            load({ key: "play:last", title: "Your game against the bot", record });
            setMode("replay");
          }}
        />
      )}

      {mode === "replay" && error && (
        <p className="error" role="alert">
          {error}
          <button className="btn-link" onClick={() => setError(null)}>Dismiss</button>
        </p>
      )}

      {mode === "replay" && (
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
            {held && (
              <HeldTiles
                title={`${held.player.name}'s tiles`}
                agent={held.player.agent}
                hand={held.hand}
                color={colors[held.player.id]!}
                chose={held.chose}
                idle="About to play"
              />
            )}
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
      )}
    </div>
  );
}
