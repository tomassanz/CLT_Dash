"use client"
import { useEffect, useState } from "react"
import { Trophy, ArrowUpRight } from "lucide-react"

// Acceso destacado al Campeonato Interno del CLT (sitio aparte).
// Temporal: se oculta solo al terminar el domingo 13/12/2026 (hora de Uruguay).
// Como el sitio es estático, el vencimiento se chequea en el navegador.
// Para sacarlo antes o extenderlo, cambiar SHOW_UNTIL (o borrar el componente
// y su uso en app/page.tsx).
const TOURNAMENT_URL = "https://torneo-interno-clt.vercel.app/?utm_source=cltfutbol&utm_medium=home"
const SHOW_UNTIL = new Date("2026-12-14T00:00:00-03:00")

function isActive() {
  return Date.now() < SHOW_UNTIL.getTime()
}

export default function InternalTournamentBanner() {
  const [active, setActive] = useState(isActive)

  useEffect(() => {
    setActive(isActive())
  }, [])

  if (!active) return null

  return (
    <a
      href={TOURNAMENT_URL}
      target="_blank"
      rel="noopener noreferrer"
      className="group mt-7 sm:mt-8 mx-auto flex items-center gap-4 w-full max-w-xl rounded-xl px-5 py-4 sm:px-6 sm:py-5 text-left shadow-lg transition-transform duration-200 hover:scale-[1.02] active:scale-[0.99]"
      style={{ backgroundColor: "#D4A843", boxShadow: "0 0 0 4px #D4A84333, 0 10px 30px -10px #000" }}
    >
      <span
        className="flex-shrink-0 w-12 h-12 sm:w-14 sm:h-14 rounded-full flex items-center justify-center"
        style={{ backgroundColor: "#6B2D2D" }}
      >
        <Trophy className="w-6 h-6 sm:w-7 sm:h-7" style={{ color: "#D4A843" }} />
      </span>
      <span className="flex-1 min-w-0">
        <span className="block text-[10px] sm:text-xs font-bold uppercase tracking-[0.2em]" style={{ color: "#6B2D2D" }}>
          Ya se juega
        </span>
        <span className="block font-display text-2xl sm:text-3xl font-black uppercase leading-none mt-1" style={{ color: "#2A1010" }}>
          Campeonato Interno
        </span>
        <span className="block text-xs sm:text-sm font-semibold mt-1.5" style={{ color: "#3A1A1A" }}>
          Partidos, resultados y tablas del torneo del club
        </span>
      </span>
      <ArrowUpRight
        className="flex-shrink-0 w-7 h-7 transition-transform duration-200 group-hover:translate-x-0.5 group-hover:-translate-y-0.5"
        style={{ color: "#6B2D2D" }}
      />
    </a>
  )
}
