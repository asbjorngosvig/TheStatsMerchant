import type { ReactNode } from "react"
import { format } from "../lib/format"
import { tierOf, type Tier } from "../lib/tiers"

/** A number in the colour of its tier. The middle tiers are plain, so that good and bad ones stand out.
 *  The `better` of two is the heaviest. */
export function Rated({ percentile, tier = tierOf(percentile), better = false, children }: { percentile?: number | null; tier?: Tier; better?: boolean; children: ReactNode }) {
  if (!tier) return <>{children}</>
  const fontWeight = better ? 800 : tier.name === "S+" ? "var(--weight-top)" : tier.from >= 70 ? undefined : tier.name === "F" ? "var(--weight-low)" : "var(--weight-middle)"
  return <span className={tier.from >= 70 ? "font-bold" : ""} style={{ color: tier.text, fontWeight }}>{children}</span>
}

const signColor = (sign: string) => (/^[+W]/.test(sign) ? "text-good" : /^[−L]/.test(sign) ? "text-bad" : "")

/** A difference: green above zero and red below it, judged by what is shown, so 0.0 is neither. `whole` is for points in a game. */
export function Signed({ value, whole = false }: { value: unknown; whole?: boolean }) {
  const text = format(value, "signed")
  return <span className={`font-bold ${signColor(text)}`}>{whole ? text.replace(".0", "") : text}</span>
}

/** Wins or losses in a row, such as "W 4", in the colours of a win and a loss. */
export const Streak = ({ text }: { text: string }) => <span className={`font-bold ${signColor(text)}`}>{text}</span>
