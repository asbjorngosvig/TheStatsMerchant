import type { Row } from "./api"
import { perGame } from "./profile"
import { CATEGORIES, columnOf, columnsOf } from "./stats"

const columns = (stats: string[]) => stats.map((stat) => columnOf("players", stat))
const ALWAYS = columns(["PTS", "REB", "AST", "STOCKS"]), USUAL = columns(["TS_PCT", "BPM"])
export const PICK_PATH = "/pairs"

/** The same pairs in the same order for everyone, so that the first ones quickly get answers from others. */
export type Pairs = {
  season: string; pairs: [number, number][]; players: Row[]
  /** The two stats that change from pair to pair, by the name of the pair. An older API does not send them. */
  stats?: Record<string, string[]>
}
export type Pair = [Row, Row]
export const pairName = ([a, b]: Pair) => [a.id, b.id].sort((x, y) => x - y).join("-")

/** What is shown about both players: four stats always, and two that the API chooses, see backend/nbastats/pairs.py.
 * During a deployment it may be of another version, so without two that are known here the usual ones are shown. */
export function statsOf({ stats }: Pairs, pair: Pair) {
  const all = CATEGORIES.players.flatMap(columnsOf).filter((c) => c.group === "calculated")
  const two = (stats?.[pairName(pair)] ?? []).flatMap((name) => all.find((c) => perGame(c) === name) ?? [])
  return [...ALWAYS, ...(two.length === 2 ? two : USUAL)]
}

/** The first pair that was not seen before, if possible without the players of the last one, on random sides. When all are seen, the one from longest ago. */
export function nextPair({ pairs, players }: Pairs, seen: string[], random = Math.random): Pair | null {
  const by = new Map(players.map((p) => [p.id, p])), last = seen.at(-1)?.split("-") ?? []
  const all = pairs.map((ids) => ids.map((id) => by.get(id))).filter((pair): pair is Pair => pair.every(Boolean))
  const age = (pair: Pair) => seen.lastIndexOf(pairName(pair)), again = (pair: Pair) => pair.some((p) => last.includes(String(p.id)))
  const order = (pair: Pair) => [Number(age(pair) >= 0), Number(again(pair)), age(pair)]
  const [a, b] = all.map((pair) => ({ pair, at: order(pair) })).toSorted((x, y) => x.at[0] - y.at[0] || x.at[1] - y.at[1] || x.at[2] - y.at[2])[0]?.pair ?? []
  return !a || !b ? null : random() < 0.5 ? [a, b] : [b, a]
}

/** How many have picked each player, by id. */
export type Answers = Record<string, number>
export type Split = { answers: Answers; counted: boolean }

/** Saves an answer and gets those of everyone. Without a choice it only gets them. The game goes on without them if it fails. */
export async function sendAnswer(data: Pairs, pair: Pair, choice?: Row): Promise<Split | null> {
  // Answers are counted apart for each two stats. An older API knows only the usual ones, and refuses to be told.
  const stats = data.stats && { stats: statsOf(data, pair).slice(ALWAYS.length).map(perGame) }
  try {
    const answer = await fetch("/api/pairs/answers", { method: "POST", headers: { "Content-Type": "application/json" }, keepalive: true, // also when the visitor leaves
      signal: AbortSignal.timeout(10_000), body: JSON.stringify({ pair: pair.map((p) => p.id), choice: choice?.id ?? null, ...stats }) })
    return answer.ok ? await answer.json() : null
  } catch { return null }
}

/** Number of picks and the pairs seen, the latest last. */
export type Results = { rounds: number; seen: string[] }
const KEY = "pick-a-player", OLD_KEY = "blind-test" // its name until December 2026
const REMEMBERED = 1000 // the pairs of ten weeks for someone who plays all of them
let kept: Results = { rounds: 0, seen: [] } // for browsers that store nothing

/** Only in this browser. Without anything stored, or something that is not ours, it is what was kept since the page opened. */
export function readResults(): Results {
  try {
    const { rounds, seen } = JSON.parse((localStorage.getItem(KEY) ?? localStorage.getItem(OLD_KEY))!)
    const fine = Number.isSafeInteger(rounds) && rounds >= 0 && Array.isArray(seen) && seen.every((s) => /^\d+-\d+$/.test(s))
    return fine ? { rounds, seen } : kept
  } catch {
    return kept
  }
}

export function addResult(pair: Pair): Results {
  const before = readResults() // another tab may have added some
  kept = { rounds: before.rounds + 1, seen: [...before.seen, pairName(pair)].slice(-REMEMBERED) }
  try {
    localStorage.setItem(KEY, JSON.stringify(kept))
    localStorage.removeItem(OLD_KEY)
  } catch { /* only until the page is closed */ }
  return kept
}

/** For the tests. */
export function forgetResults() {
  kept = { rounds: 0, seen: [] }
  try { [KEY, OLD_KEY].forEach((key) => localStorage.removeItem(key)) } catch { /* nothing is stored */ }
}
