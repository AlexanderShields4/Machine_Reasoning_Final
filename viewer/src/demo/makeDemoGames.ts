/**
 * Plays a few games between simple TypeScript agents and writes them as GameRecord JSON.
 * Stand-in data for the viewer until the Python agents write their own records.
 * Run: npm run demo
 */
import { writeFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { replay } from "../model/engine";
import { EDGE_POINTS } from "../model/ports";
import type { GameRecord, Move } from "../model/record";
import { TILES } from "../model/tiles";

type Agent = "random" | "greedy";

function rng(seed: number) {
  return () => {
    seed = (seed + 0x6d2b79f5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function play(seed: number, agents: [Agent, Agent], title: string): GameRecord {
  const rand = rng(seed);
  const pick = <T,>(xs: T[]) => xs[Math.floor(rand() * xs.length)]!;
  const deck = TILES.map((_, i) => i).sort(() => rand() - 0.5);
  const ids = ["p1", "p2"];
  const hands: number[][] = [deck.splice(0, 3), deck.splice(0, 3)];
  const first = pick([...EDGE_POINTS]);
  const second = pick(EDGE_POINTS.filter(([s, p]) => s !== first[0] || p !== first[1]));
  const record: GameRecord = {
    version: 1,
    title,
    players: agents.map((agent, i) => ({ id: ids[i]!, name: `Player ${i + 1}`, agent })),
    start: [first, second].map(([space, port], i) => ({ player: ids[i]!, space, port })),
    moves: [],
  };

  for (let turn = 0; ; turn++) {
    const states = replay(record);
    const now = states[states.length - 1]!;
    if (now.result.kind !== "playing") break;
    const me = turn % 2;
    if (!now.players[me]!.alive) continue;
    const hand = hands[me]!;
    if (hand.length === 0) break;

    const options = hand.flatMap((tile) => [0, 1, 2, 3].map((rotation): Move => ({ player: ids[me]!, tile, rotation })));
    const scored = options.map((move) => {
      const after = replay({ ...record, moves: [...record.moves, move] }).at(-1)!;
      const self = after.players[me]!;
      const opp = after.players[1 - me]!;
      const gained = self.trail.length - now.players[me]!.trail.length;
      return { move, safe: self.alive, score: (self.alive ? 0 : -100) + (opp.alive ? 0 : 50) + gained };
    });
    // Rule: you may not send yourself off the board unless every option does.
    const legal = scored.some((s) => s.safe) ? scored.filter((s) => s.safe) : scored;
    const chosen = agents[me] === "random"
      ? pick(legal)
      : legal.reduce((best, s) => (s.score > best.score ? s : best));

    record.moves.push(chosen.move);
    hand.splice(hand.indexOf(chosen.move.tile), 1);
    if (deck.length) hand.push(deck.shift()!);
  }
  return record;
}

export { play };
const out = (name: string) => fileURLToPath(new URL(`./${name}.json`, import.meta.url));
const games: [string, GameRecord][] = [
  ["greedy-vs-random", play(2, ["greedy", "random"], "Greedy vs random")],
  ["greedy-vs-greedy", play(1, ["greedy", "greedy"], "Greedy vs greedy")],
  ["random-vs-random", play(9, ["random", "random"], "Random vs random")],
];
if (!process.env.NO_WRITE) for (const [name, record] of games) {
  writeFileSync(out(name), JSON.stringify(record, null, 1) + "\n");
  const end = replay(record).at(-1)!;
  console.log(name, record.moves.length, "moves,", end.result);
}
