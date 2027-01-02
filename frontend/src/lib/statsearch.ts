import { plain } from "./plain"

/** A stat in the search: the short name, the whole name and what it is. */
export type StatOption = { id: string; label: string; name: string; about?: string }

/** The words to compare. "TS%" is "ts pct", so that "TOV" and "TOV%" are not the same, and "C&S" is "cs". */
const words = (text: string) => plain(text.toLowerCase().replaceAll("+/-", " plus minus ").replaceAll("+", " plus ").replaceAll("%", " pct ").replace(/['’&]/g, "")
  .replace(/[^\p{L}\p{M}\p{N}]+/gu, " ")).split(" ").filter(Boolean)
/** Other ways to write some of the words. */
const spelled = (all: string[]) => all.flatMap((w) => (w === "pct" ? [w, "percentage"] : w === "percentage" ? [w, "pct"] : /^threes?$/.test(w) ? [w, "3"] : [w]))

/** What fans call the averages of a game. */
const NICKNAMES: Record<string, string> = { ppg: "pts", rpg: "reb", apg: "ast", spg: "stl", bpg: "blk" }

/** How well a stat fits, from 0 for its exact short name to 6 for a word in the explanation, or null when it does not. */
function rank(s: StatOption, asked: string[]): number | null {
  const whole = asked.join(""), label = words(s.label), short = label.join(""), name = words(s.name).join("")
  if (short === whole) return 0
  if (label.at(-1) === "pct" && label.slice(0, -1).join("") === whole) return 1
  if (name === whole) return 2
  if (short.startsWith(whole)) return 3
  if (name.startsWith(whole)) return 4
  const named = spelled([...label, ...words(s.name)]), all = [...named, ...spelled(words(s.about ?? ""))]
  const fits = (some: string[]) => asked.every((a) => some.some((w) => w.startsWith(a)))
  return fits(named) ? 5 : fits(all) ? 6 : null
}

/** The stats that fit what is typed, the best first. Equally good ones keep their order. */
export function findStats(stats: StatOption[], text: string): StatOption[] {
  const asked = words(text.toLowerCase().replace(/(\S)(\s+per\s+|\s*\/\s*)(game|36(\s*min(ute)?s?)?|100(\s*poss(ession)?s?)?)\s*$/, "$1") // the names are without it
    .replace(/3[\s-]*(pts?|pointers?)(?![a-z])/g, "3 point ")).map((w) => NICKNAMES[w] ?? w) // "3pt" is also written "three-point"
  if (!asked.length) return []
  return stats.flatMap((s) => { const at = rank(s, asked); return at === null ? [] : [{ s, at }] }).sort((a, b) => a.at - b.at).map(({ s }) => s)
}
