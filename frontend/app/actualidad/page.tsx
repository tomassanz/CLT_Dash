"use client"
import { Fragment, useEffect, useRef, useState } from "react"
import { useSearchParams, useRouter } from "next/navigation"
import { Calendar, Home, Plane, Trophy, Clock, ChevronRight, ChevronDown, ChevronUp } from "lucide-react"
import type { Match, MatchDetail, LeagueContext, SeriesLeagueContext, FixturesLive, FixtureCategoryLive } from "@/lib/types"
import { loadMatches, loadMatchDetail, loadLeagueContext, loadFixturesLive, rival, formatDate, toProperCase, isPlaceholderWalkover } from "@/lib/data"
import ResultBadge from "@/components/ResultBadge"
import MatchModal from "@/components/MatchModal"
import { categoryOrder, categoryName, classifyCategory, categoryFromLabel } from "@/lib/categories"

// ── Constants ────────────────────────────────────────────────────────────────

const PENDING_CATEGORIES: string[] = []
// La temporada que se muestra NO está fija: es la de fixtures_live.json, que el
// generador cambia solo a la temporada nueva apenas la liga publica el fixture.

// IDs de categorías cubiertas por fixtures_live.json (para no mostrarlas como pendientes)
const LIVE_CATEGORY_IDS = new Set(["mayores", "reserva", "sub20", "sub18", "sub16", "sub14", "presenior", "mas40", "mas48"])

type Section = "fixtures" | "tablas" | "resultados"

// ── Helpers ──────────────────────────────────────────────────────────────────

// Categoría de una tabla de liga: la trae el generador; si no, por prefijo del label.
function seriesCategory(s: SeriesLeagueContext): string | null {
  return s.category ?? categoryFromLabel(s.label)
}

// Nombre del tab de una tabla. Si la categoría tiene varias tablas (una por
// fase: 1ª Rueda, 2ª Rueda, Copa de Oro...) se agrega la fase para distinguirlas.
function seriesTabName(s: SeriesLeagueContext, all: SeriesLeagueContext[]): string {
  const cat = seriesCategory(s)
  const base = categoryName(cat, s.label)
  const siblings = all.filter(o => seriesCategory(o) === cat)
  if (siblings.length <= 1) return base
  const stage = s.stage ?? "1ª Fase"
  const sameStage = siblings.filter(o => (o.stage ?? "1ª Fase") === stage).length > 1
  return sameStage ? `${base} · ${s.label.split("/")[1] ?? s.label}` : `${base} · ${stage}`
}


const isCltName = (name: string) => name.toUpperCase().includes("CARRASCO LAWN TENNIS")

// Terminada la fase regular (todos contra todos), las divisionales de 16 se
// parten en dos grupos de 8: los de arriba juegan por el título y los de abajo
// por la permanencia. Lo que pasa en el otro grupo ya no le importa a CLT, así
// que por categoría:
//  - si ya hay tabla de una fase posterior con menos equipos (el grupo de CLT),
//    se muestra esa y se oculta la de la fase regular;
//  - si la liga todavía no la publicó (se juega la fecha 1 y recién ahí aparece)
//    pero la fase regular ya terminó, se muestra solo la mitad donde quedó CLT.
function currentPhaseTables(list: SeriesLeagueContext[]): SeriesLeagueContext[] {
  const out: SeriesLeagueContext[] = []
  for (const s of list) {
    const cat = seriesCategory(s)
    const later = list.filter(o => o !== s && o.stage && seriesCategory(o) === cat)
    if (!s.stage && later.some(o => o.standings.length < s.standings.length)) continue
    if (s.stage) {
      const regular = list.find(o => !o.stage && seriesCategory(o) === cat)
      out.push((regular && completeGroup(s, regular)) || s)
      continue
    }
    out.push((later.length === 0 && cltHalf(s)) || s)
  }
  return out
}

const teamKey = (name: string) => name.toUpperCase().replace(/[^A-Z0-9]/g, "")

