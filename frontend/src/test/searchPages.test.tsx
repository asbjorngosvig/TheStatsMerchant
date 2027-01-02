import { act, waitFor } from "@testing-library/react"
import { expect, it } from "vitest"
import { metadata, pages } from "../lib/searchPages"
import { go, open, PLAYED } from "./site"

it("has distinct metadata for each destination, leaving actual filters out", () => {
  const entries = [...pages.keys()].map(path => metadata(path))
  for (const key of ["full", "canonical", "description"] as const) {
    expect(new Set(entries.map(entry => entry[key])).size).toBe(pages.size)
  }
  expect(metadata("/teams/", "?utm_source=test&gclid=1")).toEqual(metadata("/teams"))
  for (const query of ["?season=2020-21", "?view=advanced", "?utm_source=test&ids=1&ids=2"]) {
    expect(metadata("/players", query).canonical).toBeUndefined()
  }
})

it("gives every game its own address and title, with the American day, but not when a team is unknown", async () => {
  open(`/games/${PLAYED.id}`)
  const day = new Date(`${PLAYED.date}T00:00:00Z`).toLocaleDateString("en-US", { dateStyle: "long", timeZone: "UTC" })
  await waitFor(() => expect(document.title).toBe(`Team 2 at Team 1, ${day} · TheStatsMerchant`))
  const address = `https://thestatsmerchant.com/games/${PLAYED.id}`
  expect(document.querySelector('link[rel="canonical"]')?.getAttribute("href")).toBe(address)
  expect(metadata(`/games/${PLAYED.id}`, "?from=x", "A at B").canonical).toBe(address)
  expect(metadata("/games/1", "", "TBD at TBD, May 1, 2027").canonical).toBeUndefined()
})

it("keeps one canonical and removes old previews on navigation to a season and profile", async () => {
  const links = () => [...document.head.querySelectorAll<HTMLLinkElement>('link[rel="canonical"]')].map(el => el.href)
  open("/teams")
  expect(links()).toEqual(["https://thestatsmerchant.com/teams"])
  await act(() => go("/players"))
  expect(links()).toEqual(["https://thestatsmerchant.com/players"])
  expect(document.head.querySelector('meta[property="og:title"]')?.getAttribute("content")).toBe(document.title)
  await act(() => go("/players?season=2025-26"))
  expect(links()).toEqual([])
  expect(document.head.querySelector('meta[property="og:url"]')).toBeNull()
  await act(() => go("/players/11"))
  await waitFor(() => expect(document.title).toContain("Ann Čapek"))
  expect(links()).toEqual(["https://thestatsmerchant.com/players/11"])
  expect(document.title).toBe("Ann Čapek NBA Stats · TheStatsMerchant")
  await act(() => go("/players/11?season=2025-26"))
  expect(links()).toEqual([])
})
