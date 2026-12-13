import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { api, ServerError, type ServerState } from "../api";
import { follow, replay, type GameState } from "../model/engine";
import type { GameRecord } from "../model/record";
import { rotate } from "../model/tiles";
import { Board, type Preview } from "../render/Board";
import { squareAtScreen } from "../render/geometry";
import { HeldTiles } from "./HeldTiles";
import { Hand } from "./Hand";
import { MoveList } from "./MoveList";
import { PlayerCard } from "./PlayerCard";
import { TileThumb } from "./TileThumb";

const COLORS = ["var(--p1)", "var(--p2)"];
const PACE = 0.32; // seconds per tile travelled while animating
const BOT_DELAY = 750; // ms between your move and the bot's
const SERVER_COMMAND = "uv run python server/server.py";
const DRAG_THRESHOLD = 6; // px the pointer must move before a press counts as a drag

/** What each agent in src/tsuro/agents.py does, for the intro. */
const AGENT_NOTES: Record<string, string> = {
  random: "plays a random tile and rotation each turn",
  safe: "plays randomly, but never sends itself off the board when another move keeps it on",
};

interface Drag {
  index: number;
  startX: number;
  startY: number;
  x: number;
  y: number;
  moved: boolean;
  /** Over the square in front of your marker, the only place a tile can go. */
  over: boolean;
}

/** Before both markers are placed there is nothing to replay: an empty board. */
const EMPTY: GameState = {
  turn: 0,
  board: Array(36).fill(null),
  players: [],
  lastPlaced: null,
  fresh: {},
  result: { kind: "playing" },
};

/** Replay as far as the viewer's rules allow; report where they stop agreeing with the record. */
function safeReplay(record: GameRecord): { states: GameState[]; problem: string | null } {
  if (record.start.length < 2) return { states: [EMPTY], problem: null };
  try {
    return { states: replay(record), problem: null };
  } catch (e) {
    let states: GameState[] = [];
    for (let n = 0; n <= record.moves.length; n++) {
      try {
        states = replay({ ...record, moves: record.moves.slice(0, n) });
      } catch {
        break;
      }
    }
    return { states, problem: e instanceof Error ? e.message : String(e) };
  }
}

/** Python is the referee. Say so if its marker positions differ from the viewer's replay. */
function disagreement(state: GameState, server: ServerState, record: GameRecord): string | null {
  for (const py of server.players ?? []) {
    const mine = state.players.find((p) => p.id === py.id);
    if (!mine) continue;
    const samePlace = !py.alive || (mine.at.sq === py.at[0] && mine.at.port === py.at[1]);
    if (mine.alive !== py.alive || !samePlace) {
      const name = record.players.find((p) => p.id === py.id)?.name ?? py.id;
      return `Python and the viewer disagree about where ${name} is${py.alive ? "" : " (Python says out)"}. The game follows Python. This is the loop-back bug in add_tile in board.py.`;
    }
  }
  return null;
}