// La liga publica la tabla de la 2ª fase solo con los equipos que ya jugaron en
// ella: si un partido de la fecha 1 se posterga, esos dos equipos no aparecen
// (le pasó a Reserva y Más 40 el 26/09/2026). Como los puntos se arrastran de la
// fase regular, los que faltan se completan con su fila de la fase regular y se
// reordena. Solo aplica si la tabla nueva es el grupo de CLT (la mitad de la
// tabla regular) y arrastra puntos (PJ mayor que en la fase regular).
function completeGroup(s: SeriesLeagueContext, regular: SeriesLeagueContext): SeriesLeagueContext | null {
  const half = cltHalf(regular)
  if (!half || s.standings.length >= half.standings.length) return null
  const regularByKey = new Map(half.standings.map(r => [teamKey(r.institution), r]))
  const present = new Set(s.standings.map(r => teamKey(r.institution)))
  if (![...present].every(k => regularByKey.has(k))) return null
  const carries = s.standings.every(r => (r.pj ?? 0) >= (regularByKey.get(teamKey(r.institution))!.pj ?? 0))
  if (!carries) return null
  const rows = [
    ...s.standings,
    ...half.standings.filter(r => !present.has(teamKey(r.institution))),
  ]
    .sort((a, b) =>
      (b.points ?? 0) - (a.points ?? 0)
      || ((b.gf ?? 0) - (b.gc ?? 0)) - ((a.gf ?? 0) - (a.gc ?? 0))
      || (b.gf ?? 0) - (a.gf ?? 0))
    .map((r, i) => ({ ...r, rank: i + 1 }))
  const clt = rows.find(r => isCltName(r.institution))
  return { ...s, standings: rows, clt_rank: clt?.rank ?? s.clt_rank }
}

// La mitad de la tabla donde está CLT, si la fase regular de una divisional
// grande (14+ equipos, cantidad par) ya terminó. Tolera hasta un partido
// pendiente (2 equipos con un PJ menos). Si no aplica devuelve null.
function cltHalf(s: SeriesLeagueContext): SeriesLeagueContext | null {
  const rows = [...s.standings].sort((a, b) => a.rank - b.rank)
  const n = rows.length
  if (n < 14 || n % 2 !== 0) return null
  if (rows.filter(r => (r.pj ?? 0) < n - 1).length > 2) return null
  const idx = rows.findIndex(r => isCltName(r.institution))
  if (idx < 0) return null
  const half = n / 2
  const top = idx < half
  const group = (top ? rows.slice(0, half) : rows.slice(half)).map((r, i) => ({ ...r, rank: i + 1 }))
  return {
    ...s,
    standings: group,
    clt_rank: (top ? idx : idx - half) + 1,
  }
}

// Orden de display: por categoría, y dentro de la categoría primero la fase regular.
function sortSeries<T extends SeriesLeagueContext>(list: T[]): T[] {
  return [...list].sort((a, b) =>
    categoryOrder(seriesCategory(a)) - categoryOrder(seriesCategory(b))
    || (a.stage ? 1 : 0) - (b.stage ? 1 : 0)
    || a.label.localeCompare(b.label)
  )
}

function formatDateLong(iso: string): string {
  const date = new Date(iso + "T12:00:00")
  return date.toLocaleDateString("es-UY", { weekday: "short", day: "numeric", month: "short" })
}

function relativeDays(iso: string): string | null {
  const today = new Date()
  today.setHours(0, 0, 0, 0)
  const matchDate = new Date(iso + "T12:00:00")
  matchDate.setHours(0, 0, 0, 0)
  const diffDays = Math.round((matchDate.getTime() - today.getTime()) / 86_400_000)
  if (diffDays < 0) return null
  if (diffDays === 0) return "Hoy"
  if (diffDays === 1) return "Mañana"
  if (diffDays <= 30) return `en ${diffDays} días`
  return null
}

function matchStatus(iso: string): "past" | "today" | "future" {
  const today = new Date()
  today.setHours(0, 0, 0, 0)
  const matchDate = new Date(iso + "T12:00:00")
  matchDate.setHours(0, 0, 0, 0)
  const diff = matchDate.getTime() - today.getTime()
  if (diff < 0) return "past"
  if (diff === 0) return "today"
  return "future"
}

function findNextMatchForCategory(cat: FixtureCategoryLive): number | null {
  // fixtures_live.json siempre tiene el campo played definido
  const next = cat.matches.find(m => !m.played)
  return next?.fecha ?? null
}

// ── Section tabs config ──────────────────────────────────────────────────────

const SECTIONS: { id: Section; label: string; icon: typeof Calendar }[] = [
  { id: "resultados", label: "Últimos resultados",  icon: Clock },
  { id: "tablas",     label: "Tablas",      icon: Trophy },
  { id: "fixtures",   label: "Partidos",    icon: Calendar },
]

// ── Result card (mobile-friendly) ────────────────────────────────────────────

const RESULT_BG: Record<string, string> = {
  W: "#16a34a",
  D: "#ca8a04",
  L: "#dc2626",
}
const RESULT_LABEL: Record<string, string> = { W: "Victoria", D: "Empate", L: "Derrota" }

