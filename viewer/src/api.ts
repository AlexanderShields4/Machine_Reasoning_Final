/**
 * Calls to the Python game server (server/server.py). Python is the referee:
 * it applies the rules and plays the bot. The viewer only draws what it sends back.
 */
import type { GameRecord } from "./model/record";

export interface HandTile {
  /** Id from tileArray.txt. */
  tile: number;
  /** Unrotated. */
  ports: number[];
}

export interface BotMove {
  /** Move number in the record (1 = first move). */
  turn: number;
  /** The tiles it chose from. */
  hand: HandTile[];
  handIndex: number;
  rotation: number;
}

export interface ServerState {
  phase: "none" | "start" | "your_turn" | "over";
  /** Agents the bot can be. */
  agents?: string[];
  record?: GameRecord;
  /** Free edge points while choosing a start: [square, port]. */
  startSpots?: [number, number][];
  /** Your tiles. */
  hand?: HandTile[];
  /** The bot: its agent, its tiles (hidden in the real game) and its last move. */
  bot?: { agent: string; hand: HandTile[]; lastMove: BotMove | null };
  bag?: number;
  result?: { kind: "playing" } | { kind: "win"; winner: string } | { kind: "draw" };
  /** Where Python says each marker is. */
  players?: { id: string; alive: boolean; at: [number, number] }[];
}

export class ServerError extends Error {
  constructor(message: string, readonly offline = false) {
    super(message);
  }
}

async function call(path: string, body?: object): Promise<ServerState> {
  let res: Response;
  try {
    res = await fetch(`/api/${path}`, body === undefined ? {} : {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
  } catch {
    throw new ServerError("The game server isn't running.", true);
  }
  // When Python isn't running, the dev server answers with an error page, not JSON.
  const data = (await res.json().catch(() => null)) as (ServerState & { error?: string }) | null;
  if (!data) throw new ServerError("The game server isn't running.", true);
  if (!res.ok) throw new ServerError(data.error ?? `The game server answered with error ${res.status}.`);
  return data;
}

export const api = {
  state: () => call("state"),
  newGame: (agent?: string) => call("new", agent ? { agent } : {}),
  start: (space: number, port: number) => call("start", { space, port }),
  move: (handIndex: number, rotation: number) => call("move", { hand_index: handIndex, rotation }),
};
