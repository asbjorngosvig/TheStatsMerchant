import { screen, within } from "@testing-library/react"
import userEvent from "@testing-library/user-event"
import { expect, it } from "vitest"
import { choices, nameOf } from "../lib/diagram"
import { findStats } from "../lib/statsearch"
import { address, fake, open } from "./site"

const stats = (kind: "players" | "teams") => choices(kind, () => true).flatMap((g) => g.columns).map((c) => ({ id: c.stat, label: c.label, name: nameOf(c, "total"), about: c.title }))
const found = (text: string, kind: "players" | "teams" = "players") => findStats(stats(kind), text).map((s) => s.label)

it.each([["ts", "TS%"], ["ts%", "TS%"], [" TS % ", "TS%"], ["true shooting", "TS%"], ["True-Shooting perc", "TS%"], ["trüe", "TS%"], ["3p", "3P%"], ["3P%", "3P%"], ["efg", "eFG%"], ["fg", "FG%"],
  ["points", "PTS"], ["points per game", "PTS"], ["minutes per game", "MPG"], ["pts", "PTS"], ["tov", "TOV"], ["tov%", "TOV%"], ["turnover percentage", "TOV%"], ["c&s fga", "C&S FGA"], ["cs fga", "C&S FGA"], ["catch and shoot", "C&S FGA"], ["ws/48", "WS/48"], ["ws48", "WS/48"],
  ["per", "PER"], ["box plus/minus", "BPM"], ["box +/-", "BPM"], ["pullup", "Pull-up FGA"], ["hockey", "2nd AST"]])("finds the stat for %s first", (text, label) => {
  expect(found(text)[0]).toBe(label)
})

it("finds threes however they are written, and has those that are only explained with the word last", () => {
  for (const text of ["three point", "three-point", "3pt", "3 pt", "3-point", "3 pointers"]) expect(found(text), text).toEqual(expect.arrayContaining(["3P%", "3PM", "3PA"]))
  expect(found("3pt%")).toEqual(expect.arrayContaining(["3P%", "Real 3P%"]))
  const threes = found("threes")
  expect(threes).toContain("TS%") // "twos, threes and free throws"
  expect(found("three").indexOf("TS%")).toBeGreaterThan(found("three").indexOf("3PAr"))
})

it("finds both turnovers and their percentage, and every stat by its own short name", () => {
  expect(found("tov").slice(0, 2)).toEqual(["TOV", "TOV%"])
  expect(found("tov%")).not.toContain("TOV")
  for (const kind of ["players", "teams"] as const) for (const s of stats(kind)) expect(found(s.label, kind)[0], s.id).toBe(s.label)
  expect([found("xyzzy"), found("?"), found(" ")]).toEqual([[], [], []])
})

const box = (name = "Across") => screen.getByRole<HTMLInputElement>("combobox", { name })
const options = () => screen.queryAllByRole("listbox").flatMap((l) => within(l).getAllByRole("option")).map((o) => o.textContent) // not those of other choices
const marked = () => document.getElementById(box().getAttribute("aria-activedescendant") ?? "")?.textContent
const ready = async (path = "/diagrams", name = "Across") => { open(path); await screen.findByRole("combobox", { name }) }

it("has every stat in its category, with the chosen one marked, before anything is typed", async () => {
  await ready()
  expect([box().value, box("Up").value, box().getAttribute("aria-expanded")]).toEqual(["Usage rate", "True shooting percentage", "false"])
  await userEvent.click(box())
  expect(box().getAttribute("aria-expanded")).toBe("true")
  const list = screen.getByRole("listbox", { name: "Across" })
  expect(box().getAttribute("aria-controls")).toBe(list.id)
  expect(within(list).getAllByRole("group").map((g) => document.getElementById(g.getAttribute("aria-labelledby")!)!.textContent)).toEqual(choices("players", () => true).map((g) => g.name))
  expect(options()).toHaveLength(stats("players").length)
  expect(within(list).getByRole("option", { selected: true }).textContent).toBe("Usage rate USG%")
  expect(marked()).toBe("Usage rate USG%")
  await userEvent.click(within(list).getByRole("option", { name: "Points PTS" }))
  expect([address, box().value]).toEqual(["/diagrams?x=PTS", "Points"])
  expect(screen.queryByRole("listbox")).toBeNull()
})

