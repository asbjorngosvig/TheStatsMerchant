import type { ReactNode } from "react"
import { Link } from "react-router"
import { Logo } from "../components/Logo"
import { MyTeam } from "../components/MyTeam"
import { usePageTitle } from "../components/Page"
import { Search } from "../components/Search"
import { GameLink, NameLink } from "../components/Names"
import { TeamMark } from "../components/TeamMark"
import { Streak } from "../components/Tier"
import { useApi, type Loaded, type Row, type StandingRow, type Table } from "../lib/api"
import { latestDay, showDay } from "../lib/dates"
import { format, unit } from "../lib/format"
import { columnFor, leaders } from "../lib/leaders"
import { GAME_SCORE } from "../lib/names"
import { useMyTeam } from "../lib/myteam"
import { statName } from "../lib/stats"
import { teamName } from "../lib/teams"
import { BELOW, rowOf } from "./StandingsPage"

function Card({ title, to, edge, loaded, children }: { title: string; to: string; edge: string; loaded: Loaded<unknown>; children: ReactNode }) {
  return (
    <section className="panel flex min-h-[270px] min-w-0 flex-col overflow-hidden" style={{ borderBottom: `3px solid ${edge}` }}>
      <h2 className="border-b border-line text-center">
        <Link to={to} className="block py-2.5 hover:text-accent">{title} <span aria-hidden className="text-soft">›</span></Link>
      </h2>
      {loaded.error ? (
        <p role="alert" className="m-auto p-4 text-center text-soft">Could not be loaded. <button className="control ml-1 text-ink" onClick={loaded.retry}>Try again</button></p>
      ) : children}
    </section>
  )
}

const ROW = "relative flex items-center gap-3 px-4 py-2 not-last:border-b border-row hover:bg-raised"

function Line({ row, value }: { row: Row; value: string }) {
  return (
    <li className={ROW}>
      <TeamMark letters team={row.team} id={row.team_id} />
      <NameLink row kind="players" id={row.id} className="truncate font-bold">{row.name}</NameLink>
      <span className="ml-auto w-12 text-right font-semibold tabular-nums">{value}</span>
    </li>
  )
}

const caption = (left: string, stat: string, title: string) => (
  <p className="caps flex justify-between px-4 pt-2.5 pb-1"><span>{left}</span><span title={title}>{stat}</span></p>
)

// Title, category of the player table, stat and colour of the edge.
const PLAYER_CARDS: [string, string, string, string][] = [
  ["Points per game", "overview", "PTS", "var(--tier-b)"],
  ["Assists per game", "overview", "AST", "var(--tier-top)"],
  ["Rebounds per game", "overview", "REB", "var(--tier-a)"],
]
const BOARDS = PLAYER_CARDS.map(([title, category, stat, edge]) => ({ title, category, edge, column: columnFor("players", category, stat) }))

function BestPlayers() {
  const columns = BOARDS.map((b) => statName(b.column, "game"))
  const loaded = useApi<Table>(`/players?columns=${columns}&qualified=true&percentiles=true`)
  return BOARDS.map(({ title, category, edge, column }) => (
    <Card key={title} title={title} to={`/players?view=${category}&sort=${column.stat}`} edge={edge} loaded={loaded}>
      {caption("Player", column.label, column.title)}
      <ol>
        {leaders(loaded.data?.rows ?? [], column, "game", 5).map(({ row, value }) => (
          <Line key={row.id} row={row} value={format(value, column.format) + unit(column.format)} />
        ))}
      </ol>
    </Card>
  ))
}

type BestGame = {
  id: number; name: string; team_id: number; team: string; game_id: string; date: string; start: string | null; opponent: string; home: boolean; won: boolean
  game_score: number; PTS: number; REB: number; AST: number; STL: number; BLK: number
}

/** The best performances of the latest day with finished games, where the day is the visitor's own like in the games bar. */
function BestGames() {
  const { data, error, retry } = useApi<{ rows: BestGame[] }>("/best-games") // the best of each game
  const { day, items } = latestDay(data?.rows ?? [])
  if (data && !data.rows.length) return null
  return (
    <section className="panel mb-5 overflow-hidden" aria-label="Best games">
      <h2 className="border-b border-line px-4 py-2.5 text-center">Best games{day && `, ${showDay(day, { weekday: "long", month: "long", day: "numeric" })}`}</h2>
      {error ? <p role="alert" className="p-6 text-center text-soft">Could not be loaded. <button className="control ml-1 text-ink" onClick={retry}>Try again</button></p>
        : !data ? <p role="status" className="h-[400px] pt-10 text-center text-soft lg:h-[108px]">Loading…</p>
        : <ol className="grid grid-cols-1 lg:min-h-[108px] lg:grid-cols-5">{items.slice(0, 5).map((g) => (
          <li key={`${g.id} ${g.game_id}`} className="relative grid grid-cols-[minmax(0,1fr)_auto] items-center gap-x-3 border-row px-4 py-2.5 not-last:border-b hover:bg-raised lg:content-center lg:border-line lg:py-4 lg:not-last:border-r lg:not-last:border-b-0">
            <NameLink kind="players" id={g.id} className="relative z-1 justify-self-start max-w-full truncate">{g.name}</NameLink>
            <strong title={`Game Score. ${GAME_SCORE}`} className="relative z-1 row-span-2 text-[20px] tabular-nums lg:row-span-1">{format(g.game_score, "one")}</strong>
            <span className="text-[13.5px] tabular-nums lg:col-span-2 lg:mt-1">{([["PTS", 0], ["REB", 0], ["AST", 0], ["STL", 3], ["BLK", 3]] as const).filter(([stat, least]) => g[stat] >= least).map(([stat]) => `${g[stat]} ${stat.toLowerCase()}`).join(", ")}</span>
            <GameLink id={g.game_id} className="text-[13px] text-soft max-lg:col-span-2 lg:col-span-2">
              <strong className={g.won ? "text-good" : "text-bad"}>{g.won ? "W" : "L"}</strong> {g.team} {g.home ? "vs." : "at"} {g.opponent}</GameLink>
          </li>))}</ol>}
    </section>
  )
}

