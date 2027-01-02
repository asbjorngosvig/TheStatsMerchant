import { screen, waitFor } from "@testing-library/react"
import { expect, it } from "vitest"
import { pages } from "../lib/searchPages"
import { open } from "./site"

it("retires the custom ratings page and its search entry", async () => {
  open("/ratings")
  expect(await screen.findByText("Page not found")).toBeTruthy()
  expect(pages.has("/ratings")).toBe(false)
})

it.each(["/players/11", "/teams/1", "/compare/players?ids=11,12", "/teams", "/glossary", "/players?sort=RATING"])(
  "keeps the glossary and hides custom ratings on %s", async (path) => {
    open(path)
    await waitFor(() => expect(screen.queryByRole("status")).toBeNull())
    expect(screen.getAllByRole("link", { name: "What the stats mean" })).toHaveLength(1)
    expect(document.querySelector('a[href^="/ratings"]')).toBeNull()
    expect(document.body.textContent).not.toMatch(/Overall rating|Offense rating|Defense rating|How the ratings work/i)
    expect(screen.queryByTitle(/^[A-FS]\+? tier/)).toBeNull()
  })
