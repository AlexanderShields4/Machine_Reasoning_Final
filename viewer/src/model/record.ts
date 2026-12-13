/**
 * A saved game. Only decisions are stored; the viewer replays everything else.
 * The square a tile goes on is never stored: by the rules it is always the
 * empty square in front of the player who placed it.
 */
export interface GameRecord {
  version: 1;
  title?: string;
  players: PlayerInfo[];
  start: StartPoint[];
  moves: Move[];
}

export interface PlayerInfo {
  id: string;
  name: string;
  /** Which agent played this side, e.g. "random", "greedy", "minimax". */
  agent: string;
}

export interface StartPoint {
  player: string;
  /** Square 0-35 on the board edge. */
  space: number;
  /** Port 0-7 that faces off the board. */
  port: number;
}

export interface Move {
  player: string;
  /** Tile id 0-34: line order in src/tsuro/tileArray.txt. */
  tile: number;
  /** Quarter turns 0-3, applied with the tileArray.txt rotation rule. */
  rotation: number;
  /** Optional: the tile ids the player held and chose from (shown in Replay). */
  hand?: number[];
}