const HEAD = [["W", "Games won"], ["L", "Games lost"], ["GB", "Games behind the conference leader"], ["Last 10", "Record in the last ten games"], ["Streak", "Current winning or losing streak"]]

/** Every team, with the conferences beside each other when there is room. The page of the standings says more about each. */
function Standings() {
  const own = useMyTeam(), { data, error, retry } = useApi<{ rows: StandingRow[] }>("/standings")
  return (
    <section className="panel mt-5 overflow-hidden" aria-label="Standings" style={{ borderBottom: "3px solid var(--tier-a)" }}>
      <h2 className="border-b border-line text-center"><Link to="/standings" className="block py-2.5 hover:text-accent">Standings <span aria-hidden className="text-soft">›</span></Link></h2>
      {error ? <p role="alert" className="p-6 text-center text-soft">Could not be loaded. <button className="control ml-1 text-ink" onClick={retry}>Try again</button></p>
        : !data ? <p role="status" className="h-[1220px] pt-10 text-center text-soft md:h-[620px]">Loading…</p>
        : !data.rows.length ? <p className="p-6 text-center text-soft">There are no standings yet.</p>
        : <div className="grid grid-cols-1 md:grid-cols-2 md:divide-x md:divide-line">{["East", "West"].map((conference) => (
          <table key={conference} className="w-full self-start max-md:not-first:border-t max-md:not-first:border-line" aria-label={`${conference}ern Conference`}>
            <thead className="text-right [&_th]:caps">
              <tr>
                <th scope="col" title={`Teams of the ${conference}ern Conference`} className="py-2.5 pl-4 text-left">{conference}</th>
                {HEAD.map(([name, title]) => <th key={name} scope="col" title={title} className={`px-1.5 whitespace-nowrap last:pr-4 ${name === "Last 10" ? "max-sm:hidden md:max-lg:hidden" : ""}`}>{name}</th>)}
              </tr>
            </thead>
            <tbody>
              {data.rows.filter((r) => r.conference === conference).map((r) => (
                <tr key={r.id} className={`${rowOf(r.id === own)} ${BELOW[r.conference_rank] ? "[&>*]:border-t-2! [&>*]:border-(--bar)!" : ""}`}>
                  <th scope="row" className="w-full max-w-0 py-2 pl-4 text-left font-normal">
                    <span className="flex items-center gap-2.5">
                      <span className="w-5 shrink-0 text-right text-soft">{r.conference_rank}</span>
                      <TeamMark team={r.team} id={r.id} /><NameLink kind="teams" id={r.id} className="truncate font-bold max-sm:hidden">{teamName(r.name)[1]}</NameLink>{r.id === own && <span className="sr-only">, my team</span>}
                    </span>
                  </th>
                  <td className="px-1.5 font-semibold">{r.wins}</td><td className="px-1.5 font-semibold">{r.losses}</td>
                  <td className="px-1.5">{r.games_back ? r.games_back.toFixed(1) : "-"}</td>
                  <td className="px-1.5 text-soft max-sm:hidden md:max-lg:hidden">{r.last_10}</td>
                  <td className="pr-4 pl-1.5"><Streak text={r.streak} /></td>
                </tr>
              ))}
            </tbody>
          </table>))}
        </div>}
      {!!data?.rows.length && <p className="border-t border-line px-4 py-2 text-center text-[13px] text-soft">The top six go to the playoffs, and 7 to 10 to the play-in.</p>}
    </section>
  )
}

export function HomePage() {
  usePageTitle()
  return (
    <>
      <MyTeam>
        <h1 className="mb-6 flex items-center justify-center gap-3 text-[min(34px,8.6vw)] font-extrabold sm:text-[46px]"><Logo className="size-10 shrink-0 sm:size-13" />TheStatsMerchant</h1>
        <Search big />
      </MyTeam>
      <BestGames />
      <div className="grid grid-cols-1 gap-5 lg:grid-cols-3"><BestPlayers /></div>
      <Standings />
    </>
  )
}
