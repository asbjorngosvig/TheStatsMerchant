/** Where each percentile colour starts, best first. `color` is for bars, `text` for numbers. */
export const TIERS = [
  { name: "S+", from: 97, color: "var(--tier-top)", text: "var(--text-top)" }, { name: "S", from: 90, color: "var(--tier-s)", text: "var(--text-s)" },
  { name: "A", from: 70, color: "var(--tier-a)", text: "var(--text-a)" }, { name: "B", from: 50, color: "var(--tier-b)", text: "var(--text-b)" },
  { name: "C", from: 40, color: "var(--tier-c)", text: "var(--text-c)" }, { name: "D", from: 30, color: "var(--tier-d)", text: "var(--text-d)" },
  { name: "F", from: 0, color: "var(--tier-f)", text: "var(--text-f)" },
] as const
export type Tier = (typeof TIERS)[number]

/** Round the percentile as it is shown. */
export const tierOf = (value: number | null | undefined): Tier | undefined =>
  value == null ? undefined : TIERS.find((t) => Math.round(value) >= t.from)