export function PlayView({ onOpenReplay }: { onOpenReplay: (record: GameRecord) => void }) {
  const [server, setServer] = useState<ServerState | null>(null);
  const [offline, setOffline] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [selected, setSelected] = useState(0);
  const [rotation, setRotation] = useState(0);
  // The bot for the next new game; until you pick one, the server's default
  const [pickedAgent, setPickedAgent] = useState<string | null>(null);
  // Which move the board shows; moves arrive together but are drawn one after the other.
  const [view, setView] = useState({ turn: 0, prev: 0 });
  const movesShown = useRef(0);
  const timers = useRef<number[]>([]);

  const show = useCallback((next: ServerState, fresh: boolean) => {
    timers.current.forEach(clearTimeout);
    timers.current = [];
    const total = next.record?.moves.length ?? 0;
    const from = fresh || total < movesShown.current ? total : movesShown.current;
    if (from === total) setView({ turn: total, prev: total });
    for (let k = from + 1; k <= total; k++) {
      const id = window.setTimeout(() => setView({ turn: k, prev: k - 1 }), (k - from - 1) * BOT_DELAY);
      timers.current.push(id);
    }
    movesShown.current = total;
    setServer(next);
    setSelected(0);
    setRotation(0);
  }, []);

  const run = useCallback(
    async (request: () => Promise<ServerState>, fresh = false) => {
      setBusy(true);
      setError(null);
      try {
        show(await request(), fresh);
        setOffline(false);
      } catch (e) {
        if (e instanceof ServerError && e.offline) setOffline(true);
        else setError(e instanceof Error ? e.message : String(e));
      } finally {
        setBusy(false);
      }
    },
    [show],
  );

  // Pick up a game already running on the server, or start one.
  const connect = useCallback(
    () =>
      run(async () => {
        const s = await api.state();
        return s.phase === "none" ? api.newGame() : s;
      }, true),
    [run],
  );

  useEffect(() => {
    void connect();
    return () => timers.current.forEach(clearTimeout);
  }, [connect]);

  const record = server?.record;
  const { states, problem } = useMemo(
    () => (record ? safeReplay(record) : { states: [] as GameState[], problem: null }),
    [record],
  );
  const latest = states.length - 1;
  const turn = Math.min(view.turn, latest);
  const state = states[turn];
  const caughtUp = turn === latest;
  const phase = server?.phase ?? "none";
  const hand = server?.hand ?? [];
  const canPlay = phase === "your_turn" && caughtUp && !busy;
  const colors = useMemo(
    () => Object.fromEntries((record?.players ?? []).map((p, i) => [p.id, COLORS[i]!])),
    [record],
  );
  const me = state?.players[0];
  const botAgent = server?.bot?.agent ?? "random";
  const nextAgent = pickedAgent ?? botAgent;
  const newGame = () => void run(() => api.newGame(nextAgent), true);
  const pickAgent = (agent: string) => {
    setPickedAgent(agent);
    // Nothing played yet: switch bots right away
    if (phase === "start") void run(() => api.newGame(agent), true);
  };

  // Where the chosen tile would take every marker facing that square.
  const { preview, out } = useMemo((): { preview: Preview | null; out: string[] } => {
    if (!canPlay || !state || !me?.alive || !hand[selected]) return { preview: null, out: [] };
    const ports = rotate(hand[selected]!.ports, rotation);
    const sq = me.at.sq;
    const board = [...state.board];
    board[sq] = { id: hand[selected]!.tile, rotation, ports };
    const moved = state.players
      .filter((p) => p.alive && p.at.sq === sq)
      .map((p) => ({ id: p.id, color: colors[p.id]!, ...follow(board, p.at) }));
    return {
      preview: { sq, ports, color: colors[me.id]!, paths: moved },
      out: moved.filter((p) => p.out).map((p) => p.id),
    };
  }, [canPlay, state, me, hand, selected, rotation, colors]);

  const warning = !preview
    ? null
    : out.length === 2
      ? "This tile sends both of you off the board: a draw."
      : out.includes(me!.id)
        ? "This tile sends you off the board."
        : out.length === 1
          ? "This tile sends the bot off the board."
          : null;

  const place = useCallback(() => {
    if (canPlay) void run(() => api.move(selected, rotation));
  }, [canPlay, run, selected, rotation]);

  // Drag a tile from your hand onto the square in front of your marker; letting go there plays it.
  const svgRef = useRef<SVGSVGElement>(null);
  const [drag, setDrag] = useState<Drag | null>(null);
  const dragRef = useRef<Drag | null>(null);
  const rotationRef = useRef(rotation);
  rotationRef.current = rotation;
  const target = me?.alive ? me.at.sq : null;

  const startDrag = (index: number, e: React.PointerEvent<HTMLButtonElement>) => {
    if (!canPlay || e.button !== 0) return;
    e.preventDefault(); // no text selection or native image drag
    e.currentTarget.focus();
    if (index !== selected) setSelected(index);
    const d = { index, startX: e.clientX, startY: e.clientY, x: e.clientX, y: e.clientY, moved: false, over: false };
    dragRef.current = d;
    setDrag(d);
  };

  const dragging = drag !== null;
  useEffect(() => {
    if (!dragging) return;
    const move = (e: PointerEvent) => {
      const d = dragRef.current;
      if (!d) return;
      const moved = d.moved || Math.hypot(e.clientX - d.startX, e.clientY - d.startY) > DRAG_THRESHOLD;
      const sq = svgRef.current ? squareAtScreen(svgRef.current, e.clientX, e.clientY) : null;
      const next = { ...d, x: e.clientX, y: e.clientY, moved, over: moved && sq !== null && sq === target };
      dragRef.current = next;
      setDrag(next);
    };
    const end = (e: PointerEvent) => {
      const d = dragRef.current;
      dragRef.current = null;
      setDrag(null);
      if (e.type === "pointerup" && d?.moved && d.over) {
        void run(() => api.move(d.index, rotationRef.current));
      }
    };
    window.addEventListener("pointermove", move);
    window.addEventListener("pointerup", end);
    window.addEventListener("pointercancel", end);
    return () => {
      window.removeEventListener("pointermove", move);
      window.removeEventListener("pointerup", end);
      window.removeEventListener("pointercancel", end);
    };
  }, [dragging, target, run]);

  // Keys: 1-3 pick a tile, Q and E rotate, Enter places.
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (!canPlay || (e.target as HTMLElement).closest("input, select, textarea")) return;
      const n = Number(e.key);
      if (n >= 1 && n <= hand.length) setSelected(n - 1);
      else if (e.key === "q" || e.key === "Q") setRotation((r) => (r + 1) % 4);
      else if (e.key === "e" || e.key === "E") setRotation((r) => (r + 3) % 4);
      else if (e.key === "Enter" && !(e.target as HTMLElement).closest("button")) place();
      else return;
      e.preventDefault();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [canPlay, hand.length, place]);

  if (offline) {
    return (
      <main className="layout layout-single">
        <section className="offline">
          <h2>The game server isn't running</h2>
          <p>Play mode needs the Python game server. Start it from the project folder in another terminal:</p>
          <pre><code>{SERVER_COMMAND}</code></pre>
          <button className="btn btn-primary" onClick={() => void connect()} disabled={busy}>
            Try again
          </button>
        </section>
      </main>
    );
  }

  if (!record || !state) {
    return (
      <main className="layout layout-single">
        <p className="loading">{error ?? "Connecting to the game server…"}</p>
      </main>
    );
  }

  const result = server?.result;
  const nameOf = (id: string) => record.players.find((p) => p.id === id)?.name ?? id;
  const resultText =
    result?.kind === "win" ? `${nameOf(result.winner)} wins.` : result?.kind === "draw" ? "Draw." : "";
  const drawing = record.moves[turn]?.player; // move being drawn right now, if any
  const status =
    phase === "start"
      ? "Pick a start point: click a dot on the edge of the board."
      : !caughtUp
        ? drawing === record.players[1]?.id ? "The bot is playing…" : "Placing your tile…"
        : phase === "over"
          ? resultText
          : busy
            ? "The bot is playing…"
            : "Your turn. Choose a tile and a rotation, then place it.";
  const mismatch = caughtUp && server ? disagreement(state, server, record) : null;

  const dragged = drag?.moved ? hand[drag.index] : undefined;

  // The bot's tiles: what it is choosing from while its move is on the way, then what it played
  const lastBot = server?.bot?.lastMove;
  const botView = !server?.bot
    ? null
    : lastBot && turn === lastBot.turn - 1 && !caughtUp
      ? { hand: lastBot.hand, chose: null, thinking: true }
      : lastBot && turn >= lastBot.turn
        ? { hand: lastBot.hand, chose: lastBot, thinking: false }
        : { hand: server.bot.hand, chose: null, thinking: false };

  return (
    <main className={`layout${dragging ? " is-dragging" : ""}`}>
      {dragged && drag && (
        <div className={`drag-ghost${drag.over ? " drag-ghost-over" : ""}`} style={{ left: drag.x, top: drag.y }} aria-hidden="true">
          <TileThumb ports={rotate(dragged.ports, rotation)} size={88} />
        </div>
      )}
      <section className="stage" aria-label="Board">
        <Board
          state={state}
          colors={colors}
          placedBy={turn > 0 ? record.moves[turn - 1]!.player : null}
          animate={view.turn === view.prev + 1}
          pace={PACE}
          label={phase === "start" ? "Empty board. Choose a start point." : `Board after move ${turn}`}
          startSpots={phase === "start" && !busy ? server?.startSpots : undefined}
          onPickStart={(sq, port) => void run(() => api.start(sq, port))}
          preview={preview}
          dropReady={drag?.over ?? false}
          svgRef={svgRef}
        />
        <div className="playbar">
          <p aria-live="polite">{status}</p>
          <div className="playbar-actions">
            <label className="bot-pick">
              Bot
              <select value={nextAgent} onChange={(e) => pickAgent(e.target.value)} disabled={busy}>
                {(server?.agents ?? [botAgent]).map((a) => (
                  <option key={a} value={a}>{a}</option>
                ))}
              </select>
            </label>
            {phase !== "over" && (
              <button className="btn" onClick={newGame} disabled={busy}>
                New game
              </button>
            )}
          </div>
        </div>
      </section>

      <aside className="rail">
        {state.players.length === 2 ? (
          <div className="players">
            {record.players.map((p) => (
              <PlayerCard key={p.id} info={p} color={colors[p.id]!} states={states} turn={turn} />
            ))}
          </div>
        ) : (
          <section className="intro">
            <h2>You against the {botAgent} bot</h2>
            <p>
              You play orange and move first. The bot picks a free start point after you, then{" "}
              {AGENT_NOTES[botAgent] ?? "plays its own strategy each turn"}. Change it with the Bot menu below the board.
            </p>
            <p>Each of you holds 3 tiles. After you place one, you draw a new one from the bag.</p>
          </section>
        )}

        {error && <p className="notice" role="alert">{error}</p>}
        {(problem || mismatch) && <p className="notice" role="status">{problem ?? mismatch}</p>}

        {(phase === "your_turn" || (phase === "start" && hand.length > 0)) && (
          <Hand
            hand={hand}
            selected={selected}
            rotation={rotation}
            bag={server?.bag ?? 0}
            disabled={!canPlay}
            warning={warning}
            readOnly={phase === "start"}
            dragging={drag?.moved ? drag.index : null}
            onSelect={setSelected}
            onRotate={(t) => setRotation((r) => (r + t) % 4)}
            onPlace={place}
            onDragStart={startDrag}
          />
        )}

        {botView && state.players.length === 2 && (
          <HeldTiles title="Bot's tiles" agent={botAgent} color={COLORS[1]!} idle="Waiting for its turn" {...botView} />
        )}

        {phase === "over" && caughtUp && (
          <section className="finished">
            <p className="result">{resultText}</p>
            <div className="finished-actions">
              <button className="btn btn-primary" onClick={newGame} disabled={busy}>
                New game
              </button>
              <button className="btn" onClick={() => onOpenReplay(record)}>
                Open in replay
              </button>
            </div>
          </section>
        )}

        {state.players.length === 2 && <MoveList
          record={{ ...record, moves: record.moves.slice(0, latest) }}
          states={states}
          turn={turn}
          colors={colors}
        />}
      </aside>
    </main>
  );
}
