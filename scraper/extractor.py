"""
extractor.py — Extractor histórico de partidos de CLT en la Liga Universitaria

Uso:
    python extractor.py --full              # extrae todas las temporadas (90-112)
    python extractor.py --incremental       # temporada actual (la del año calendario o la última con datos)
    python extractor.py --refetch-empty     # reintenta partidos sin alineación (última temporada)
    python extractor.py --refetch-empty 113 # idem, temporada específica
    python extractor.py --refetch-empty all # idem, todas las temporadas

Genera: clt.db (SQLite) en el directorio donde se corre el script.
"""

import argparse
import logging
import sqlite3
import time
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

import requests

# ──────────────────────────────────────────────────────────────────────────────
# Configuración
# ──────────────────────────────────────────────────────────────────────────────

BASE_URL        = "https://ligauniversitaria.org.uy/detallefechas/api.php"
BASE_URL_POS    = "https://ligauniversitaria.org.uy/posiciones/api.php"
BASE_URL_GOL    = "https://ligauniversitaria.org.uy/goleadores/api.php"
BASE_URL_VALLA  = "https://ligauniversitaria.org.uy/valla_menos_vencida/api.php"
BASE_URL_PROX   = "https://ligauniversitaria.org.uy/partidos/api.php"
BASE_URL_RES    = "https://ligauniversitaria.org.uy/resultados/api.php"
CONFIG_URL      = "https://ligauniversitaria.org.uy/config/config.json"
CUP_TORNEO      = "1"   # Copa de Campeones en el Sistema B (torneo=1, categoría de cada división)
SPORT     = "FÚTBOL"
SPORT_API = "F"   # las APIs nuevas usan "F" en vez de "FÚTBOL"
TEAM      = "CARRASCO LAWN TENNIS"
DB_PATH   = Path(__file__).parent / "clt.db"

# Rango de temporadas conocido (90 = más antigua, busca la más reciente al arrancar)
SEASON_MIN = 90
SEASON_MAX_PROBE = 120  # límite de búsqueda automática de la última temporada

RPS         = 4          # requests por segundo máximo
TIMEOUT     = 20         # segundos por request
RETRIES     = 4          # intentos antes de marcar como error
SAMPLE_SIZE = 3          # fechas a muestrear por serie para detectar si CLT jugó ahí

# ──────────────────────────────────────────────────────────────────────────────
# Logging
# ──────────────────────────────────────────────────────────────────────────────

logging.basicConfig(
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%H:%M:%S",
    level=logging.INFO,
)
log = logging.getLogger("clt")

# ──────────────────────────────────────────────────────────────────────────────
# HTTP — rate limiting + retries
# ──────────────────────────────────────────────────────────────────────────────

_session = requests.Session()
_last_ts  = 0.0

def _throttle():
    global _last_ts
    gap = (1.0 / RPS) - (time.monotonic() - _last_ts)
    if gap > 0:
        time.sleep(gap)
    _last_ts = time.monotonic()

def api_get(params: dict):
    """
    Hace GET a la API con throttling y retries.
    Devuelve la respuesta JSON (lista o dict) o None si falló todo.
    """
    for attempt in range(RETRIES):
        try:
            _throttle()
            r = _session.get(BASE_URL, params=params, timeout=TIMEOUT)
            r.raise_for_status()
            return r.json()
        except requests.RequestException as exc:
            if attempt == RETRIES - 1:
                log.warning("GET falló definitivamente: %s | %s", params, exc)
                return None
            backoff = 2 ** attempt
            log.debug("Retry %d en %ds | %s", attempt + 1, backoff, exc)
            time.sleep(backoff)
        except Exception as exc:
            # JSON decode error u otro
            log.warning("Respuesta inválida: %s | %s", params, exc)
            return None

def safe_list(data) -> list | None:
    """
    Normaliza la respuesta de la API a lista o None.
    - Lista vacía []  → None (sin datos, no es error)
    - Dict {"error"} → None
    - Lista con items → la lista
    - None            → None
    """
    if data is None:
        return None
    if isinstance(data, dict):
        # {"error": "..."} — la API devuelve esto cuando no hay registros
        return None
    if isinstance(data, list):
        return data if data else None
    return None

# ──────────────────────────────────────────────────────────────────────────────
# Endpoints
# ──────────────────────────────────────────────────────────────────────────────

def get_torneos(season: int) -> list:
    data = api_get({"action": "cargarTorneos", "temporada": str(season), "deporte": SPORT})
    return safe_list(data) or []

def get_series(season: int, torneo: str) -> list:
    data = api_get({"action": "cargarSeries", "temporada": str(season), "deporte": SPORT, "torneo": torneo})
    return safe_list(data) or []

def get_fechas(season: int, torneo: str, serie: str) -> list:
    data = api_get({"action": "cargarFechas", "temporada": str(season), "deporte": SPORT,
                    "torneo": torneo, "serie": serie})
    return safe_list(data) or []

def get_partidos(season: int, torneo: str, serie: str, fecha) -> list:
    data = api_get({"action": "cargarPartidos", "temporada": str(season), "deporte": SPORT,
                    "torneo": torneo, "serie": serie, "fecha": str(fecha)})
    return safe_list(data) or []