function ResultCard({
  match,
  categoryLabel,
  onClick,
}: {
  match: Match
  categoryLabel: string
  onClick: () => void
}) {
  const opp = rival(match)
  const cltScore = match.gf ?? 0
  const oppScore = match.ga ?? 0
  const result = match.result ?? "D"
  const bg = RESULT_BG[result] ?? "#ca8a04"

  return (
    <button
      onClick={onClick}
      className="w-full rounded-xl overflow-hidden text-left hover:shadow-md transition-shadow group flex"
      style={{ backgroundColor: "white", border: "1px solid #F0E8DF" }}
    >
      {/* Left color bar */}
      <div className="w-1 shrink-0" style={{ backgroundColor: bg }} />

      {/* Main content */}
      <div className="flex-1 px-3 py-3 sm:px-4 min-w-0">
        {/* Category + date */}
        <div className="flex items-center justify-between gap-2 mb-2">
          <span className="text-xs font-bold uppercase tracking-wide" style={{ color: "#6B2D2D" }}>
            {categoryLabel}
          </span>
          <span className="text-[11px] text-gray-400">{formatDate(match.datetime)}</span>
        </div>

        {/* Score row */}
        <div className="flex items-center gap-3">
          {/* CLT score — always left, big */}
          <div className="flex items-baseline gap-1.5">
            <span className="text-3xl font-black tabular-nums leading-none" style={{ color: "#3A1A1A" }}>
              {cltScore}
            </span>
            <span className="text-lg font-bold text-gray-300">–</span>
            <span className="text-3xl font-black tabular-nums leading-none" style={{ color: "#9B8B7A" }}>
              {oppScore}
            </span>
          </div>

          {/* Opponent */}
          <div className="flex-1 min-w-0">
            <div className="text-[10px] uppercase tracking-wide text-gray-400 mb-0.5">
              {match.clt_side === "home" ? "vs" : "en"}
            </div>
            <div className="text-sm font-semibold leading-tight truncate" style={{ color: "#3A1A1A" }}>
              {toProperCase(opp)}
            </div>
          </div>
        </div>
      </div>

      {/* Right: result badge */}
      <div
        className="shrink-0 flex items-center justify-center w-16 sm:w-20"
        style={{ backgroundColor: bg + "18" }}
      >
        <span className="text-xs font-bold uppercase tracking-wide" style={{ color: bg }}>
          {RESULT_LABEL[result]}
        </span>
      </div>
    </button>
  )
}

// ── Weekend Results ───────────────────────────────────────────────────────────

// Último partido jugado de cada categoría. Se clasifica por patrón porque la
// liga renombra los torneos a mitad de temporada ("Mayores Masculino" → "MAYORES").
// `matches` viene ordenado por fecha descendente.
function lastMatchesByCategory(matches: Match[]): { category: string; match: Match }[] {
  const seen = new Map<string, Match>()
  const now = new Date().toISOString().slice(0, 10)
  for (const m of matches) {
    // Los walkovers vienen con fecha ficticia futura (ej. 30/12): no son "último resultado"
    if (m.datetime && m.datetime.slice(0, 10) > now) continue
    if (isPlaceholderWalkover(m)) continue
    const cat = classifyCategory(m.tournament, m.series)
    if (cat && !seen.has(cat)) seen.set(cat, m)
  }
  return [...seen.entries()]
    .map(([category, match]) => ({ category, match }))
    .sort((a, b) => (b.match.datetime ?? "").localeCompare(a.match.datetime ?? ""))
}

function WeekendResults({ matches, onMatchClick }: {
  matches: Match[]
  onMatchClick: (m: Match) => void
}) {
  const displayMatches = lastMatchesByCategory(matches)

  return (
    <div className="px-4 py-4 sm:px-5" style={{ backgroundColor: "#FDFAF6" }}>
      {displayMatches.length === 0 ? (
        <div className="py-10 flex flex-col items-center justify-center">
          <Clock size={32} strokeWidth={1.2} style={{ color: "#D4A843" }} />
          <p className="text-sm font-semibold mt-3" style={{ color: "#6B2D2D" }}>Sin resultados todavía</p>
          <p className="text-xs text-gray-400 mt-1.5 text-center">
            Los resultados van a aparecer cuando se jueguen los primeros partidos de la temporada.
          </p>
        </div>
      ) : (
        <div className="space-y-3">
          {displayMatches.map(({ category, match }) => (
            <ResultCard
              key={category}
              match={match}
              categoryLabel={categoryName(category, category)}
              onClick={() => onMatchClick(match)}
            />
          ))}
        </div>
      )}
    </div>
  )
}

// ── Standings table ───────────────────────────────────────────────────────────