it("is used with the keyboard, where Escape, Tab and a click outside keep the old stat", async () => {
  await ready()
  await userEvent.type(box(), "tov{ArrowDown}")
  expect(marked()).toBe("Turnover percentage TOV%")
  await userEvent.keyboard("{ArrowUp}{ArrowUp}")
  expect(marked()).toBe(options().at(-1)) // around the end
  await userEvent.keyboard("{Escape}")
  expect([box().value, address, options()]).toEqual(["Usage rate", "/diagrams", []])
  expect(document.activeElement).toBe(box())
  await userEvent.keyboard("ts") // replaces the name
  expect([box().value, options()[0]]).toEqual(["ts", "True shooting percentage TS%"])
  await userEvent.tab()
  expect([box().value, address, options()]).toEqual(["Usage rate", "/diagrams", []])
  await userEvent.type(box(), "pts")
  await userEvent.click(document.body)
  expect([box().value, address, options()]).toEqual(["Usage rate", "/diagrams", []])
  await userEvent.type(box(), "pts{Enter}")
  expect([box().value, address, options()]).toEqual(["Points", "/diagrams?x=PTS", []])
  await userEvent.keyboard("{ArrowDown}")
  expect(marked()).toBe("Points PTS") // opens at the chosen one
  await userEvent.keyboard("{ArrowDown}{Enter}")
  expect(address).toBe("/diagrams?x=REB")
  await userEvent.type(box(), "usg{Enter}")
  expect(address).toBe("/diagrams") // the default is not in the address
})

it("says so when nothing is called that, and Enter does nothing then", async () => {
  await ready()
  await userEvent.type(box(), "xyzzy{Enter}")
  expect(screen.getByText(/^No stat called “xyzzy”/)).toBeTruthy()
  expect([box().getAttribute("aria-expanded"), address]).toEqual(["false", "/diagrams"])
  await userEvent.clear(box())
  expect(options()).toHaveLength(stats("players").length)
})

it("adds stats to a radar one after the other, without those that are there", async () => {
  await ready("/diagrams?type=radar&stats=PTS,TS_PCT,TOV&ids=11", "Add a stat")
  const add = box("Add a stat")
  expect([add.value, add.placeholder]).toEqual(["", "Add a stat"])
  await userEvent.click(add)
  expect(options()).not.toContain("Points PTS")
  await userEvent.keyboard("{Enter}") // nothing is chosen yet
  expect(address).toBe("/diagrams?type=radar&stats=PTS,TS_PCT,TOV&ids=11")
  await userEvent.keyboard("tov")
  expect(options()).not.toContain("Turnovers TOV")
  await userEvent.clear(add)
  await userEvent.keyboard("ast{Enter}reb{Enter}")
  expect(address).toBe("/diagrams?type=radar&stats=PTS%2CTS_PCT%2CTOV%2CAST%2CREB&ids=11")
  expect(add.value).toBe("")
})

it("searches the stats of a trend and of careers, which have their own", async () => {
  await ready("/diagrams?type=line&ids=11", "Stat")
  await userEvent.type(box("Stat"), "+/-{Enter}")
  expect([box("Stat").value, address]).toEqual(["Plus/minus", "/diagrams?type=line&ids=11&stat=PLUS_MINUS"])
  await userEvent.type(box("Stat"), "drives")
  expect(options()).toEqual([])
  fake.replies["/api/careers"] = { players: [], unfinished: null }
  await userEvent.click(screen.getByRole("tab", { name: "Careers" }))
  await userEvent.type(box("Stat"), "drives")
  expect(options()).toEqual([])
  await userEvent.clear(box("Stat"))
  await userEvent.keyboard("win shares{Enter}")
  expect(address).toContain("stat=WS")
})

it.each([["ppg", "PTS"], ["RPG", "REB"], ["apg", "AST"], ["spg", "STL"], ["bpg", "BLK"]])("finds what fans call %s", (asked, label) => {
  const stats = ["BLK", "STL", "AST", "REB", "PTS"].map((id) => ({ id, label: id, name: id }))
  expect(findStats(stats, asked).map((s) => s.label)).toEqual([label])
})
it.each(["pts per 36", "pts per 36 minutes", "points per 100 possessions", "points/game", "pts / game"])("leaves out what %s is measured per", (asked) => {
  expect(findStats([{ id: "PIE", label: "PIE", name: "Player impact", about: "Share of points in a game" }, { id: "PTS", label: "PTS", name: "Points" }], asked)[0]?.id).toBe("PTS")
})