def get_titulares(side: str, match_id: str) -> list:
    data = api_get({"action": f"Titulares {side}", "id": match_id})
    return safe_list(data) or []

def get_cambios(side: str, match_id: str) -> list:
    data = api_get({"action": f"Cambios{side}", "id": match_id})
    return safe_list(data) or []

def get_goles(side: str, match_id: str) -> list:
    data = api_get({"action": f"Goles{side}", "id": match_id})
    return safe_list(data) or []

def get_amonestados(side: str, match_id: str) -> list:
    data = api_get({"action": f"Amonestados {side}", "id": match_id})
    return safe_list(data) or []

def get_expulsados(side: str, match_id: str) -> list:
    data = api_get({"action": f"Expulsados {side}", "id": match_id})
    return safe_list(data) or []

def api_get_url(url: str, params: dict):
    """GET a una URL arbitraria con throttling y retries."""
    for attempt in range(RETRIES):
        try:
            _throttle()
            r = _session.get(url, params=params, timeout=TIMEOUT)
            r.raise_for_status()
            return r.json()
        except requests.RequestException as exc:
            if attempt == RETRIES - 1:
                log.warning("GET falló definitivamente: %s | %s", params, exc)
                return None
            backoff = 2 ** attempt
            time.sleep(backoff)
        except Exception as exc:
            log.warning("Respuesta inválida: %s | %s", params, exc)
            return None

# ──────────────────────────────────────────────────────────────────────────────
# SQLite — setup
# ──────────────────────────────────────────────────────────────────────────────

def db_connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn

def db_init(conn: sqlite3.Connection):
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS matches (
            id              TEXT PRIMARY KEY,
            season          INTEGER NOT NULL,
            tournament      TEXT NOT NULL,
            series          TEXT NOT NULL,
            round           TEXT NOT NULL,
            datetime        TEXT,
            venue           TEXT,
            home_team       TEXT,
            away_team       TEXT,
            score_home      INTEGER,
            score_away      INTEGER,
            clt_side        TEXT CHECK(clt_side IN ('home','away')),
            clt_goals_for   INTEGER,
            clt_goals_against INTEGER,
            result          TEXT CHECK(result IN ('W','D','L'))
        );

        CREATE TABLE IF NOT EXISTS players (
            carne   TEXT PRIMARY KEY,
            name    TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS match_starters (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            match_id      TEXT NOT NULL REFERENCES matches(id),
            player_carne  TEXT,
            player_name   TEXT,
            shirt_number  TEXT,
            is_captain    INTEGER DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS match_subs (
            id                INTEGER PRIMARY KEY AUTOINCREMENT,
            match_id          TEXT NOT NULL REFERENCES matches(id),
            player_out_carne  TEXT,
            player_out_name   TEXT,
            player_in_carne   TEXT,
            player_in_name    TEXT,
            shirt_number      TEXT,
            minute            TEXT
        );

        CREATE TABLE IF NOT EXISTS match_goals (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            match_id      TEXT NOT NULL REFERENCES matches(id),
            player_carne  TEXT,
            player_name   TEXT,
            minute        TEXT,
            is_own_goal   INTEGER DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS match_yellows (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            match_id      TEXT NOT NULL REFERENCES matches(id),
            player_name   TEXT
        );

        CREATE TABLE IF NOT EXISTS match_reds (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            match_id      TEXT NOT NULL REFERENCES matches(id),
            player_name   TEXT,
            observations  TEXT
        );

        -- Tabla de control: qué matches ya fueron procesados con detalle
        CREATE TABLE IF NOT EXISTS processed_matches (
            match_id TEXT PRIMARY KEY,
            processed_at TEXT DEFAULT (datetime('now'))
        );

        -- Tabla de posiciones de la liga por temporada/torneo/serie
        CREATE TABLE IF NOT EXISTS league_standings (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            season      INTEGER NOT NULL,
            tournament  TEXT NOT NULL,
            series      TEXT NOT NULL,
            rank        INTEGER NOT NULL,
            institution TEXT NOT NULL,
            pj          INTEGER,
            pg          INTEGER,
            pe          INTEGER,
            pp          INTEGER,
            gf          INTEGER,
            gc          INTEGER,
            points      INTEGER,
            UNIQUE(season, tournament, series, institution)
        );

        -- Goleadores de la liga por temporada/torneo/serie
        CREATE TABLE IF NOT EXISTS league_scorers (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            season      INTEGER NOT NULL,
            tournament  TEXT NOT NULL,
            series      TEXT NOT NULL,
            player_name TEXT NOT NULL,
            institution TEXT NOT NULL,
            goals       INTEGER,
            UNIQUE(season, tournament, series, player_name, institution)
        );

        -- Valla menos vencida por temporada/torneo/serie
        CREATE TABLE IF NOT EXISTS league_goalkeepers (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            season        INTEGER NOT NULL,
            tournament    TEXT NOT NULL,
            series        TEXT NOT NULL,
            player_name   TEXT NOT NULL,
            institution   TEXT NOT NULL,
            goals_received INTEGER,
            matches       INTEGER,
            avg_per_match REAL,
            UNIQUE(season, tournament, series, player_name, institution)
        );

        -- Series del Sistema B donde CLT tiene partidos programados pero todavía
        -- no figura en la tabla de posiciones (fase recién creada, sin fechas
        -- jugadas). Así el generador puede mostrar los próximos partidos desde
        -- el día en que la liga publica el fixture, sin esperar a la fecha 1.
        CREATE TABLE IF NOT EXISTS league_clt_series (
            season  INTEGER NOT NULL,
            label   TEXT NOT NULL,
            PRIMARY KEY (season, label)
        );

        -- Series de la Copa de Campeones (eliminación directa) donde juega CLT.
        -- La copa usa torneo=1 y la categoría de cada división (2 = Reserva,
        -- 32 = Presenior...), una serie por ronda (THR8 octavos, THR4 cuartos,
        -- RTHS semis...). Se guarda la categoría porque el label T1/serie no la
        -- trae, y no se guarda tabla de posiciones: no es una liga.
        CREATE TABLE IF NOT EXISTS league_clt_cup_series (
            season     INTEGER NOT NULL,
            torneo     TEXT NOT NULL,
            categoria  TEXT NOT NULL,
            serie      TEXT NOT NULL,
            PRIMARY KEY (season, torneo, categoria, serie)
        );
    """)
    conn.commit()

# ──────────────────────────────────────────────────────────────────────────────
# SQLite — escritura
# ──────────────────────────────────────────────────────────────────────────────

def upsert_match(conn, match_id, season, tournament, series, round_no,
                  dt, venue, home, away, score_home, score_away, clt_side):
    if clt_side == "home":
        gf = score_home
        ga = score_away
    else:
        gf = score_away
        ga = score_home

    if gf is not None and ga is not None:
        result = "W" if gf > ga else ("D" if gf == ga else "L")
    else:
        result = None

    conn.execute("""
        INSERT INTO matches
            (id, season, tournament, series, round, datetime, venue,
             home_team, away_team, score_home, score_away,
             clt_side, clt_goals_for, clt_goals_against, result)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        ON CONFLICT(id) DO UPDATE SET
            score_home=excluded.score_home,
            score_away=excluded.score_away,
            clt_goals_for=excluded.clt_goals_for,
            clt_goals_against=excluded.clt_goals_against,
            result=excluded.result
    """, (match_id, season, tournament, series, str(round_no), dt, venue,
          home, away, score_home, score_away, clt_side, gf, ga, result))

def upsert_player(conn, carne: str, name: str):
    if not carne:
        return
    conn.execute("""
        INSERT INTO players (carne, name) VALUES (?,?)
        ON CONFLICT(carne) DO UPDATE SET name=excluded.name
    """, (carne.strip(), name.strip() if name else ""))

def insert_starters(conn, match_id: str, starters: list):
    conn.execute("DELETE FROM match_starters WHERE match_id=?", (match_id,))
    for p in starters:
        carne = str(p.get("carne") or "").strip()
        name  = str(p.get("Nombre") or "").strip()
        shirt = str(p.get("camiseta") or "").strip()
        cap   = 1 if str(p.get("Capitan") or "").strip() else 0
        conn.execute(
            "INSERT INTO match_starters (match_id,player_carne,player_name,shirt_number,is_captain) VALUES (?,?,?,?,?)",
            (match_id, carne, name, shirt, cap)
        )
        upsert_player(conn, carne, name)

def insert_subs(conn, match_id: str, subs: list):
    conn.execute("DELETE FROM match_subs WHERE match_id=?", (match_id,))
    for s in subs:
        out_carne = str(s.get("CarneSale") or "").strip()
        out_name  = str(s.get("Jug_Sale")  or "").strip()
        in_carne  = str(s.get("CarneEntra") or "").strip()
        in_name   = str(s.get("Jug_Entra")  or "").strip()
        shirt     = str(s.get("camiseta")   or "").strip()
        minute    = str(s.get("minutos")    or "").strip()
        conn.execute(
            "INSERT INTO match_subs (match_id,player_out_carne,player_out_name,player_in_carne,player_in_name,shirt_number,minute) VALUES (?,?,?,?,?,?,?)",
            (match_id, out_carne, out_name, in_carne, in_name, shirt, minute)
        )
        upsert_player(conn, out_carne, out_name)
        upsert_player(conn, in_carne, in_name)

def insert_goals(conn, match_id: str, goals: list, clt_side_api: str):
    """
    EnContra en la API significa "gol en contra del locatario".
    - Si CLT es Locatario: EnContra=1 → autogol de CLT (own_goal=True)
    - Si CLT es Visitante: EnContra=1 → gol de CLT a favor (own_goal=False)
                           EnContra=0 → autogol de CLT (own_goal=True)
    """
    conn.execute("DELETE FROM match_goals WHERE match_id=?", (match_id,))
    clt_is_visitor = (clt_side_api == "Visitante")
    for g in goals:
        carne      = str(g.get("carne")   or "").strip()
        name       = str(g.get("Nombre")  or "").strip()
        minute     = str(g.get("minutos") or "").strip()
        en_contra  = str(g.get("EnContra") or "0") == "1"
        # XOR: visitante invierte el sentido de EnContra
        own        = 1 if (en_contra != clt_is_visitor) else 0
        conn.execute(
            "INSERT INTO match_goals (match_id,player_carne,player_name,minute,is_own_goal) VALUES (?,?,?,?,?)",
            (match_id, carne, name, minute, own)
        )
        upsert_player(conn, carne, name)

def insert_yellows(conn, match_id: str, yellows: list):
    conn.execute("DELETE FROM match_yellows WHERE match_id=?", (match_id,))
    for y in yellows:
        name = str(y.get("Nombre") or "").strip()
        conn.execute(
            "INSERT INTO match_yellows (match_id,player_name) VALUES (?,?)",
            (match_id, name)
        )

def insert_reds(conn, match_id: str, reds: list):
    conn.execute("DELETE FROM match_reds WHERE match_id=?", (match_id,))
    for r in reds:
        name = str(r.get("Nombre") or "").strip()
        obs  = str(r.get("observaciones") or "").strip()
        conn.execute(
            "INSERT INTO match_reds (match_id,player_name,observations) VALUES (?,?,?)",
            (match_id, name, obs)
        )

def mark_processed(conn, match_id: str):
    conn.execute(
        "INSERT OR REPLACE INTO processed_matches (match_id) VALUES (?)", (match_id,)
    )

def is_processed(conn, match_id: str) -> bool:
    row = conn.execute(
        "SELECT 1 FROM processed_matches WHERE match_id=?", (match_id,)
    ).fetchone()
    return row is not None

# ──────────────────────────────────────────────────────────────────────────────
# Lógica de extracción
# ──────────────────────────────────────────────────────────────────────────────

def normalize_score(val):
    try:
        return int(val)
    except (TypeError, ValueError):
        return None

def calendar_season() -> int:
    """Temporada del año calendario en Uruguay: 2026 → 113, 2027 → 114."""
    return datetime.now(timezone(timedelta(hours=-3))).year - 1913

def detect_latest_season() -> int:
    """Busca la última temporada que tiene torneos, empezando desde SEASON_MAX_PROBE."""
    log.info("Detectando temporada más reciente...")
    for s in range(SEASON_MAX_PROBE, SEASON_MIN - 1, -1):
        torneos = get_torneos(s)
        if torneos:
            log.info("Temporada más reciente con datos: %d", s)
            return s
    return SEASON_MIN

def process_match_detail(conn, match_id: str, clt_side_api: str):
    """
    Descarga y guarda titulares, cambios, goles, amarillas y rojas del lado CLT.
    clt_side_api es "Locatario" o "Visitante".

    Si todas las llamadas vuelven vacías, NO marca el partido como procesado:
    la liga normalmente carga las alineaciones varias horas/días después del
    partido y queremos reintentar en la próxima corrida del cron.
    """
    log.debug("  Detalle match %s (%s)", match_id, clt_side_api)

    titulares  = get_titulares(clt_side_api, match_id)
    cambios    = get_cambios(clt_side_api, match_id)
    goles      = get_goles(clt_side_api, match_id)
    amarillas  = get_amonestados(clt_side_api, match_id)
    rojas      = get_expulsados(clt_side_api, match_id)

    insert_starters(conn, match_id, titulares)
    insert_subs(conn, match_id, cambios)
    insert_goals(conn, match_id, goles, clt_side_api)
    insert_yellows(conn, match_id, amarillas)
    insert_reds(conn, match_id, rojas)

    has_data = bool(titulares) or bool(cambios) or bool(goles) or bool(amarillas) or bool(rojas)
    if has_data:
        mark_processed(conn, match_id)
    else:
        log.info("  ⚠ Match %s sin alineaciones todavía — se reintentará la próxima vez", match_id)
    conn.commit()

def process_round(conn, season: int, torneo: str, serie: str, round_no) -> list:
    """
    Descarga los partidos de una fecha y procesa los de CLT.
    Devuelve lista de match_ids de CLT encontrados.
    """
    data = api_get({"action": "cargarPartidos", "temporada": str(season), "deporte": SPORT,
                    "torneo": torneo, "serie": serie, "fecha": str(round_no)})
    partidos = safe_list(data) or []
    if data is None:
        log.warning("  ⚠ API falló para fecha %s de %s / %s (S%d) — posibles datos perdidos",
                    round_no, torneo, serie, season)
    clt_matches = []

    for p in partidos:
        home = (p.get("Locatario") or "").strip().upper()
        away = (p.get("Visitante") or "").strip().upper()
        if TEAM not in home and TEAM not in away:
            continue

        match_id    = str(p.get("ID") or "").strip()
        if not match_id:
            continue

        clt_side_api = "Locatario" if TEAM in home else "Visitante"
        clt_side_db  = "home"      if TEAM in home else "away"

        score_home = normalize_score(p.get("GL"))
        score_away = normalize_score(p.get("GV"))

        upsert_match(conn, match_id, season, torneo, serie, round_no,
                      p.get("Fecha_Hora"), p.get("Cancha"),
                      p.get("Locatario"), p.get("Visitante"),
                      score_home, score_away, clt_side_db)
        conn.commit()

        clt_matches.append((match_id, clt_side_api))

    return clt_matches

def clt_in_sample(conn, season, torneo, serie, sample_rounds) -> bool:
    """Muestrea algunas fechas para ver si CLT aparece en esa serie."""
    for rn in sample_rounds:
        clt = process_round(conn, season, torneo, serie, rn)
        if clt:
            return True
    return False

def fetch_league_season_data(conn, season: int, allow_bruteforce: bool = True):
    """
    Descubre y guarda posiciones, goleadores y valla de la liga para todas las series
    donde CLT aparece en esa temporada.

    `allow_bruteforce=False` en pretemporada (CLT todavía sin partidos jugados):
    las tablas están vacías, así que el barrido de respaldo no encontraría nada y
    solo sumaría ~6 minutos a cada corrida.

    Las APIs de posiciones/goleadores/valla usan un esquema de parámetros diferente
    al de detallefechas: torneo=<id_numerico> y serie=<codigo_corto> (ej: AT, APD, BT...).
    Se prueban combinaciones para encontrar las que contienen a CLT.
    """
    # Combinaciones conocidas y validadas (torneo_str, categoria_str, serie_code)
    # Validadas en vivo el 14/04/2026 para temporada 113
    KNOWN_CATEGORY_COMBOS = [
        ("2",  "1",  "A"),      # Mayores Divisional A
        ("2",  "1",  "AT"),     # Mayores Apertura (temporadas anteriores)
        ("2",  "1",  "APD"),    # Mayores Clausura (temporadas anteriores)
        ("2B", "2",  "RS1"),    # Reserva
        ("20", "20", "20A"),    # Sub-20
        ("18", "18", "18-3-"),  # Sub-18 Divisional 3
        ("16", "16", "16-3-"),  # Sub-16 Divisional 3
        ("14", "14", "S14S1"),  # Sub-14 Serie 1
        ("32", "32", "PSB"),    # Presenior / Más 32
        ("40", "40", "M40S2"),  # Más 40
        ("48", "48", "48R1"),   # Más 48 — validado 27/04/2026
    ]

    # Brute-force de mayores — SOLO se usa como respaldo si config.json no responde.
    # Son 253 combinaciones y cada sondeo tarda ~1,5s contra la API de la liga:
    # unos 6 minutos. config.json lista las mismas series (y las de la 2ª fase)
    # de forma exacta, así que cuando está disponible reemplaza a este barrido.
    SERIE_CODES = [
        "AT", "APD", "BT", "BPD", "CT", "CPD", "DT", "DPD",
        "ET", "EPD", "FT", "FPD", "GT", "GPD", "HT", "HPD",
        "A", "B", "C", "D", "E", "F", "G",
    ]
    TORNEO_IDS = range(1, 12)

    def _try_combo(torneo_str: str, categoria_str: str, serie_code: str,
                   check_upcoming: bool = True) -> bool:
        """
        Prueba una combinación y guarda los datos si CLT aparece. Retorna True si encontró.
        `check_upcoming=False` en el brute-force: son 253 combos casi todos vacíos y
        mirar el fixture de cada uno duplicaría ese barrido (~6 min más).
        """
        common = {
            "temporada": str(season),
            "deporte":   SPORT_API,
            "torneo":    torneo_str,
            "categoria": categoria_str,
            "serie":     serie_code,
        }

        label = f"T{torneo_str}/{serie_code}"
        pos_data = safe_list(api_get_url(BASE_URL_POS, {**common, "action": "cargarPosiciones"})) or []
        clt_in = any(TEAM in (row.get("Institucion") or "").upper() for row in pos_data)
        if not clt_in:
            # Fase recién creada: la tabla viene vacía (o casi) hasta que se juega
            # la fecha 1, pero el fixture ya puede estar publicado. Solo se mira
            # el fixture en ese caso para no sumar un request por cada serie ajena.
            barely_started = max((_int(r.get("PJ")) or 0 for r in pos_data), default=0) <= 1
            if check_upcoming and barely_started and _clt_in_upcoming(common):
                log.info("  [S%d] Liga %s — CLT tiene partidos programados (sin tabla todavía)",
                         season, label)
                conn.execute("INSERT OR IGNORE INTO league_clt_series (season, label) VALUES (?,?)",
                             (season, label))
                conn.commit()
                return True
            return False

        log.info("  [S%d] Liga %s — CLT encontrado (%d equipos)", season, label, len(pos_data))

        # Guardar posiciones
        conn.execute(
            "DELETE FROM league_standings WHERE season=? AND tournament=? AND series=?",
            (season, label, label)
        )
        for rank, row in enumerate(pos_data, start=1):
            conn.execute("""
                INSERT OR REPLACE INTO league_standings
                    (season, tournament, series, rank, institution, pj, pg, pe, pp, gf, gc, points)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?)
            """, (
                season, label, label, rank,
                (row.get("Institucion") or "").strip(),
                _int(row.get("PJ")), _int(row.get("PG")), _int(row.get("PE")),
                _int(row.get("PP")), _int(row.get("GF")), _int(row.get("GC")),
                _int(row.get("Puntos")),
            ))

        # Goleadores
        gol_data = safe_list(api_get_url(BASE_URL_GOL, {**common, "action": "cargarPartidos"}))
        if gol_data:
            conn.execute(
                "DELETE FROM league_scorers WHERE season=? AND tournament=? AND series=?",
                (season, label, label)
            )
            for row in gol_data:
                conn.execute("""
                    INSERT OR REPLACE INTO league_scorers
                        (season, tournament, series, player_name, institution, goals)
                    VALUES (?,?,?,?,?,?)
                """, (
                    season, label, label,
                    (row.get("Jugador") or "").strip(),
                    (row.get("Institucion") or "").strip(),
                    _int(row.get("goles")),
                ))
            log.info("    ↳ goleadores: %d", len(gol_data))

        # Valla
        valla_data = safe_list(api_get_url(BASE_URL_VALLA, {**common, "action": "cargarPartidos"}))
        if valla_data:
            conn.execute(
                "DELETE FROM league_goalkeepers WHERE season=? AND tournament=? AND series=?",
                (season, label, label)
            )
            for row in valla_data:
                gr  = _int(row.get("GR"))
                pts = _int(row.get("partidos"))
                try:
                    avg = float(row.get("ppp") or 0)
                except (TypeError, ValueError):
                    avg = (gr / pts) if pts else 0.0
                conn.execute("""
                    INSERT OR REPLACE INTO league_goalkeepers
                        (season, tournament, series, player_name, institution, goals_received, matches, avg_per_match)
                    VALUES (?,?,?,?,?,?,?,?)
                """, (
                    season, label, label,
                    (row.get("Jugador") or "").strip(),
                    (row.get("Institución") or row.get("Institucion") or "").strip(),
                    gr, pts, round(avg, 4),
                ))
            log.info("    ↳ valla: %d", len(valla_data))

        conn.commit()
        return True

    found_any = False
    tried: set[tuple[str, str, str]] = set()

    # 1) Probar primero los combos conocidos (categorías no-mayores que el brute-force no cubre)
    for torneo_str, categoria_str, serie_code in KNOWN_CATEGORY_COMBOS:
        tried.add((torneo_str, categoria_str, serie_code))
        if _try_combo(torneo_str, categoria_str, serie_code):
            found_any = True

    # 2) Series publicadas en config.json — es la única forma de enterarse de las
    #    series que la liga crea en la segunda fase (Rueda 2, Copa de Oro, Título...).
    #    Solo se prueban las de los torneos/categorías donde CLT juega: el resto
    #    son secciones de otros clubes y solo gastarían requests.
    clt_pairs = {(t, c) for t, c, _s in KNOWN_CATEGORY_COMBOS}
    config_combos = get_config_combos(season)
    probed_config = 0
    for combo in config_combos:
        if combo in tried or (combo[0], combo[1]) not in clt_pairs:
            continue
        tried.add(combo)
        probed_config += 1
        if _try_combo(*combo):
            found_any = True
    if config_combos:
        log.info("  [S%d] config.json: %d series sondeadas (de %d)",
                 season, probed_config, len(config_combos))

    # 2b) Copa de Campeones (fin de temporada, eliminación directa). Vive en
    #     torneo=1 con la categoría de cada división, así que el filtro de arriba
    #     no la ve. Son ~25 series cortas: 1-2 requests cada una (~1 minuto).
    clt_categorias = {c for _t, c, _s in KNOWN_CATEGORY_COMBOS} | {t for t, _c, _s in KNOWN_CATEGORY_COMBOS}
    cup_found = 0
    for torneo_str, categoria_str, serie_code in config_combos:
        if torneo_str != CUP_TORNEO or categoria_str not in clt_categorias:
            continue
        if _try_cup_combo(conn, season, torneo_str, categoria_str, serie_code):
            cup_found += 1
    if cup_found:
        log.info("  [S%d] Copa de Campeones: CLT en %d serie(s)", season, cup_found)

    # 3) Brute-force de mayores — SOLO de respaldo: si config.json no respondió, o
    #    si entre los combos conocidos y los de config.json no apareció CLT en
    #    ninguna serie (por ejemplo si la liga renumeró los torneos). Con
    #    config.json OK este barrido es redundante (lista las mismas series de
    #    torneo/categoría 2/1) y costaría ~6 minutos de más en cada corrida.
    if allow_bruteforce and (not config_combos or not found_any):
        log.warning("  [S%d] Respaldo: brute-force de mayores (config_combos=%d, encontrado=%s)",
                    season, len(config_combos), found_any)
        for torneo_id in TORNEO_IDS:
            for serie_code in SERIE_CODES:
                combo = (str(torneo_id), "1", serie_code)
                if combo in tried:
                    continue
                tried.add(combo)
                if _try_combo(*combo, check_upcoming=False):
                    found_any = True

    if not found_any:
        log.debug("  [S%d] No se encontraron tablas de liga con CLT", season)

def _try_cup_combo(conn, season: int, torneo_str: str, categoria_str: str, serie_code: str) -> bool:
    """
    Copa de Campeones: True (y la guarda) si CLT jugó o tiene programado un
    partido en esa serie. Mira primero resultados y, si no está, los próximos.
    """
    common = {
        "temporada": str(season),
        "deporte":   SPORT_API,
        "torneo":    torneo_str,
        "categoria": categoria_str,
        "serie":     serie_code,
    }
    played = safe_list(api_get_url(BASE_URL_RES, {**common, "action": "cargarPartidos"})) or []
    clt_in = any(
        TEAM in (r.get("Locatario") or "").upper() or TEAM in (r.get("Visitante") or "").upper()
        for r in played
    )
    if not clt_in and not _clt_in_upcoming(common):
        return False
    log.info("  [S%d] Copa de Campeones T%s/%s (categoría %s) — CLT encontrado",
             season, torneo_str, serie_code, categoria_str)
    conn.execute(
        "INSERT OR IGNORE INTO league_clt_cup_series (season, torneo, categoria, serie) VALUES (?,?,?,?)",
        (season, torneo_str, categoria_str, serie_code),
    )
    conn.commit()
    return True

def _clt_in_upcoming(common: dict) -> bool:
    """True si CLT aparece en los próximos partidos (partidos/api.php) de la serie."""
    rows = safe_list(api_get_url(BASE_URL_PROX, {**common, "action": "cargarPartidos"})) or []
    return any(
        TEAM in (r.get("Locatario") or "").upper() or TEAM in (r.get("Visitante") or "").upper()
        for r in rows
    )

def get_config_combos(season: int) -> list[tuple[str, str, str]]:
    """
    Lee config.json (lista oficial de secciones del sitio de la liga) y devuelve
    las combinaciones (torneo, categoria, serie) de fútbol de la temporada.
    Si falla la descarga devuelve [] y se sigue solo con los combos conocidos.
    """
    data = api_get_url(CONFIG_URL, {})
    if not isinstance(data, list):
        log.warning("  [S%d] config.json no disponible — solo series conocidas", season)
        return []
    combos: list[tuple[str, str, str]] = []
    for e in data:
        if not isinstance(e, dict):
            continue
        if str(e.get("Temporada", "")).strip() != str(season):
            continue
        if str(e.get("Deporte", "")).strip().upper() != SPORT_API:
            continue
        combo = (
            str(e.get("Torneo", "")).strip(),
            str(e.get("Categoria", "")).strip(),
            str(e.get("Serie", "")).strip(),
        )
        if all(combo) and combo not in combos:
            combos.append(combo)
    log.info("  [S%d] config.json: %d series de fútbol", season, len(combos))
    return combos

def _int(val):
    try:
        return int(val)
    except (TypeError, ValueError):
        return None

def process_series(conn, season: int, torneo: str, serie: str,
                   skip_sampling: bool = False):
    """
    Procesa una serie completa:
    - En modo full: muestrea primero para descartar series sin CLT
    - Si CLT aparece (o skip_sampling=True): descarga todas las fechas + detalles
    """
    fechas = get_fechas(season, torneo, serie)
    if not fechas:
        return

    all_rounds = []
    for f in fechas:
        rn = f.get("fecha") if isinstance(f, dict) else f
        if rn is not None:
            all_rounds.append(rn)

    if not all_rounds:
        return

    if not skip_sampling and len(all_rounds) > SAMPLE_SIZE:
        sample = random.sample(all_rounds, SAMPLE_SIZE)
        found = clt_in_sample(conn, season, torneo, serie, sample)
        if not found:
            log.debug("    CLT no encontrado en muestra → salto serie %s / %s", torneo, serie)
            return
        # Ya procesamos las fechas del sample; procesar el resto
        remaining = [r for r in all_rounds if r not in sample]
        log.info("  [S%d] %s / %s — CLT confirmado, %d fechas restantes",
                 season, torneo, serie, len(remaining))
        for rn in remaining:
            process_round(conn, season, torneo, serie, rn)
    else:
        # Modo incremental o serie muy corta: procesar todas
        log.info("  [S%d] %s / %s — %d fechas", season, torneo, serie, len(all_rounds))
        for rn in all_rounds:
            process_round(conn, season, torneo, serie, rn)

    # Descargar detalles de todos los partidos de CLT de esta serie que no estén procesados
    matches_in_series = conn.execute(
        "SELECT id, clt_side FROM matches WHERE season=? AND tournament=? AND series=?",
        (season, torneo, serie)
    ).fetchall()

    for row in matches_in_series:
        mid = row["id"]
        if is_processed(conn, mid):
            continue
        clt_side_api = "Locatario" if row["clt_side"] == "home" else "Visitante"
        process_match_detail(conn, mid, clt_side_api)
        log.info("    ✓ match %s procesado", mid)

    # (los datos de liga se descargan una vez al finalizar la temporada)

def refetch_empty_matches(conn, season: int | None = None):
    """
    Busca partidos marcados como procesados pero sin datos (sin titulares, goles,
    cambios, amarillas ni rojas), los desmarca y reintenta la descarga del detalle.

    Útil para rescatar partidos donde la liga cargó la alineación después de que
    corrió el cron. Si `season` es None procesa todas las temporadas.
    """
    where_season = ""
    params: tuple = ()
    if season is not None:
        where_season = "AND m.season=?"
        params = (season,)

    rows = conn.execute(f"""
        SELECT m.id, m.clt_side, m.season, m.tournament, m.series, m.round,
               m.home_team, m.away_team
        FROM matches m
        WHERE NOT EXISTS (SELECT 1 FROM match_starters s WHERE s.match_id=m.id)
          AND NOT EXISTS (SELECT 1 FROM match_goals    g WHERE g.match_id=m.id)
          AND NOT EXISTS (SELECT 1 FROM match_subs     u WHERE u.match_id=m.id)
          AND NOT EXISTS (SELECT 1 FROM match_yellows  y WHERE y.match_id=m.id)
          AND NOT EXISTS (SELECT 1 FROM match_reds     r WHERE r.match_id=m.id)
          {where_season}
        ORDER BY m.datetime DESC
    """, params).fetchall()

    if not rows:
        log.info("No hay partidos vacíos para reintentar (season=%s)", season)
        return

    log.info("Reintentando %d partido(s) sin detalle (season=%s)", len(rows), season)
    rescued = 0
    for row in rows:
        mid = row["id"]
        clt_side_api = "Locatario" if row["clt_side"] == "home" else "Visitante"
        # Desmarcar para forzar el reintento
        conn.execute("DELETE FROM processed_matches WHERE match_id=?", (mid,))
        conn.commit()
        log.info("  → S%d %s F%s | %s vs %s | id=%s",
                 row["season"], row["tournament"], row["round"],
                 row["home_team"], row["away_team"], mid)
        process_match_detail(conn, mid, clt_side_api)
        if is_processed(conn, mid):
            rescued += 1

    log.info("Rescatados con datos: %d / %d", rescued, len(rows))


def process_season(conn, season: int, skip_sampling: bool = False,
                   discover_league: bool = False):
    """
    `discover_league=True` (modo incremental): busca las series de CLT en el
    Sistema B aunque la temporada todavía no tenga partidos jugados. Es lo que
    hace aparecer el fixture de una temporada nueva antes del primer partido.
    """
    torneos = get_torneos(season)
    if not torneos:
        log.info("[S%d] Sin torneos en el Sistema A", season)
        if not discover_league:
            return
        torneos = []
    else:
        log.info("[S%d] %d torneos", season, len(torneos))
    for t in torneos:
        torneo = (t.get("nombre") or "").strip()
        if not torneo:
            continue
        series = get_series(season, torneo)
        for s in series:
            serie = (s.get("nombre") or "").strip()
            if not serie:
                continue
            process_series(conn, season, torneo, serie, skip_sampling=skip_sampling)

    # Descargar datos de liga (posiciones, goleadores, valla) para esta temporada.
    # Si CLT todavía no jugó, solo en modo incremental (pretemporada: se buscan los
    # partidos programados) y sin el barrido de respaldo.
    has_matches = conn.execute(
        "SELECT 1 FROM matches WHERE season=? LIMIT 1", (season,)
    ).fetchone()
    if has_matches or discover_league:
        fetch_league_season_data(conn, season, allow_bruteforce=bool(has_matches))

# ──────────────────────────────────────────────────────────────────────────────
# Entrypoint
# ──────────────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="Extractor CLT — Liga Universitaria")
    group  = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--full",        action="store_true",
                       help="Extrae todas las temporadas (extracción histórica inicial)")
    group.add_argument("--incremental", action="store_true",
                       help="Solo extrae la última temporada con datos (para cron semanal)")
    group.add_argument("--season",      type=int, metavar="N",
                       help="Extrae una temporada específica (ej: --season 111)")
    group.add_argument("--patch",       type=int, metavar="N",
                       help="Re-procesa una temporada sin sampling para recuperar partidos faltantes")
    group.add_argument("--refetch-empty", nargs="?", const="latest", metavar="SEASON",
                       help="Reintenta el detalle (titulares/goles/etc.) de partidos que quedaron sin datos. "
                            "Sin argumento usa la última temporada; pasar 'all' procesa todas, o un número (ej: 113).")
    args = parser.parse_args()

    conn = db_connect()
    db_init(conn)

    latest = detect_latest_season()

    if args.incremental:
        # Desde el 1 de enero se trabaja con la temporada del año nuevo aunque la
        # liga todavía no la haya creado: así el fixture aparece (y el mail del
        # viernes sale) apenas lo publica, sin tocar nada. Mientras no haya nada
        # cada corrida es corta (unos pocos requests).
        latest = max(latest, calendar_season())
        log.info("=== Modo incremental — temporada %d ===", latest)
        process_season(conn, latest, skip_sampling=True, discover_league=True)
        # Rescate de partidos vacíos en la temporada activa (alineaciones que
        # la liga cargó después de la corrida anterior del cron).
        refetch_empty_matches(conn, season=latest)
    elif args.patch:
        log.info("=== Modo patch (sin sampling) — temporada %d ===", args.patch)
        process_season(conn, args.patch, skip_sampling=True)
        refetch_empty_matches(conn, season=args.patch)
    elif args.season:
        log.info("=== Temporada específica: %d ===", args.season)
        process_season(conn, args.season, skip_sampling=False)
    elif args.refetch_empty is not None:
        val = args.refetch_empty
        if val == "all":
            log.info("=== Refetch-empty: TODAS las temporadas ===")
            refetch_empty_matches(conn, season=None)
        else:
            target = latest if val == "latest" else int(val)
            log.info("=== Refetch-empty — temporada %d ===", target)
            refetch_empty_matches(conn, season=target)
    else:
        log.info("=== Modo full — temporadas %d–%d ===", SEASON_MIN, latest)
        for season in range(SEASON_MIN, latest + 1):
            log.info("=== Temporada %d ===", season)
            process_season(conn, season, skip_sampling=False)

    conn.close()
    log.info("Listo. Base de datos: %s", DB_PATH)

if __name__ == "__main__":
    main()