function StandingsTable({ ctx }: { ctx: SeriesLeagueContext }) {
  return (
    <div className="overflow-x-auto">
      <table className="w-full text-xs">
        <thead>
          <tr style={{ backgroundColor: "#6B2D2D", color: "white" }}>
            <th className="text-left pl-3 pr-1 py-2 font-semibold w-7">#</th>
            <th className="text-left px-1 py-2 font-semibold">Institución</th>
            <th className="text-center px-1 py-2 font-semibold w-8">PJ</th>
            <th className="text-center px-1 py-2 font-semibold w-8">PG</th>
            <th className="text-center px-1 py-2 font-semibold w-8">PE</th>
            <th className="text-center px-1 py-2 font-semibold w-8">PP</th>
            <th className="text-center px-1 py-2 font-semibold w-8">GF</th>
            <th className="text-center px-1 py-2 font-semibold w-8">GC</th>
            <th className="text-center px-1 py-2 font-bold w-9">Pts</th>
          </tr>
        </thead>
        <tbody>
          {ctx.standings.map((row, i) => {
            const isClt = row.institution.toUpperCase().includes("CARRASCO LAWN TENNIS")
            return (
              <tr
                key={i}
                style={{
                  backgroundColor: isClt ? "#D4A84322" : i % 2 === 0 ? "#FDFAF6" : "white",
                  fontWeight: isClt ? 700 : 400,
                }}
              >
                <td className="pl-3 pr-1 py-2 text-center" style={{ color: "#9B8B7A" }}>{row.rank}</td>
                <td className="px-1 py-2 max-w-[140px] truncate" style={{ color: isClt ? "#6B2D2D" : "#3A1A1A" }}>
                  {isClt ? "CLT" : toProperCase(row.institution)}
                </td>
                <td className="px-1 py-2 text-center text-gray-500">{row.pj}</td>
                <td className="px-1 py-2 text-center text-gray-500">{row.pg}</td>
                <td className="px-1 py-2 text-center text-gray-500">{row.pe}</td>
                <td className="px-1 py-2 text-center text-gray-500">{row.pp}</td>
                <td className="px-1 py-2 text-center text-gray-500">{row.gf}</td>
                <td className="px-1 py-2 text-center text-gray-500">{row.gc}</td>
                <td className="px-1 py-2 text-center font-bold" style={{ color: "#6B2D2D" }}>{row.points}</td>
              </tr>
            )
          })}
        </tbody>
      </table>
    </div>
  )
}

// ── Main component ───────────────────────────────────────────────────────────

