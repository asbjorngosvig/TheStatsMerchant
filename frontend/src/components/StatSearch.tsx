import { useEffect, useId, useLayoutEffect, useRef, useState } from "react"
import { findStats, type StatOption } from "../lib/statsearch"

const WIDTH = 320, TALL = 360, GAP = 12

/** A box with the chosen stat. It opens a list of all stats in their categories, and typing searches them.
 *  Without a `value` it adds a stat each time, and has `placeholder` in the box. */
export function StatSearch({ label, placeholder, groups, value, onChange }: {
  label?: string; placeholder?: string; groups: { name: string; stats: StatOption[] }[]; value: string; onChange: (stat: string) => void
}) {
  const id = useId(), box = useRef<HTMLDivElement>(null), input = useRef<HTMLInputElement>(null), list = useRef<HTMLDivElement>(null)
  const [open, setOpen] = useState(false), [text, setText] = useState("")
  const [moved, setMoved] = useState<string | null>(null) // the stat that the arrows or the mouse are at
  const [place, setPlace] = useState({ up: false, right: false, height: TALL })
  const touched = useRef(false), pointed = useRef(false)

  const all = groups.flatMap((g) => g.stats), chosen = all.find((s) => s.id === value), typed = !!text.trim()
  const shown = typed ? [{ name: "", stats: findStats(all, text) }] : groups.filter((g) => g.stats.length)
  const options = shown.flatMap((g) => g.stats)
  const active = options.find((s) => s.id === moved) ?? (typed ? options[0] : chosen), at = active ? options.indexOf(active) : -1
  const listed = open && options.length > 0

  const show = () => { if (!open) { setText(""); setMoved(null); setOpen(true) } }
  const close = () => { setOpen(false); setText("") }
  const pick = (s: StatOption) => { close(); if (s.id !== value) onChange(s.id) }

  // The list stays within the part of the screen that is free, also above the keyboard of a phone.
  useLayoutEffect(() => {
    if (!open) return
    const measure = () => {
      const { left, top, bottom } = box.current!.getBoundingClientRect(), screen = window.visualViewport
      const start = screen?.offsetTop ?? 0, below = start + (screen?.height ?? window.innerHeight) - bottom - GAP, above = top - start - GAP
      const up = below < 200 && above > below
      setPlace({ up, right: left + WIDTH > document.documentElement.clientWidth - GAP, height: Math.max(120, Math.min(TALL, up ? above : below)) })
    }
    measure()
    const targets = [window, window.visualViewport].filter((t) => !!t)
    for (const t of targets) { t.addEventListener("resize", measure); t.addEventListener("scroll", measure) }
    return () => { for (const t of targets) { t.removeEventListener("resize", measure); t.removeEventListener("scroll", measure) } }
  }, [open])

  // The chosen stat is in the middle when the list opens, and the arrows never leave what can be seen. Only the list scrolls, not the page.
  const wasOpen = useRef(false)
  useLayoutEffect(() => {
    const e = list.current, first = !wasOpen.current
    wasOpen.current = listed
    if (!e || pointed.current) return
    const option = e.querySelector<HTMLElement>("[data-active]")
    if (!option || at === 0) e.scrollTop = 0
    else if (first) e.scrollTop = option.offsetTop - (e.clientHeight - option.offsetHeight) / 2
    else e.scrollTop = Math.min(option.offsetTop, Math.max(e.scrollTop, option.offsetTop + option.offsetHeight - e.clientHeight))
  }, [listed, at, text, place.height])

  // The name is selected while the box is closed, so that typing replaces it.
  useEffect(() => { if (!open && document.activeElement === input.current) input.current?.select() }, [open, value])

  return (
    <div className="flex min-w-0 items-center gap-2 max-sm:w-full">
      {label && <label htmlFor={`${id}-box`} className="shrink-0 text-soft max-sm:w-14">{label}</label>}
      <div ref={box} className="relative w-60 min-w-0 max-sm:flex-1" onBlur={(e) => !e.currentTarget.contains(e.relatedTarget) && close()}>
        <input ref={input} id={`${id}-box`} type="text" role="combobox" aria-label={label ? undefined : placeholder} aria-autocomplete="list" aria-haspopup="listbox"
          aria-expanded={listed} aria-controls={listed ? `${id}-list` : undefined} aria-activedescendant={listed && active ? `${id}-${active.id}` : undefined}
          autoComplete="off" autoCorrect="off" autoCapitalize="none" spellCheck={false}
          placeholder={open ? "Search for a stat" : placeholder} value={open ? text : chosen?.name ?? ""}
          className={`control w-full pr-8! text-ellipsis placeholder:text-soft ${open ? "" : "cursor-pointer selection:bg-transparent selection:text-ink"}`}
          onFocus={(e) => e.target.select()} onClick={show}
          onChange={(e) => { pointed.current = false; setOpen(true); setMoved(null); setText(e.target.value) }}
          onKeyDown={(e) => {
            if (e.nativeEvent.isComposing) return
            pointed.current = false
            const step = { ArrowDown: 1, ArrowUp: -1 }[e.key]
            if (e.key === "Escape" && open) { e.preventDefault(); close() }
            else if ((step || e.key === "Enter") && !open) { e.preventDefault(); show() }
            else if (e.key === "Enter" && active) { e.preventDefault(); pick(active) }
            else if (step && options.length) { e.preventDefault(); setMoved(options[at < 0 && step < 0 ? options.length - 1 : (at + step + options.length) % options.length].id) }
          }} />
        <svg viewBox="0 0 12 12" aria-hidden className="pointer-events-none absolute top-1/2 right-3 size-3 -translate-y-1/2" fill="none" stroke="currentColor" strokeWidth="2"><path d="m2 4 4 4 4-4" /></svg>
        {open && (
          <div className={`panel absolute z-40 w-full overflow-hidden shadow-xl sm:w-80 ${place.up ? "bottom-full mb-1" : "top-full mt-1"} ${place.right ? "right-0" : "left-0"}`}
            onMouseDown={(e) => e.preventDefault()} onPointerDown={(e) => { touched.current = e.pointerType === "touch" }}>
            {listed && (
              <div ref={list} id={`${id}-list`} role="listbox" aria-label={label ?? placeholder} tabIndex={-1} className="relative overflow-y-auto overscroll-contain py-1" style={{ maxHeight: place.height }}>
                {shown.map((g, n) => (
                  <div key={g.name} role={g.name ? "group" : "presentation"} aria-labelledby={g.name ? `${id}-group-${n}` : undefined}>
                    {g.name && <div id={`${id}-group-${n}`} role="presentation" className="caps px-3 pt-2.5 pb-1">{g.name}</div>}
                    {g.stats.map((s) => (
                      <div key={s.id} id={`${id}-${s.id}`} role="option" aria-selected={s === chosen} data-active={s === active || undefined} title={s.about}
                        onMouseMove={() => { if (s !== active) { pointed.current = true; setMoved(s.id) } }}
                        onClick={() => { pick(s); if (touched.current) input.current?.blur() /* puts the keyboard of a phone away */ }}
                        className={`flex cursor-pointer items-center justify-between gap-3 px-3 py-1.5 max-sm:py-2.5 ${s === active ? "bg-raised" : ""}`}>
                        <span className={`min-w-0 wrap-break-word ${s === chosen ? "font-bold text-accent" : ""}`}>{s.name}</span>{" "}
                        {s.label !== s.name && <span className="shrink-0 text-soft">{s.label}</span>}
                      </div>
                    ))}
                  </div>
                ))}
              </div>
            )}
            <p role="status" className={options.length ? "" : "px-3 py-2 wrap-break-word text-soft"}>{!options.length && <>No stat called “{text.trim().slice(0, 50)}”. Try a name such as “rebounds” or “TS%”.</>}</p>
          </div>
        )}
      </div>
    </div>
  )
}