export default function ActualidadPage() {
  const searchParams = useSearchParams()
  const router = useRouter()

  const tabParam = searchParams.get("tab") as Section | null
  const validSections: Section[] = ["resultados", "tablas", "fixtures"]
  const initialSection = tabParam && validSections.includes(tabParam) ? tabParam : "resultados"

  const [fixturesLive, setFixturesLive] = useState<FixturesLive | null>(null)
  const [staticCategories, setStaticCategories] = useState<FixtureCategoryLive[]>([])
  const [activeSection, setActiveSection] = useState<Section>(initialSection)
  const [activeCatTab, setActiveCatTab] = useState<string>("")

  // Resultados state
  const [allMatches, setAllMatches] = useState<Match[]>([])
  const [leagueContext, setLeagueContext] = useState<LeagueContext>({})
  const [modalMatch, setModalMatch] = useState<Match | null>(null)
  const [modalDetail, setModalDetail] = useState<MatchDetail | null>(null)

  // Tablas state
  const [activeLeagueTab, setActiveLeagueTab] = useState<string>("")

  // Fixtures: partidos anteriores colapsados por defecto
  const [pastExpanded, setPastExpanded] = useState(false)
  useEffect(() => { setPastExpanded(false) }, [activeCatTab])

  const scrollContainerRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    // Cargar fixtures_live.json (categorías con API)
    loadFixturesLive()
      .then(data => {
        setFixturesLive(data)
        const first = [...data.categories]
          .sort((a: FixtureCategoryLive, b: FixtureCategoryLive) => categoryOrder(a.id) - categoryOrder(b.id))[0]
        if (first) setActiveCatTab(first.id)
      })
      .catch(() => {})

    // Cargar fixtures.json estático para categorías sin API (Más 40, etc.)
    fetch(`${process.env.NEXT_PUBLIC_BASE_PATH ?? ""}/data/fixtures.json`)
      .then(r => r.json())
      .then((d: { hidden?: boolean; categories: FixtureCategoryLive[] }) => {
        if (!d.hidden) {
          setStaticCategories(d.categories.filter(c => !LIVE_CATEGORY_IDS.has(c.id)))
        }
      })
      .catch(() => {})

    loadMatches().then(m => setAllMatches(m)).catch(() => {})
    loadLeagueContext().then(lc => setLeagueContext(lc)).catch(() => {})
  }, [])

  // Scroll al tope cuando se cambia de categoría
  useEffect(() => {
    if (activeSection !== "fixtures") return
    const id = requestAnimationFrame(() => {
      const c = scrollContainerRef.current
      if (c) c.scrollTop = 0
    })
    return () => cancelAnimationFrame(id)
  }, [activeSection, activeCatTab])

  // Temporada actual: la de fixtures_live.json (2026 = 113, 2027 = 114...)
  const currentSeason = fixturesLive?.season ?? null
  const seasonYear = fixturesLive?.year ?? null
  const seasonStatus = fixturesLive?.status

  // Partidos jugados de la temporada actual
  const seasonMatches = allMatches
    .filter(m => m.season === currentSeason && m.result !== null)
    .sort((a, b) => {
      if (!a.datetime || !b.datetime) return 0
      return new Date(b.datetime).getTime() - new Date(a.datetime).getTime()
    })

  // Tablas de liga de la temporada actual, ordenadas por categoría y fase
  const leagueSeries = sortSeries(currentPhaseTables(leagueContext[String(currentSeason)] ?? []))

  async function openMatchModal(m: Match) {
    const detail = await loadMatchDetail(m.id)
    setModalMatch(m)
    setModalDetail(detail)
  }

  // Combinar categorías live + estáticas, ordenadas
  const allCategories: FixtureCategoryLive[] = [
    ...(fixturesLive?.categories ?? []),
    ...staticCategories,
  ].sort((a, b) => categoryOrder(a.id) - categoryOrder(b.id))

  const loading = fixturesLive === null
  if (loading) {
    return (
      <div className="max-w-2xl mx-auto px-4 py-10">
        <div className="h-8 w-48 rounded bg-gray-200 animate-pulse" />
        <div className="mt-4 space-y-3">
          {[1, 2, 3].map(i => <div key={i} className="h-14 rounded-xl bg-gray-100 animate-pulse" />)}
        </div>
      </div>
    )
  }

  const activeCat = allCategories.find(c => c.id === activeCatTab)
  const activeLeagueCtx: SeriesLeagueContext | undefined =
    leagueSeries.find(s => s.label === activeLeagueTab) ?? leagueSeries[0]

  return (
    <div className="max-w-2xl mx-auto px-4 py-6 sm:py-8 flex flex-col" style={{ minHeight: "calc(100vh - 160px)" }}>
      {/* Header */}
      <div className="mb-4">
        <div className="flex items-center gap-2 flex-wrap">
          <h1 className="text-2xl font-bold" style={{ color: "#6B2D2D" }}>Temporada {seasonYear}</h1>
          {seasonStatus === "finalizada" && (
            <span className="text-[10px] font-bold uppercase tracking-[0.15em] px-2 py-0.5 rounded-full"
              style={{ backgroundColor: "#6B2D2D14", color: "#6B2D2D" }}>
              Finalizada
            </span>
          )}
          {seasonStatus === "por_arrancar" && (
            <span className="text-[10px] font-bold uppercase tracking-[0.15em] px-2 py-0.5 rounded-full"
              style={{ backgroundColor: "#D4A843", color: "white" }}>
              Por arrancar
            </span>
          )}
        </div>
        {seasonStatus === "finalizada" && seasonYear && (
          <p className="text-xs text-gray-500 mt-1.5 leading-relaxed">
            La temporada terminó: acá quedan los resultados y las tablas finales de cada categoría.
            Cuando la liga publique el fixture {seasonYear + 1}, los partidos nuevos van a aparecer solos.
          </p>
        )}
        {seasonStatus === "por_arrancar" && (
          <p className="text-xs text-gray-500 mt-1.5 leading-relaxed">
            Ya está el fixture: en <strong>Partidos</strong> están los primeros de cada categoría.
          </p>
        )}
      </div>

      {/* ── Section Tabs ── */}
      <div className="flex rounded-xl overflow-hidden mb-4 border" style={{ borderColor: "#E8DDD0" }}>
        {SECTIONS.map(({ id, label, icon: Icon }) => (
          <button
            key={id}
            onClick={() => { setActiveSection(id); router.replace(`?tab=${id}`, { scroll: false }) }}
            className="flex-1 flex items-center justify-center gap-1.5 py-2.5 text-xs font-semibold transition-colors"
            style={{
              backgroundColor: activeSection === id ? "#6B2D2D" : "#FDFAF6",
              color: activeSection === id ? "white" : "#9B8B7A",
            }}
          >
            <Icon size={13} />
            {label}
          </button>
        ))}
      </div>

      {/* ── Section Content ── */}
      <div ref={scrollContainerRef} className="flex-1 min-h-0 overflow-y-auto rounded-2xl border" style={{ borderColor: "#D4A843" }}>

        {/* ════════════════════════════════════════════════════════════════════ */}
        {/* SECTION 1: Próximos (Fixtures)                                      */}
        {/* ════════════════════════════════════════════════════════════════════ */}
        {activeSection === "fixtures" && (
          <>
            <div className="px-5 py-3" style={{ backgroundColor: "#D4A843" }}>
              <p className="text-[11px] font-bold uppercase tracking-[0.2em]" style={{ color: "#3A1A1A" }}>
                Calendario
              </p>
            </div>

            <div className="px-4 py-5 sm:px-5" style={{ backgroundColor: "#FDFAF6" }}>
              {/* Category tabs (fijas arriba al scrollear) */}
              <div
                className="sticky top-0 z-20 flex gap-1.5 overflow-x-auto pt-1 pb-3 -mx-1 px-1 scrollbar-hide"
                style={{ backgroundColor: "#FDFAF6" }}
              >
                {allCategories.map(cat => (
                  <button
                    key={cat.id}
                    onClick={() => setActiveCatTab(cat.id)}
                    className={`px-3 py-1.5 rounded-full text-xs font-semibold whitespace-nowrap transition-colors ${
                      activeCatTab === cat.id ? "text-white" : "text-gray-500 bg-white hover:bg-gray-100"
                    }`}
                    style={activeCatTab === cat.id ? { backgroundColor: "#6B2D2D" } : {}}
                  >
                    {cat.name}
                  </button>
                ))}
                {PENDING_CATEGORIES.map(name => (
                  <span
                    key={name}
                    className="px-3 py-1.5 rounded-full text-xs font-medium whitespace-nowrap text-gray-300 bg-white/60 border border-dashed border-gray-200"
                  >
                    {name}
                  </span>
                ))}
              </div>

              {activeCat && (
                <>
                  <div className="rounded-xl overflow-hidden mb-3" style={{ backgroundColor: "#6B2D2D" }}>
                    <div className="px-4 py-2 flex items-center justify-between">
                      <div>
                        <span className="text-sm font-bold text-white">{activeCat.name}</span>
                        {activeCat.division && (
                          <span className="text-xs text-white/60 ml-2">{activeCat.division}</span>
                        )}
                      </div>
                      {activeCat.matches.length > 0 && (
                        <span className="text-[10px] text-white/50 uppercase tracking-wider">{activeCat.round}</span>
                      )}
                    </div>
                  </div>

                  {activeCat.matches.length === 0 && (
                    <div className="py-8 flex flex-col items-center justify-center">
                      <Calendar size={28} strokeWidth={1.2} style={{ color: "#D4A843" }} />
                      <p className="text-xs text-gray-400 mt-2 text-center max-w-xs leading-relaxed">
                        Todavía no hay partidos programados para {activeCat.name}.
                        Van a aparecer acá apenas la liga publique el fixture.
                      </p>
                    </div>
                  )}

                  {(() => {
                    const upcomingMatches = activeCat.matches.filter(m =>
                      m.played !== undefined ? !m.played : matchStatus(m.date) !== "past"
                    )
                    const pastMatches = activeCat.matches.filter(m =>
                      m.played !== undefined ? m.played : matchStatus(m.date) === "past"
                    )

                    const renderMatchCard = (m: typeof activeCat.matches[0], isNext: boolean) => {
                      const isPlayed = m.played !== undefined ? m.played : matchStatus(m.date) === "past"
                      const hasScore = isPlayed && m.score_home !== undefined && m.score_away !== undefined
                      const cltScore = m.home ? m.score_home : m.score_away
                      const oppScore = m.home ? m.score_away : m.score_home
                      const resultColor = hasScore
                        ? cltScore! > oppScore! ? "#16a34a"
                          : cltScore! < oppScore! ? "#dc2626"
                          : "#ca8a04"
                        : undefined
                      const isTentative = m.tentative === true
                      const rel = isNext ? relativeDays(m.date) : null

                      return (
                        <Fragment key={m.fecha}>
                          {isNext && (
                            <div className="flex items-center gap-2 pt-1 pb-0.5">
                              <span
                                className="h-px flex-1"
                                style={{ background: "repeating-linear-gradient(to right, #D4A843 0 6px, transparent 6px 10px)" }}
                              />
                              <span className="text-[10px] font-bold uppercase tracking-[0.15em]" style={{ color: "#B8860B" }}>
                                Próximo{rel ? ` · ${rel}` : ""}
                              </span>
                              <span
                                className="h-px flex-1"
                                style={{ background: "repeating-linear-gradient(to right, #D4A843 0 6px, transparent 6px 10px)" }}
                              />
                            </div>
                          )}
                          <div
                            className={`rounded-xl border px-3 py-3 sm:px-4 transition-all ${
                              isTentative ? "opacity-40 border-dashed" : isNext ? "ring-2 shadow-sm" : isPlayed ? "opacity-60" : ""
                            }`}
                            style={{
                              borderColor: isNext ? "#D4A843" : "#F0E8DF",
                              backgroundColor: isNext ? "#FFFCF5" : "white",
                            }}
                          >
                            {/* Top row: fecha number + home/away + badges */}
                            <div className="flex items-center justify-between gap-2 mb-2">
                              <div className="flex items-center gap-2 min-w-0">
                                <div
                                  className="flex-shrink-0 w-7 h-7 rounded-lg flex items-center justify-center text-xs font-bold"
                                  style={{
                                    backgroundColor: isNext ? "#D4A843" : "#F5F0E8",
                                    color: isNext ? "white" : "#6B2D2D",
                                  }}
                                >
                                  {m.round ?? m.fecha}
                                </div>
                                <span
                                  className="text-[10px] font-medium flex items-center gap-0.5 px-1.5 py-0.5 rounded"
                                  style={{
                                    backgroundColor: m.home ? "#E8F5E9" : "#FFF3E0",
                                    color: m.home ? "#2E7D32" : "#E65100",
                                  }}
                                >
                                  {m.home ? <Home size={9} /> : <Plane size={9} />}
                                  {m.home ? "Local" : "Visitante"}
                                </span>
                              </div>
                              {isNext && (
                                <span
                                  className="text-[10px] font-bold px-1.5 py-0.5 rounded shrink-0"
                                  style={{ backgroundColor: "#D4A843", color: "white" }}
                                >
                                  PRÓXIMO
                                </span>
                              )}
                            </div>

                            {/* Teams + score */}
                            <div className="grid grid-cols-[1fr_auto_1fr] items-center gap-2">
                              <span className="text-sm font-semibold text-right leading-tight break-words" style={{ color: "#3A1A1A" }}>
                                {m.home ? "CLT" : toProperCase(m.opponent)}
                              </span>
                              {hasScore ? (
                                <span
                                  className="text-sm font-bold tabular-nums whitespace-nowrap px-2 py-0.5 rounded"
                                  style={{ color: resultColor, backgroundColor: resultColor + "22" }}
                                >
                                  {m.score_home}-{m.score_away}
                                </span>
                              ) : (
                                <span className="text-xs text-gray-400 px-2">vs</span>
                              )}
                              <span className="text-sm font-semibold text-left leading-tight break-words" style={{ color: "#3A1A1A" }}>
                                {m.home ? toProperCase(m.opponent) : "CLT"}
                              </span>
                            </div>

                            {/* Date / time / venue */}
                            <div className="mt-2 text-[11px] text-gray-400 flex items-center gap-1 flex-wrap">
                              <Calendar size={10} />
                              {isTentative ? (
                                <span className="italic">2ª Rueda (fecha a confirmar)</span>
                              ) : (
                                <>
                                  <span>{formatDateLong(m.date)}</span>
                                  {m.time && <span>· {m.time}</span>}
                                  {!isPlayed && m.venue && m.venue.toUpperCase() !== "CANCHA A FIJAR" && (
                                    <span className="truncate">· {toProperCase(m.venue)}</span>
                                  )}
                                </>
                              )}
                            </div>
                          </div>
                        </Fragment>
                      )
                    }

                    // Lista visible: jugados (si están expandidos o no hay próximos) + próximos.
                    // Cuando cambia la fase (1ª Rueda → 2ª Rueda / Copa de Oro) se
                    // intercala un separador con el nombre de la fase.
                    const visibleMatches = [
                      ...((pastExpanded || upcomingMatches.length === 0) ? pastMatches : []),
                      ...upcomingMatches,
                    ]
                    const firstUpcoming = upcomingMatches[0]
                    let prevStage: string | undefined

                    return (
                      <div className="space-y-2">
                        {/* Botón para ver/ocultar partidos ya jugados */}
                        {pastMatches.length > 0 && upcomingMatches.length > 0 && (
                          <button
                            onClick={() => setPastExpanded(v => !v)}
                            className="w-full flex items-center justify-center gap-1.5 py-2 text-xs font-semibold rounded-xl border border-dashed transition-colors"
                            style={{ borderColor: "#D4A843", color: "#B8860B" }}
                          >
                            {pastExpanded
                              ? <><ChevronUp size={12} /> Ocultar partidos jugados</>
                              : <><ChevronDown size={12} /> Ver {pastMatches.length} partido{pastMatches.length !== 1 ? "s" : ""} anterior{pastMatches.length !== 1 ? "es" : ""}</>
                            }
                          </button>
                        )}

                        {visibleMatches.map(m => {
                          const showStage = !!m.stage && m.stage !== prevStage
                          prevStage = m.stage
                          return (
                            <Fragment key={`wrap-${m.fecha}`}>
                              {showStage && (
                                <div className="flex items-center gap-2 pt-2 pb-0.5">
                                  <span className="h-px flex-1" style={{ backgroundColor: "#E8DDD0" }} />
                                  <span className="text-[10px] font-bold uppercase tracking-[0.15em]" style={{ color: "#6B2D2D" }}>
                                    {m.stage}
                                  </span>
                                  <span className="h-px flex-1" style={{ backgroundColor: "#E8DDD0" }} />
                                </div>
                              )}
                              {renderMatchCard(m, m === firstUpcoming)}
                            </Fragment>
                          )
                        })}
                      </div>
                    )
                  })()}
                </>
              )}
            </div>
          </>
        )}

        {/* ════════════════════════════════════════════════════════════════════ */}
        {/* SECTION 2: Tablas (Posiciones, Goleadores, Goleros)                 */}
        {/* ════════════════════════════════════════════════════════════════════ */}
        {activeSection === "tablas" && (
          <>
            <div className="px-5 py-3" style={{ backgroundColor: "#D4A843" }}>
              <p className="text-[11px] font-bold uppercase tracking-[0.2em]" style={{ color: "#3A1A1A" }}>
                Tablas de posiciones
              </p>
            </div>

            {leagueSeries.length === 0 ? (
              <div className="px-5 py-10 sm:px-8 flex flex-col items-center justify-center" style={{ backgroundColor: "#FDFAF6" }}>
                <Trophy size={32} strokeWidth={1.2} style={{ color: "#D4A843" }} />
                <p className="text-sm font-semibold mt-3" style={{ color: "#6B2D2D" }}>
                  Todavía no hay tablas disponibles
                </p>
                <p className="text-xs text-gray-400 mt-1.5 text-center max-w-xs leading-relaxed">
                  Cuando se jueguen las primeras fechas, acá vas a ver las tablas de posiciones de cada divisional.
                </p>
              </div>
            ) : (
              <div className="px-4 py-4 sm:px-5" style={{ backgroundColor: "#FDFAF6" }}>
                {/* Category tabs */}
                <div className="flex gap-1.5 overflow-x-auto pb-3 -mx-1 px-1 scrollbar-hide">
                  {leagueSeries.map(s => (
                    <button
                      key={s.label}
                      onClick={() => setActiveLeagueTab(s.label)}
                      className={`px-3 py-1.5 rounded-full text-xs font-semibold whitespace-nowrap transition-colors ${
                        activeLeagueCtx?.label === s.label ? "text-white" : "text-gray-500 bg-white hover:bg-gray-100"
                      }`}
                      style={activeLeagueCtx?.label === s.label ? { backgroundColor: "#6B2D2D" } : {}}
                    >
                      {seriesTabName(s, leagueSeries)}
                    </button>
                  ))}
                </div>

                {activeLeagueCtx && (
                  <>

                    <div className="rounded-xl overflow-hidden border mb-4" style={{ borderColor: "#E8DDD0" }}>
                      <StandingsTable ctx={activeLeagueCtx} />
                    </div>

                    {activeLeagueCtx.scorers.length > 0 && (
                      <div className="rounded-xl overflow-hidden border mb-4" style={{ borderColor: "#E8DDD0" }}>
                        <div className="px-4 py-2.5 text-[11px] font-bold uppercase tracking-[0.15em]"
                          style={{ backgroundColor: "#6B2D2D", color: "white" }}>
                          Goleadores
                        </div>
                        <div className="divide-y divide-[#F0E8DF]">
                          {activeLeagueCtx.scorers.slice(0, 8).map((s, i) => {
                            const isClt = s.institution.toUpperCase().includes("CARRASCO LAWN TENNIS")
                            return (
                              <div key={i} className="px-4 py-2.5 flex items-center justify-between"
                                style={{ backgroundColor: isClt ? "#D4A84322" : i % 2 === 0 ? "#FDFAF6" : "white" }}>
                                <div className="flex items-center gap-2 min-w-0">
                                  <span className="text-xs w-5 text-center shrink-0" style={{ color: "#9B8B7A" }}>{i + 1}</span>
                                  <span className="text-xs font-semibold truncate" style={{ color: isClt ? "#6B2D2D" : "#3A1A1A", fontWeight: isClt ? 700 : 600 }}>
                                    {toProperCase(s.player)}
                                  </span>
                                  <span className="text-[10px] text-gray-400 truncate hidden sm:block">
                                    {isClt ? "CLT" : toProperCase(s.institution)}
                                  </span>
                                </div>
                                <span className="text-sm font-bold shrink-0 ml-2" style={{ color: "#6B2D2D" }}>{s.goals}</span>
                              </div>
                            )
                          })}
                        </div>
                      </div>
                    )}
                  </>
                )}
              </div>
            )}
          </>
        )}

        {/* ════════════════════════════════════════════════════════════════════ */}
        {/* SECTION 3: Últimos Resultados                                       */}
        {/* ════════════════════════════════════════════════════════════════════ */}
        {activeSection === "resultados" && (
          <WeekendResults
            matches={seasonMatches}
            onMatchClick={openMatchModal}
          />
        )}
      </div>

      {/* ── Match Modal ── */}
      {modalMatch && modalDetail && (
        <MatchModal
          match={modalMatch}
          detail={modalDetail}
          onClose={() => { setModalMatch(null); setModalDetail(null) }}
          allMatches={seasonMatches}
        />
      )}
    </div>
  )
}
