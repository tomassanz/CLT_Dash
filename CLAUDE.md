# CLT Dashboard — Guía completa para agentes

## Qué es este proyecto

Dashboard web público que muestra toda la historia de partidos de fútbol del **Carrasco Lawn Tennis Club (CLT)** en la **Liga Universitaria de Deportes de Uruguay**. Incluye extracción automática de datos, base de datos local, y un frontend web.

**URL de la API de datos:** `https://ligauniversitaria.org.uy/detallefechas/api.php`
**Costo de infraestructura:** $0 (GitHub Actions + Vercel free tier)
**Usuario:** no técnico — explicar todo en términos simples.

---

## Estado actual del proyecto (al 16/12/2026 — temporada 2026 terminada, 2027 arranca sola)

### 📋 Planes pendientes (NO ejecutar sin coordinar)

| Plan | Archivo | Estado |
|---|---|---|
| Plan de engagement completo | [Plan_engagement.md](Plan_engagement.md) | 🔄 En ejecución — ver estado por feature abajo. |

### 📚 Documentación de APIs (NUEVA — Marzo 2026)

**📁 Carpeta completa:** [`docs/api/`](docs/api/)

Mapeo exhaustivo de TODAS las APIs — **Validado en vivo el 22/03/2026:**

| # | Documento | Para qué | Lectura |
|---|-----------|----------|---------|
| 0️⃣ | **[docs/api/00_INDEX.md](docs/api/00_INDEX.md)** 🎯 | Índice maestro — empieza aquí | 2 min |
| 1️⃣ | **[docs/api/01_DECISION_TREE.md](docs/api/01_DECISION_TREE.md)** 🌳 | Árbol de decisión (qué sistema) | 3 min |
| 2️⃣ | **[docs/api/02_MAP.md](docs/api/02_MAP.md)** 📖 | Mapa exhaustivo con ejemplos | 15 min |
| 3️⃣ | **[docs/api/03_QUICK_REFERENCE.md](docs/api/03_QUICK_REFERENCE.md)** ⚡ | Cheat sheet (guardar bookmark) | 2 min |
| 4️⃣ | **[docs/api/04_COMPARISON.md](docs/api/04_COMPARISON.md)** ⚖️ | Comparativa Sistema A vs B | 10 min |
| 5️⃣ | **[docs/api/05_URLS_EXAMPLES.md](docs/api/05_URLS_EXAMPLES.md)** 🔗 | URLs + ejemplos (curl, Python, JS) | 5 min |
| 🟢 | **[docs/api/07_LIVE_EXAMPLES.md](docs/api/07_LIVE_EXAMPLES.md)** 🟢 | Respuestas REALES consultadas hoy | 3 min |
| 📊 | **[docs/api/06_TECHNICAL_REPORT.json](docs/api/06_TECHNICAL_REPORT.json)** | Reporte técnico (datos crudos) | - |
| 🔧 | **[docs/api/generate_report.py](docs/api/generate_report.py)** | Script validación (regenera reporte) | - |

### URLs de producción
- **Sitio live (Vercel):** https://www.cltfutbol.com.uy — dominio principal, apunta a Vercel
- **Sitio backup (GitHub Pages):** https://tomassanz.github.io/CLT_Dash/ — mirror automático, sin límites de requests
- **GitHub repo:** https://github.com/tomassanz/CLT_Dash (público)
- **Vercel project:** https://vercel.com/tomas-projects-4252e6bd/clt_futbol

### ✅ Completado

| Componente | Estado | Notas |
|---|---|---|
| `scraper/test_api.py` | ✅ Listo | Script de reconocimiento/diagnóstico de la API |
| `scraper/extractor.py` | ✅ Listo | Extractor unificado + tablas de liga (Sistema B) |
| `scraper/json_generator.py` | ✅ Listo | Genera matches, seasons, match details, player_index, players_stats, league_context, last_updated, **fixtures_live** |
| `frontend/` | ✅ En producción | Next.js 16 en https://www.cltfutbol.com.uy |
| **Datos históricos** | ✅ Completos | ~2029 partidos, temporadas 2003–2026 (90–113) |
| **Deploy Vercel** | ✅ Live | Conectado a GitHub — auto-redeploy en cada push a main |
| **GitHub repo** | ✅ Público | https://github.com/tomassanz/CLT_Dash |
| **GitHub Pages (backup)** | ✅ Live | https://tomassanz.github.io/CLT_Dash/ — mirror automático |
| **Static export** | ✅ Listo | `output: "export"` — 0 edge requests en Vercel |
| **APIs de liga (Sistema B)** | ✅ En producción | Tablas T113: Mayores, Reserva, Sub-20, Sub-18, Sub-16, Sub-14, Presenior, Más 40, Más 48 |
| **Modal de partido** | ✅ Listo | `MatchModal.tsx` con flechas ← → para navegar entre partidos filtrados |
| **Página Jugadores mejorada** | ✅ Listo | Filtros de rol/goles/tarjetas, modal con flechas, jugador en URL |
| **Datos T113** | ✅ Completos | 8 categorías (may, res, s20, s18, s16, s14, pre, +40) + tablas de posiciones |
| **Actualidad — Resultados** | ✅ Rediseñado | Nuevo layout: barra de color lateral, marcador grande, CLT siempre a la izquierda, badge V/E/D prominente. Muestra último partido por categoría ordenado por fecha. |
| **Actualidad — Tablas** | ✅ Listo | Standings completos con CLT resaltado + goleadores, tabs por categoría (8 categorías) |
| **Actualidad — Próximos (fixtures live)** | ✅ Listo | `fixtures_live.json` generado por `json_generator.py`: partidos jugados desde la base SQLite (todas las fases) + próximos desde APIs Sistema B, descubriendo las series de cada fase en `config.json`. 9 categorías. Muestra marcador si jugado, cancha si confirmada, badge PRÓXIMO, separador cuando cambia la fase (2ª Rueda, Copa de Oro). Los partidos tentativos (atenuados, borde punteado) solo se generan mientras la liga no cargó la 2ª fase. |
| **Fin de temporada y arranque automático (dic 2026)** | ✅ Listo | El sitio y los mails detectan solos el receso de fin de año y el arranque de la temporada siguiente. No hay que tocar nada en enero ni cuando la liga publique el fixture 2027. Ver "🔁 Fin de temporada y arranque de la siguiente" abajo. |
| **Saludos de fiestas (dic 2026)** | ✅ Listo | Mail de Navidad (24/12) y de Año Nuevo (31/12) a todos los suscriptores, con una animación de fútbol en bordó y dorado. Corre solo todos los años. Ver "🎄 Saludos de fiestas" abajo. |
| **Copa de Campeones (dic 2026)** | ✅ Listo | Partidos jugados y próximos de la copa de fin de temporada (Reserva y Presenior en T113), rotulados por ronda en la página y en el mail. Ver "Copa de Campeones" en la sección de fixtures_live. |
| **Segunda fase (sept 2026)** | ✅ Listo | Cuando arranca la 2ª fase la liga renombra torneos ("Mayores Masculino" → "MAYORES") y crea series nuevas ("SUB18 SERIE 3 RUEDA 2", "SUB14 COPA DE ORO"). Ahora las categorías se detectan por patrón (`classify_category` en Python, `lib/categories.ts` en el frontend) y las series nuevas se descubren solas desde `config.json`. Antes las juveniles quedaban con partidos transparentes y "Últimos resultados" mostraba partidos viejos. |
| **Feature 1.B — Botón Compartir** | ✅ Live | `ShareButton.tsx` en header de `MatchModal`. Native share en mobile, dropdown WhatsApp + copiar link en desktop. Mensaje siempre desde perspectiva CLT. |
| **Feature 1.C — Preview OG por partido** | ✅ Live | `generateMetadata` en `app/partido/[id]/page.tsx`. Lee `matches.json` en build time. Genera título y descripción únicos por partido para preview en WhatsApp/redes. |
| **Feature 1.A — Hero vivo** | ✅ Live | `HeroLiveStrip.tsx` en la home. Bloque superior: mejor resultado reciente (prioriza victorias con más goles, ventana 6-20 días, luego Mayores/Reserva). Bloque inferior: próximo partido aleatorio con foco en el finde. Ambos linkan a Actualidad. |
| **Newsletter — Pop-up suscripción** | ✅ Live | `NewsletterPopup.tsx`. Aparece a los 5s en primera visita. Botón fijo "Suscribirme" siempre visible. Campos: nombre, apellido, email, rol. Guarda en Google Sheets via Apps Script. |
| **Newsletter — Emails automáticos** | ✅ Live | `scraper/send_newsletter.py`. Viernes 12:00 UY: partidos de los próximos 7 días (sábado a viernes — antes era solo sáb/dom/lun y se perdían las categorías que juegan entre semana, como Más 48 los martes) **más los de ese mismo viernes que todavía no empezaron**. Martes: resultados desde el martes anterior (ventana anclada al martes, así un envío atrasado no pierde días). Martes 10:00 UY: resultados últimos 7 días. **Si no hay partidos el finde (parate) o no hay resultados en la semana, NO se envía nada** — el script corta antes de consultar suscriptores. Desde `noticias@cltfutbol.com.uy` via Resend. Throttle de 0.25s entre envíos (Resend limita a 5/seg). **Si la lista no entra en el cupo diario, los que faltan quedan en cola y se envían esa misma noche** (ver "Cola de pendientes" abajo). Link de baja automática en cada email. |
| **Newsletter — Monitor semanal** | ✅ Live | `scraper/monitor_newsletter.py`. Cada **jueves** 11:00 UY manda resumen de suscriptores (total + breakdown por rol) solo a tomas.sanz00@gmail.com. Corre el jueves (no el viernes) para no gastar un email del cupo el día del envío grande, y para avisar con un día de anticipación. Alerta amarilla al 70% del **cupo mensual** (~241 suscriptores) y roja al 85% (~293). |
| **Newsletter — Email de bienvenida** | ✅ Live | `scraper/send_welcome.py` + workflow `newsletter_welcome.yml` (cada hora, minuto 40, **todos los días menos martes y viernes** — los días de envío el cupo se reserva para el newsletter; se reanudan 21:40 UY, así al que se anota esos días le llega esa misma noche). Detecta suscriptores nuevos comparando el Sheet contra `scraper/welcomed_emails.json` (versionado en git) y les manda bienvenida vía Resend. Primera corrida siembra el archivo con los suscriptores existentes sin mandar emails. Si un envío falla por la dirección, se marca igual como saludado para no reintentar cada hora; **si falla por cupo agotado NO se marca** y lo retoma la corrida siguiente. |
| **Newsletter — Cola de pendientes** | ✅ Listo | `scraper/newsletter_queue.json` + workflow `newsletter_drain.yml`. Cuando la lista no entra en el cupo diario de Resend, el envío se detiene al tocar el techo y guarda a quién le falta; esa misma noche, pasado el corte de las 21:00 UY, se drena solo. Ver "Cola de pendientes" abajo. |

### 🔁 Fin de temporada y arranque de la siguiente (agregado 16/12/2026)

La temporada de la liga es el año calendario (temporada = año − 1913: 2026 = T113, 2027 = T114). Antes la página de Actualidad tenía la temporada 113 y "Temporada 2026" escritas fijas en el código, y la temporada nueva recién aparecía cuando se jugaba el primer partido (es cuando entra al Sistema A). Ahora todo el cambio de año es automático.

**Estado de la temporada (`status` en `fixtures_live.json`)** — lo calcula `season_status()` en `json_generator.py`:

| Estado | Cuándo | Qué cambia |
|---|---|---|
| `por_arrancar` | Hay fixture de la temporada pero no se jugó ningún partido | Actualidad: badge "Por arrancar". Portada: "Arranca la temporada 2027 · Mayores · Local". **Primer mail del viernes:** asunto "Arranca la temporada 2027: el CLT juega vs…" y encabezado "¡Arranca la temporada 2027!". Monitor del jueves avisa que ya está el fixture |
| `en_curso` | Hay partidos próximos o el último fue hace menos de 7 días | Nada especial (comportamiento de siempre) |
| `finalizada` | Sin partidos programados, el último hace 7+ días **y** ya es noviembre o el año siguiente | Actualidad: badge "Finalizada" + texto explicando que la 2027 aparece sola. Portada: bloque "Temporada 2026 finalizada · Nos vemos en la temporada 2027". Popup de suscripción: "La temporada 2026 terminó. Suscribite y te avisamos cuando arranque la 2027". Mail de bienvenida: aviso de que por ahora no van a llegar mails. Monitor del jueves: "Temporada terminada, no salen newsletters" |

> La condición del mes existe porque a mitad de año hay parates largos (en 2026, 7 semanas por el Mundial) que no son fin de temporada.

**Los newsletters NO dependen del estado:** el del viernes sale solo si hay partidos en los próximos 7 días y el del martes solo si hubo resultados (ya era así). En el receso no sale nada y en 2027 arrancan solos con el primer fixture.

**Walkovers con fecha ficticia (`"walkover": true` en `fixtures_live.json`):** la liga carga algunos walkovers administrativos sin hora y con una fecha inventada (el de Más 40 vs Sa.Fe.Ma, fecha 12 de la fase regular, figura el **30/12/2026**). Sin la marca, el mail de resultados del martes 05/01/2027 habría salido con ese único partido, y la portada lo habría mostrado como "último resultado" en enero. Se marcan los jugados con cancha "WALKOVER" y sin hora; el mail del martes, la franja de la portada y "Últimos resultados" los ignoran (en el frontend: `isPlaceholderWalkover` en `lib/data.ts`). Los walkovers con hora real (partido que no se presentó ese día) cuentan normal.

**Cómo arranca 2027 sin tocar nada:**

1. **Extractor (`--incremental`):** desde el 1/1 trabaja con la temporada del año calendario (`calendar_season()`), aunque la liga todavía no la haya creado. Busca las series de CLT en el Sistema B aunque no haya partidos jugados (`process_season(..., discover_league=True)`): primero los códigos conocidos y, apenas `config.json` liste la temporada nueva, todas las series de las categorías de CLT, mirando el fixture (`partidos/api.php`) porque las tablas vienen vacías. En pretemporada **no** corre el brute-force de respaldo (no encontraría nada y sumaría ~6 min). Mientras la liga no publique nada cada corrida tarda ~20 segundos. La 2026 deja de actualizarse el 1/1 (ya está cerrada).
2. **Generador:** la temporada de Actualidad es `current_season()` = la más nueva con algo de CLT: partidos en la base **o** series del Sistema B descubiertas por el extractor. Si la temporada nueva aparece pero sin ningún partido publicado (ej. CLT figura en una tabla vacía), sigue mostrando la anterior (si no, el health check del workflow fallaba).
3. **Serie de la fase regular dinámica (`_regular_series`):** de un año a otro CLT puede subir o bajar de divisional y la liga le asigna otro código (en 2026 Más 40 y Presenior subieron de la C a la B). La fase regular es la serie (no copa) cuyo primer partido es el más temprano; ante empate, la de `FIXTURE_CATEGORIES`. Sin esto, en la temporada nueva todos los partidos quedaban rotulados "2ª Fase". La misma serie se usa para rotular las tablas en `league_context.json` (por eso `gen_league_context` ahora corre después de `gen_fixtures_live`).
4. **División del encabezado ("Divisional A"):** si la serie regular cambió respecto de `FIXTURE_CATEGORIES`, se toma del nombre de la serie en el Sistema A (`'DIVISIONAL "B"'` → "Divisional B", `'SUB-18 SERIE 3'` → "Serie 3") y queda vacía hasta que se juega el primer partido.
5. **Frontend:** `app/actualidad/page.tsx` toma la temporada de `fixtures_live.json` (ya no hay `CURRENT_SEASON`). Categorías sin partidos todavía muestran "Todavía no hay partidos programados para X".

**Verificado el 16/12/2026:** con datos reales de 2026 el generador produce exactamente los mismos JSON que antes (solo se agregan `status: "finalizada"` y la marca del walkover). Se simuló el arranque 2027 con un fixture ficticio (Mayores bajando a la "B"): temporada 114, estado `por_arrancar`, partidos sin rotular como 2ª fase, y "Divisional B" apenas se juega la fecha 1.

**Textos de la portada:** el badge "NUEVA PLATAFORMA · 2026" pasó a "LIGA UNIVERSITARIA" (Tomás pidió sacar el "desde 2003"). La sección "Nueva camiseta 2026" se oculta sola cuando `fixtures_live.json` pasa a 2027 (`CAMISETA_YEAR` en `app/page.tsx`; si hay camiseta nueva, cambiar imagen, textos y ese año).

**Qué mirar en marzo/abril 2027 (no hace falta hacer nada, solo confirmar):**

| Síntoma | Causa probable | Solución |
|---|---|---|
| La liga ya publicó el fixture 2027 pero Actualidad sigue en 2026 | `config.json` todavía no lista la temporada 114 y CLT no está en ninguna serie con código conocido | En el log del step "Run incremental extractor" buscar `[S114]`. Se arregla solo cuando la liga actualiza `config.json`; si no, agregar el código nuevo a `KNOWN_CATEGORY_COMBOS` |
| Una categoría 2027 dice "2ª Fase" desde la fecha 1 | La serie regular se detectó mal (por ejemplo, la liga cargó primero una serie de otra fase) | Revisar `series` de esa categoría en `fixtures_live.json`; el primer código es el que se tomó como fase regular |
| El encabezado de una categoría no dice la división | CLT cambió de divisional y todavía no jugó ningún partido | Normal: aparece sola después de la fecha 1 |

### 🎄 Saludos de fiestas (agregado 16/12/2026)

Dos mails al año a todos los suscriptores, agradeciendo por acompañar y hablando de la "familia CLT":

| Cuándo | Asunto | Animación |
|---|---|---|
| 24/12, 10:17 UY | "¡Feliz Navidad, familia CLT! 🎄" | Pelota con gorro de Papá Noel picando, nieve y estrellas doradas (`navidad-clt.gif`, sirve todos los años) |
| 31/12, 10:17 UY | "¡Feliz 2027, familia CLT! 🎆" | "2027" con la pelota en lugar del 0 y fuegos artificiales (`anio-nuevo-2027.gif`, **lleva el año**) |

- **Workflow:** `newsletter_holidays.yml` corre `send_newsletter.py --holiday auto`. El script mira la fecha de Uruguay: 24–25/12 manda Navidad, 31/12–1/1 Año Nuevo, cualquier otro día no hace nada (el día siguiente queda de margen por si GitHub lo dispara muy tarde).
- **Probarlo antes:** Actions → "Newsletter — Saludo de fiestas" → Run workflow → elegir `navidad` o `anio_nuevo` y tildar "solo a mí". Le llega solo a Tomás (gasta 1 mail del cupo). La animación solo se ve si los GIF ya están en `main` (el mail la toma del sitio).
- **Animaciones:** están en `frontend/public/email/` y el mail las carga desde `https://www.cltfutbol.com.uy/email/...`. Se hicieron con `scraper/holiday_gifs.py` (necesita `pip install pillow`, no está en requirements a propósito). En Outlook de escritorio se ve solo el primer cuadro, que ya trae el texto del saludo.
- **⚠️ Para diciembre de 2027:** generar el de Año Nuevo 2028 con `python holiday_gifs.py 2028` y commitearlo. Si nadie lo hace, el mail del 31/12 sale igual pero **sin animación** (el log avisa con un WARN).
- **Cupo:** con ~90 suscriptores entra en el día. Si no entrara, la cola de pendientes funciona igual que con el newsletter: `newsletter_drain.yml` tiene crons extra para la noche del 24 y la del 31.
- El mail de bienvenida en receso dice que no van a llegar "mails de partidos" (los saludos sí llegan).

### 📬 Troubleshooting del newsletter (julio 2026)

La lista de suscriptores vive en Google Sheets y se descarga vía Google Apps Script, que a veces tarda en responder (cold start). `scraper/newsletter_common.py` tiene el `load_subscribers()` compartido con **4 intentos, timeout de 45s y esperas de 5/15/30s entre intentos** — antes fallaba a la primera con `TimeoutError`.

| Síntoma | Causa probable | Solución |
|---|---|---|
| Workflow de newsletter falló con `TimeoutError` en `load_subscribers` | Google Apps Script lento incluso tras 4 intentos | Re-correr manual: Actions → workflow correspondiente → Run workflow |
| Falló el envío a algunos suscriptores | Red o rate limit de Resend | El script reintenta una vez por email; si igual falla, re-correr con el campo "only" con esos emails |
| Monitor no llegó el jueves | Idem timeout | Re-correr manual "Newsletter — Monitor de suscriptores"; no manda emails a suscriptores, solo a Tomás |
| El envío dice "[CUPO] Límite diario alcanzado" | Normal cuando la lista pasa de ~100 | **No hacer nada.** Los pendientes están en `scraper/newsletter_queue.json` y "Newsletter — Enviar pendientes" los manda esa noche después de las 21:00 UY |
| Falló "Newsletter — Enviar pendientes" con "la tanda quedó Xh sin enviar" | La cola no se pudo drenar en 20h: el cupo no alcanzó ni con dos días | Ese envío se perdió para los que quedaban. Señal clara de que hay que migrar de plan/proveedor (ver "Cuándo migrar") |
| Hay un `newsletter_queue.json` viejo en el repo | El drenado quedó a medias | Si tiene más de un día, borrarlo: `git rm scraper/newsletter_queue.json`. El próximo envío lo reemplaza igual |
| A alguien no le llegó el newsletter y a otros sí | Puede ser normal: si hubo 2 tandas, la segunda llega de noche | Mirar el log del envío y el de "Enviar pendientes". Si figura en `pending` y la cola sigue ahí, todavía no le tocó |

### 📧 Límites de Resend y cola de pendientes

**Plan actual:** Resend free — **100 emails/día** y **3.000 emails/mes**.

El día de Resend es un **día calendario UTC**, o sea que **el contador se reinicia a las 21:00 hora de Uruguay** (UTC-3, sin horario de verano). Esto es lo que hace posible la cola de pendientes.

⚠️ **Un mail con varios destinatarios NO ahorra cupo:** cada dirección en `to`, `cc` o `bcc` cuenta como un email aparte. Mandar uno solo con 80 en copia oculta gasta 80, igual que 80 mails separados. No sirve como truco, y encima perdería la personalización y el link de baja individual.

#### Cola de pendientes — cómo funciona

Antes, si la lista pasaba de 100, `send_newsletter.py` mandaba a **100 elegidos al azar** y el resto no recibía nada, sin ningún aviso. Ahora:

1. El envío arranca normal y le manda a todos, uno por uno.
2. Cuando Resend contesta que se agotó el cupo, **se detiene ahí** y guarda en `scraper/newsletter_queue.json` a quién le falta, junto con el asunto y los partidos/resultados de ese envío.
3. `newsletter_drain.yml` corre `--resume` cada hora entre las **21:15 y las 04:15 UY** de los días de envío (martes y viernes de noche). El primer intento cae 15 minutos después del corte, así los pendientes reciben el mail esa misma noche. Hay además un **barrido diario a las 09:15 UY**: si el envío se disparó muy tarde, la cola puede nacer después de la ventana nocturna y así se levanta igual.
4. Cada corrida sin pendientes no hace nada (ni consulta el Sheet), así que reintentar es gratis.

**Detalles que importan:**

- **Los partidos/resultados se guardan en la cola a propósito.** El reintento corre horas más tarde y `fixtures_live.json` puede haber cambiado (un partido ya se jugó). Todos tienen que recibir el mismo email, no uno recalculado.
- **Nadie recibe doble y nadie queda afuera:** la cola es la lista de quienes *no* recibieron. No hay sorteo ni suposiciones sobre el horario.
- **Detección del cupo sin leer textos de error:** un 429 que sobrevive un reintento de 2s no puede ser el límite de 5/segundo (ese se despeja en 2s), así que se trata como cupo diario. Un 402/403 también. Ver `send_email()` en `newsletter_common.py`, que devuelve `SEND_OK` / `SEND_FAILED` / `SEND_QUOTA`.
- **La cola vence a las 20 horas** (`QUEUE_MAX_AGE_HOURS`): no tiene sentido mandar "los partidos de este finde" cuando el finde ya pasó. Si vence con gente adentro, el workflow **falla a propósito** y llega el aviso de GitHub. El barrido diario garantiza que ese aviso llegue dentro de las 24h incluso si el envío salió con horas de retraso (el del 11/09 salió 3h17 tarde).
- **El mail de control del jueves reporta la cola:** dice si el último envío llegó a todos, si hay pendientes esperando las 21:15, o si quedaron perdidos por cupo insuficiente.
- **El cupo diario se reserva para el newsletter:** las bienvenidas no corren martes ni viernes y el monitor pasó al jueves. Los días del cron son UTC, así que la pausa tapa exactamente el día de cupo del envío y las bienvenidas se reanudan a las 00:40 UTC = **21:40 de Uruguay**: a quien se anota un martes o un viernes le llega esa misma noche, no al día siguiente.
- **Orden en la noche del envío:** el drenado corre 21:15 y las bienvenidas 21:40, así el cupo recién renovado va primero a los suscriptores que no recibieron el newsletter.
- **El estado se versiona en git**, igual que `welcomed_emails.json`: los workflows commitean la cola al crearla, al reducirla y al borrarla. Si el borrado no se commiteara, el próximo `--resume` reenviaría a gente que ya recibió.

#### Cuándo migrar

Con la cola, el límite diario ya no corta el envío — solo hace que tarde una noche más. **La pared real pasó a ser el cupo mensual:**

| Suscriptores | Emails/mes | % del cupo | Tandas por envío | |
|---|---|---|---|---|
| 85 (hoy) | ~740 | 25% | 1 | |
| 150 | ~1.300 | 44% | 2 | |
| 241 | ~2.100 | 70% | 3 | ← alerta amarilla del monitor |
| 293 | ~2.550 | 85% | 3 | ← alerta roja del monitor |
| ~345 | ~3.000 | 100% | 4 | ← techo absoluto |

**Alternativas cuando lleguemos al techo:**

| Opción | Costo | Pros | Cons |
|---|---|---|---|
| **Brevo (ex Sendinblue)** | Gratis hasta 9.000/mes (300/día) | Free tier muy generoso; el cambio es una sola función (`send_email`) | Verificar el dominio de nuevo en NIC Uruguay (hasta 24h de propagación) + reputación nueva de envío |
| **Resend Pro** | $20/mes | Mismo código, sube a 50.000 mails/mes, sin límite diario | Pago mensual |
| **AWS SES** | ~$0.10 por 1.000 mails | Muy barato a escala | Setup complejo, requiere verificación AWS |

**Recomendación:** Brevo cuando el monitor avise en amarillo. Ojo que migrar **no** elimina la cola: sirve igual como red de seguridad contra cualquier límite del proveedor nuevo.

### ⏳ Pendiente

| Tarea | Prioridad | Detalle |
|---|---|---|
| **GitHub Actions (cron semanal)** | 🔴 Próxima instancia | `.github/workflows/update.yml`. Corre `extractor.py --incremental` + `json_generator.py` cada domingo y hace push automático. El `json_generator.py` ya incluye fixtures_live al final. |
| **Fixtures: próximos de la 2ª fase** | 🟢 Automático | Los partidos jugados de la 2ª fase ya salen de la base. Los PRÓXIMOS dependen de que `config.json` de la liga publique la serie nueva (ver sección "Segunda fase" abajo). Si una categoría queda sin próximos, revisar el log del cron: "config.json: N series". |
| **Fixtures: partidos suspendidos/reprogramados** | 🟡 Futuro | Como fixtures_live viene directo de la API, si la liga actualiza la fecha de un partido reprogramado, se refleja automáticamente en el próximo `json_generator.py`. |
| **Feature 3.A — Banner de rachas** | ⏸️ Descartado por ahora | Requiere cambios en scraper. Tomas quiere repensarlo. |
| **Feature 2.A — "Hoy hace X años"** | ❌ Descartado | Demasiado dependiente del azar para generar engagement consistente. |

---

## MailerLite — Estado de configuración

Cuenta creada por Tomás (tomas.sanz00@gmail.com). Configuración parcial:

| Ítem | Estado | Valor |
|---|---|---|
| Cuenta | ✅ Creada | Plan gratuito (hasta 1000 suscriptores) |
| Grupo | ✅ Creado | `CLT_FUTBOL` — ID: `187589051074741542` |
| API Key | ✅ Generado | Guardado en Vercel como `MAILERLITE_API_KEY` (pendiente confirmar) |
| Formulario en código | ⏸️ Pendiente | Ver decisión abajo |

### Campos a recopilar en el formulario
- Email
- Nombre y apellido
- Cómo te identificás: Jugador / Técnico / Familiar / Hincha

### Decisión pendiente antes de codear el formulario
El sitio es `output: export` (100% estático). Llamar a la API de MailerLite desde el browser expone el API key públicamente. Opciones:
- **Opción A — Token client-side:** más simple, riesgo bajo (solo podrían inyectar suscriptores falsos). No requiere cambios de arquitectura.
- **Opción B — Serverless:** sacar `output: export`, agregar una API route de Next.js que recibe el form y llama a MailerLite server-side. Token nunca expuesto. Requiere cambiar Vercel de static a Node.js runtime.

**Recomendación:** Opción B es la correcta a largo plazo (también habilita recordatorios personalizados por jugador en el futuro). Opción A es válida para arrancar rápido.

### Hosting y deploy

El sitio es **100% estático** (`output: "export"` en Next.js). No hay servidor, no hay APIs, no hay SSR. Esto permite hostearlo en cualquier servicio de archivos estáticos.

#### Dos deploys en paralelo (automáticos)

Cada `git push origin main` dispara **ambos** deploys simultáneamente:

| Hosting | URL | Mecanismo | Límites |
|---|---|---|---|
| **Vercel** (principal) | https://www.cltfutbol.com.uy | Auto-deploy al detectar push en GitHub | 1M edge requests/mes (plan Hobby gratuito, se renueva el 1 de cada mes) |
| **GitHub Pages** (backup) | https://tomassanz.github.io/CLT_Dash/ | GitHub Actions workflow (`.github/workflows/gh-pages.yml`) | Sin límites de requests |

#### Dominio `cltfutbol.com.uy`

Registrado en **NIC Uruguay**. Hoy apunta a Vercel con esta configuración DNS:

| Registro | Tipo | Valor actual (Vercel) | TTL |
|---|---|---|---|
| `@` | A | `216.198.79.1` | 24 hrs |
| `www` | CNAME | `3322827bebbe183c.vercel-dns-01...` | 24 hrs |

#### Cambiar dominio a GitHub Pages (plan de emergencia)

Si se agotan los edge requests de Vercel, cambiar el dominio sin tocar código:

1. **En NIC Uruguay** (https://nic.com.uy → login → dominio → Configuración avanzada):
   - Cambiar registro **A** (`@`): de `216.198.79.1` → **`185.199.108.153`**
   - Cambiar registro **CNAME** (`www`): de `3322827bebbe...` → **`tomassanz.github.io`**
2. **En GitHub:** repo → Settings → Pages → Custom domain → escribir `www.cltfutbol.com.uy` → Save
3. Esperar propagación DNS (~24 hrs por el TTL, pero suele ser más rápido)

Para volver a Vercel, revertir los valores DNS a los originales de la tabla de arriba.

#### Diferencia técnica entre ambos builds

- **Vercel:** build normal, `basePath` = `/` (raíz)
- **GitHub Pages:** build con `GITHUB_PAGES=true`, `basePath` = `/CLT_Dash` (subdirectorio). Configurado en `next.config.ts` con variable de entorno.

#### Optimizaciones de edge requests (marzo 2026)

Se redujo el consumo de ~2,000 edge requests/visita a ~100:
- Eliminado `cache: "no-store"` en `data.ts`
- Precalculado `player_index.json` (mapeo jugador→partidos) para evitar cargar 2,027 archivos JSON
- Precalculado `bySeason` en `players_stats.json` para rankings sin requests adicionales
- Activado `output: "export"` para que Vercel sirva desde CDN sin edge functions

---

## Arquitectura

```
CLT_Dash/
  scraper/
    extractor.py        ← Baja datos de la API → SQLite
    json_generator.py   ← SQLite → JSONs estáticos
    test_api.py         ← Diagnóstico/reconocimiento de la API
    requirements.txt    ← Solo: requests==2.32.3
    clt.db              ← Base de datos SQLite (NO commitear a git)
    .venv/              ← Entorno virtual Python (NO commitear a git)
  frontend/
    app/
      page.tsx                  ← Vista "Historia" (página principal)
      actualidad/page.tsx       ← Vista "Actualidad"
      partido/[id]/page.tsx     ← Detalle de partido
      layout.tsx                ← Header, nav, footer
      globals.css               ← Paleta de colores CLT + Tailwind
    components/
      Filters.tsx               ← Panel de filtros (temporada/torneo/serie/rival/condición/resultado)
      MatchTable.tsx            ← Tabla de partidos
      StatsBar.tsx              ← Cards de estadísticas (PJ, W, D, L, GF, GA, %)
      RankingTable.tsx          ← Tablas de goleadores y presencias
      ResultBadge.tsx           ← Badge V/E/D con color
    lib/
      types.ts                  ← Interfaces TypeScript de todos los datos
      data.ts                   ← Funciones para cargar los JSONs + helpers
    public/
      data/
        matches.json            ← Todos los partidos (compacto)
        seasons.json            ← Metadatos para filtros (temporadas, torneos, series, rivales)
        player_index.json       ← Mapeo carne → [match_ids] (evita cargar 2000+ archivos)
        players_stats.json      ← Rankings goleadores (con bySeason) + presencias
        league_context.json     ← Tablas de posiciones/goleadores/valla del Sistema B por temporada
        last_updated.json       ← Timestamp de última actualización
        fixtures.json           ← Fixtures estáticos (solo Más 40 desde fixtures originales; Mayores/Reserva/Sub20/Presenior/Más40 ahora vienen de fixtures_live.json)
        fixtures_live.json      ← Calendario CLT generado desde APIs Sistema B (5 categorías, jugados + próximos)
        match/
          {id}.json             ← Detalle de cada partido (alineación, goles, cambios, tarjetas)
  .github/
    workflows/
      gh-pages.yml        ← Deploy automático a GitHub Pages en cada push a main
  CLAUDE.md             ← Este archivo
```

---

## Flujo de datos

```
API Liga Universitaria
    ↓ (scraper/extractor.py)
scraper/clt.db  [SQLite — NO va al repo]
    ↓ (scraper/json_generator.py)
frontend/public/data/*.json  [van al repo, son los datos del frontend]
    ↓ (git push → Vercel detecta)
Sitio web público en Vercel
```

---

## APIs de la Liga Universitaria — Resumen técnico

Hay **dos sistemas de APIs completamente distintos**. Es crítico no confundirlos.

---

### Sistema A — API de detallefechas (la que ya usábamos)

**Base URL:** `https://ligauniversitaria.org.uy/detallefechas/api.php`

Usa `deporte=FÚTBOL` (con tilde) y nombres de torneo/serie como strings largos.

#### Endpoints (cascada jerárquica)

```
1. cargarTorneos?temporada={N}&deporte=FÚTBOL
2. cargarSeries?temporada={N}&deporte=FÚTBOL&torneo={nombre}
3. cargarFechas?temporada={N}&deporte=FÚTBOL&torneo={nombre}&serie={nombre}
4. cargarPartidos?temporada={N}&deporte=FÚTBOL&torneo={nombre}&serie={nombre}&fecha={N}
```

#### Endpoints de detalle por partido

```
Titulares {Locatario|Visitante}     — action con ESPACIO
CambiosLocatario / CambiosVisitante — sin espacio
GolesLocatario / GolesVisitante     — sin espacio
Amonestados {Locatario|Visitante}  — con ESPACIO
Expulsados {Locatario|Visitante}   — con ESPACIO
```

#### Campos reales confirmados

| Endpoint | Campos reales |
|---|---|
| Titulares | `carne`, `Nombre`, `camiseta`, `Capitan` |
| Cambios | `CarneSale`, `Jug_Sale`, `CarneEntra`, `Jug_Entra`, `camiseta`, `minutos` |
| Goles | `carne`, `Nombre`, `minutos`, `EnContra` ("1" = gol en contra) |
| Amonestados | Solo `Nombre` — sin `carne` ni `minuto` |
| Expulsados | `Nombre`, `observaciones` — sin `carne` |

#### Comportamiento ante datos vacíos

- Sin datos → devuelve `{"error": "..."}` (NO lista vacía)
- Temporada sin torneos → devuelve `[]`
- Sin parámetros → devuelve HTML vacío (no JSON)

---

### Sistema B — APIs de estadísticas de liga (nuevas, distintas)

Descubiertas en marzo 2026. Usan **parámetros completamente diferentes** al Sistema A:
- `deporte=F` (sin tilde, solo una letra)
- `torneo=<id_numerico>` (ej: `2`) — NO el nombre del torneo
- `serie=<codigo_corto>` (ej: `AT`, `APD`, `BT`) — NO el nombre de la serie
- `categoria=1` (siempre)

**IMPORTANTE:** No hay endpoint que devuelva los IDs/códigos disponibles. Hay que descubrirlos probando combinaciones (ver `fetch_league_season_data` en extractor.py).

Para la categoría de mayores masculino: `torneo=2`. Los códigos de serie más comunes son `AT`, `APD`, `BT`, `BPD`, `CT`, `CPD`, `DT`, `DPD`, `ET`, `EPD`, `FT`, `FPD`, `GT`, `GPD`, `A`, `B`, `C`, `D`, `E`, `F`, `G`.

En temporada 112 confirmado: `torneo=2, serie=AT` y `torneo=2, serie=A` tienen CLT.

**⚠️ IMPORTANTE — Cada categoría usa su propio `categoria` (no siempre es `1`):**

**Combos validados en vivo para temporada 113:**

| Categoría | torneo | categoria | serie | Label en DB | Validado |
|-----------|--------|-----------|-------|-------------|----------|
| Mayores Div A | `2` | `1` | `A` | `T2/A` | 14/04/2026 |
| Reserva | `2B` | `2` | `RS1` | `T2B/RS1` | 14/04/2026 |
| Sub-20 Div A | `20` | `20` | `20A` | `T20/20A` | 14/04/2026 |
| Sub-18 Div 3 | `18` | `18` | `18-3-` | `T18/18-3-` | 20/04/2026 |
| Sub-16 Div 3 | `16` | `16` | `16-3-` | `T16/16-3-` | 20/04/2026 |
| Sub-14 Serie 1 | `14` | `14` | `S14S1` | `T14/S14S1` | 20/04/2026 |
| Presenior Div B | `32` | `32` | `PSB` | `T32/PSB` | 14/04/2026 |
| Más 40 Div B | `40` | `40` | `M40S2` | `T40/M40S2` | 14/04/2026 |
| Más 48 Ronda 1 | `48` | `48` | `48R1` | `T48/48R1` | 27/04/2026 |

**Nota Sub-16:** CLT no aparece en posiciones (no jugó en fecha 1 — solo 4 equipos del grupo jugaron), pero sí en `/partidos/` como próximo.
**Nota Sub-14:** la serie usa código `S14S1` (no `14-N-` como las demás). Sin resultados todavía, 12 equipos.

El scraper (`fetch_league_season_data`) tiene `KNOWN_CATEGORY_COMBOS` con estos valores. Se prueban primero antes del brute-force de mayores.

#### fixtures_live.json — Calendario CLT (base SQLite + Sistema B)

**Archivo:** `frontend/public/data/fixtures_live.json`  
**Generado por:** `json_generator.py` → función `gen_fixtures_live(season, conn, exclude_ids)`  
**Se regenera automáticamente** cada vez que se corre `json_generator.py`

Por cada categoría combina tres fuentes (se deduplican por fecha + rival):

1. **Base SQLite (Sistema A)** — todos los partidos de CLT de la temporada, de todas las fases. El extractor recorre todos los torneos/series, así que los partidos de "RUEDA 2" o "COPA DE ORO" ya están. Cada partido se clasifica en su categoría con `classify_category()` (por patrón, no por nombre exacto) y recibe `stage` con el nombre de la fase (`stage_from_series()`).
2. **`resultados/api.php`** (jugados) y **`partidos/api.php`** (PRÓXIMOS) del Sistema B, para el código de serie conocido de la categoría.
3. **Lo mismo para cada serie extra de la categoría que ya esté en `league_standings`.** El descubrimiento de series nuevas lo hace el **extractor** (que corre antes en el cron) leyendo `config.json` de la liga; solo guarda una serie si CLT aparece en su tabla, y la deja con el label `T{torneo}/{serie}`. El generador las lee de ahí, así que solo consulta las series donde CLT realmente juega (~13 en total, no las ~180 de `config.json`).

> ⚠️ **Por qué el generador NO lee `config.json` directamente:** se probó y la corrida 788 del cron (08/09/2026) se canceló a los 30 minutos. `config.json` tiene 181 series de fútbol para T113; consultarlas todas desde el generador agregaba ~7 minutos, y sondearlas todas en el extractor otros ~7. Ahora el extractor sondea una sola vez y persiste el resultado.

**Segunda fase — qué pasa y cómo se resuelve:**

| Situación | Antes | Ahora |
|---|---|---|
| La liga crea una serie nueva para la 2ª fase (ej. Sub-18 "RUEDA 2") | El Sistema B solo se consultaba con el código de la 1ª fase → no encontraba nada → generaba partidos "tentativos" transparentes que nunca se jugaban | Los jugados salen de la base; los próximos se buscan en la serie nueva publicada en `config.json`. Los tentativos solo se generan si todavía NO hay ninguna fase posterior |
| La liga renombra el torneo ("Mayores Masculino" → "MAYORES", "MÁS 40" → "MAS 40") | El frontend tenía los nombres fijos → "Últimos resultados" mostraba el último partido del nombre viejo (junio) | Clasificación por patrón en `frontend/lib/categories.ts` (espejo de la de Python) |
| Tabla de posiciones de la 2ª fase | Solo la tabla de la 1ª fase | `extractor.py` también prueba las series de `config.json`; `league_context.json` trae `category` y `stage` por tabla y el tab Tablas muestra "Sub-18 · 2ª Rueda" cuando hay más de una |

**Fase Título / Permanencia (divisionales de 16 — Mayores, Reserva, Sub-20, Presenior, Más 40):** al terminar el todos contra todos (15 fechas) la divisional se parte en dos grupos de 8 que juegan 7 fechas más, arrastrando los puntos. En T112 la liga usó `T2/AT` para "DIVISIONAL A TITULO"; en T113 CLT quedó arriba en Reserva, Presenior y Más 40, y abajo en Mayores y Sub-20. Al 22/09/2026 la liga todavía no había publicado esas series.

- **Próximos antes de la fecha 1:** la tabla de posiciones de una serie nueva viene vacía hasta que se juega un partido, así que antes el extractor no la detectaba y los próximos no aparecían. Ahora, si la tabla está vacía (o con PJ ≤ 1) y CLT figura en `partidos/api.php` de esa serie, la guarda en la tabla SQLite `league_clt_series` y el generador la consulta igual. No se hace en el brute-force de respaldo para no alargarlo.
- **Nombre de la fase cuando la serie nueva todavía no está en el Sistema A (`_split_stage` en `json_generator.py`):** se deduce de dónde terminó CLT la fase regular — mitad de arriba "Fase Título", mitad de abajo "Permanencia y Descenso". Se usa para el encabezado y el separador de "Partidos" y para el `stage` de la tabla nueva en `league_context.json` (sin esto la tabla nueva quedaba rotulada como fase regular). Cuando el Sistema A carga la serie con su nombre real, manda ese.
- **Numeración:** si ningún partido de una fase trae número de fecha (fase recién publicada, solo en el Sistema B), se numeran 1, 2, 3… dentro de la fase en vez de 16, 17… Si alguno ya trae número no se adivina nada (con fechas postergadas podría quedar mal).
- **Tabla de la 2ª fase incompleta (`completeGroup` en `app/actualidad/page.tsx`):** la liga publica la tabla nueva solo con los equipos que ya jugaron en esa fase. El 26/09/2026 a Reserva y Más 40 les faltaban 2 equipos cada una (un partido de la fecha 1 sin jugar). Como los puntos se arrastran, los que faltan se completan con su fila de la fase regular y se reordena (puntos, diferencia de gol, goles a favor).
- **Tab Tablas (`currentPhaseTables` en `app/actualidad/page.tsx`):** si una categoría ya tiene tabla de una fase posterior con menos equipos, se oculta la de la fase regular (el otro grupo no interesa). Si todavía no la tiene pero la fase regular de 14+ equipos terminó, se muestra solo la mitad donde quedó CLT, renumerada 1–8 (sin texto explicativo: Tomás prefirió que no aparezca).

**Copa de Campeones (fin de temporada, eliminación directa) — agregado el 05/12/2026:**

En T113 la jugaron Reserva y Presenior. Antes los partidos jugados aparecían sin rótulo (como si fueran de la liga) y los **próximos no aparecían nunca**, ni en la página ni en el mail: la copa vive en otro "torneo" del Sistema B que no se consultaba.

| Sistema | Cómo aparece |
|---|---|
| A (base) | Torneo `COPA DE CAMPEONES`, series `COPA DE CAMP. RESERVA 8vs`, `... 4to`, `COPA DE CAMP. PRESENIOR8v` (la categoría sale del nombre de la serie) |
| B (próximos) | `torneo=1` + **la categoría de la división** (`2` Reserva, `32` Presenior, `20` Sub-20, `40` Más 40, `1` Mayores) + una serie por ronda: `THR8`/`THPS8` octavos, `THR4`/`32TH4` cuartos, `RTHS`/`THPSS` semis, `RFCC`/`FPSCC` final |

- **Extractor (`_try_cup_combo`):** de `config.json` sondea las series con `torneo=1` y categoría de CLT (~25, ~40 segundos). Guarda las que tienen a CLT en la tabla `league_clt_cup_series` (con la categoría, porque el label `T1/serie` no la trae). **No guarda tabla de posiciones** (es eliminación directa: no se muestra en Tablas).
- **Generador:** `_series_for_category` suma las series de copa de esa división. Ojo: la copa de Reserva es categoría `2`, que es el *torneo* de Mayores; por eso el alias por torneo solo se usa si no choca (`2B`). La fase se nombra "Copa de Campeones · Octavos/Cuartos/Semifinal/Final" (`stage_from_series` para la base, `cup_stage_from_code` para el Sistema B) y el cuadradito de la tarjeta muestra `8vos`/`4tos`/`SF`/`F`. La copa no cuenta como "fase actual" de la liga (`current_stage`) ni como candidata para rotular tablas (`_series_a_stats`).
- **Newsletter:** los partidos de copa llegan como "Reserva · Copa de Campeones · Semifinal" (`category_label`). Además: el mail del viernes incluye partidos de **ese mismo día** que todavía no empezaron (la semi de Reserva del vie 04/12 21:00 se fijó después del mail anterior y no salió en ninguno), y el del martes ancla la ventana al martes anterior en vez de "últimos 7 días desde hoy" (el envío del 01/12 salió el 02/12 por demora de GitHub y se perdió el resultado del 24/11).

**Series de 2ª fase confirmadas en vivo (corrida del 08/09/2026):** `T18/18-32` (Sub-18 Rueda 2, 8 equipos), `T16/16-32` (Sub-16 Rueda 2, 8 equipos), `T14/14O` (Sub-14 Copa de Oro, 7 equipos).

**Costo de `config.json` en el extractor:** de las 181 series de fútbol de T113 solo se sondean las de los torneos/categorías donde juega CLT. El **brute-force de mayores** (253 combinaciones, ~6 min) pasó a ser **solo un respaldo**: corre únicamente si `config.json` no responde o si no se encontró CLT en ninguna serie. Con `config.json` disponible es redundante, porque lista las mismas series de torneo/categoría `2/1`.

**Categorías en `FIXTURE_CATEGORIES` (json_generator.py):**

| id | name | torneo | categoria | serie | ida_vuelta |
|----|------|--------|-----------|-------|------------|
| `mayores` | Mayores | `2` | `1` | `A` | No |
| `reserva` | Reserva | `2B` | `2` | `RS1` | No |
| `sub20` | Sub-20 | `20` | `20` | `20A` | No |
| `sub18` | Sub-18 | `18` | `18` | `18-3-` | Sí |
| `sub16` | Sub-16 | `16` | `16` | `16-3-` | Sí |
| `sub14` | Sub-14 | `14` | `14` | `S14S1` | Sí |
| `presenior` | Presenior | `32` | `32` | `PSB` | No |
| `mas40` | Más 40 | `40` | `40` | `M40S2` | No |
| `mas48` | Más 48 | `48` | `48` | `48R1` | No |

**Campos por partido:**
```json
{
  "fecha": 2,
  "date": "2026-04-19",
  "opponent": "Old Woodlands Club",
  "home": false,
  "played": false,
  "time": "09:00",
  "venue": "Complejo Woodlands School"
}
```
Para partidos jugados se agregan: `"played": true, "score_home": 1, "score_away": 4, "match_id": "101594"`
Campos opcionales: `"round": "7"` (número de fecha real de la liga, reinicia en cada fase — `fecha` es solo un contador secuencial), `"stage": "2ª Rueda"` (nombre de la fase; ausente en la fase regular).
Para partidos de vuelta tentativos: `"tentative": true` — generados invirtiendo la localía cuando la API solo tiene ida. Se muestran atenuados con borde punteado y "2ª Rueda (fecha a confirmar)".

Cada categoría además trae `"round"` con la fase actual ("1ª Rueda", "2ª Rueda", "Copa de Oro", "Ida y Vuelta") y `"series"` con los códigos del Sistema B donde CLT tiene partidos (el primero es la serie de la fase regular detectada; después las de fases posteriores y la copa).

El archivo trae además `"status"` (`por_arrancar` / `en_curso` / `finalizada`, ver "🔁 Fin de temporada") y los partidos pueden traer `"walkover": true` (walkover administrativo con fecha ficticia, no cuenta como resultado reciente).

**Nota importante:** `score_home`/`score_away` son siempre **local/visitante del partido** (igual que `matches.json`), NO goles de CLT. El frontend calcula el resultado de CLT a partir de `home: true/false`.

**Categorías juveniles (Sub-18/16/14):** tienen `ida_vuelta: True` en `FIXTURE_CATEGORIES`. Mientras la liga solo cargó la ida, el generador crea partidos de vuelta tentativos (invirtiendo localía). En cuanto aparece cualquier partido de una fase posterior (en la base o en una serie extra de `config.json`), los tentativos dejan de generarse.

#### Los 5 endpoints del Sistema B

| URL base | action | Campos devueltos |
|---|---|---|
| `/posiciones/api.php` | `cargarPosiciones` | `Institucion, PJ, PG, PE, PP, GF, GC, Puntos` |
| `/resultados/api.php` | `cargarPartidos` | `Fecha, Fecha_Hora, Cancha, Locatario, GL, Visitante, GV, ID` |
| `/partidos/api.php` | `cargarPartidos` | Igual a resultados — para temporada activa devuelve próximos partidos |
| `/goleadores/api.php` | `cargarPartidos` | `Jugador, Institucion, goles` |
| `/valla_menos_vencida/api.php` | `cargarPartidos` | `Jugador, Institución, GR, partidos, ppp` (GR=goles recibidos, ppp=GR/partidos) |

Ejemplo de URL completa:
```
https://ligauniversitaria.org.uy/posiciones/api.php?action=cargarPosiciones&temporada=112&deporte=F&torneo=2&categoria=1&serie=AT
```

#### Comportamiento

- Sin datos → devuelve `[]` (lista vacía, no error)
- `/partidos/` devuelve `[]` para temporadas terminadas; solo tiene datos para la temporada activa con partidos futuros aún no jugados

---

### Rango de temporadas

- **Mínima conocida:** 90
- **Máxima con datos actualmente:** 112 (la 113 todavía sin torneos en la API)
- El extractor detecta automáticamente la última temporada al arrancar

### Filtro CLT

Filtrar donde `Locatario` o `Visitante` sea exactamente `"CARRASCO LAWN TENNIS"` (uppercase).

---

## Modelo de datos SQLite

```sql
-- Partidos de CLT
matches           -- un registro por partido de CLT
players           -- lookup jugadores (carne → nombre)
match_starters    -- titulares de CLT
match_subs        -- cambios de CLT
match_goals       -- goles de CLT (incluye en contra)
match_yellows     -- amarillas de CLT (solo Nombre, sin carne)
match_reds        -- rojas de CLT (Nombre + observations)
processed_matches -- control de qué partidos ya tienen detalle descargado

-- Estadísticas de liga (Sistema B — pobladas por fetch_league_season_data)
league_standings    -- tabla de posiciones por temporada/label de serie
league_scorers      -- goleadores de la liga por temporada/label
league_goalkeepers  -- valla menos vencida por temporada/label
```

El campo `clt_side` en `matches` es `"home"` o `"away"` (en la API: `"Locatario"` o `"Visitante"`).

Las tablas de liga usan `tournament` y `series` con el mismo valor = label del tipo `"T2/AT"` (donde T2 = torneo_id=2, AT = código de serie). Esto es porque el Sistema B no tiene nombres de torneo, solo IDs.

---

## Cómo correr cada script

### Requisitos previos

```bash
cd scraper/
python3 -m venv .venv           # solo la primera vez
.venv/bin/pip install requests  # solo la primera vez
```

### Extracción histórica completa (una sola vez)

```bash
cd scraper/
.venv/bin/python extractor.py --full
```

Esto procesa temporadas 90 a 112 (~24 temporadas). **Puede tardar 4-8 horas.** Solo se corre una vez desde la Mac. Usa sampling inteligente (consulta 3 fechas por serie para detectar si CLT jugó; si no, saltea la serie).

### Extracción incremental (cron semanal)

```bash
cd scraper/
.venv/bin/python extractor.py --incremental
```

Solo procesa la última temporada con datos. Ideal para el cron automático.

### Newsletter (manual, para probar)

```bash
cd scraper/
# Ver qué saldría, sin mandar nada:
RESEND_API_KEY=x SUBSCRIBERS_API_KEY=<key> .venv/bin/python send_newsletter.py --fixtures --dry-run

# Ver el saludo de fiestas sin mandar nada (navidad / anio_nuevo / auto):
RESEND_API_KEY=x SUBSCRIBERS_API_KEY=<key> .venv/bin/python send_newsletter.py --holiday navidad --dry-run

# Mandar solo a Tomás:
RESEND_API_KEY=<key> SUBSCRIBERS_API_KEY=<key> .venv/bin/python send_newsletter.py --fixtures --test

# Drenar pendientes de una tanda anterior (lo hace solo el workflow, esto es por si acaso):
RESEND_API_KEY=<key> .venv/bin/python send_newsletter.py --resume
```

`--resume` no necesita `SUBSCRIBERS_API_KEY`: los destinatarios pendientes ya están en la cola.

### Generar JSONs (después de cualquier extracción)

```bash
cd scraper/
.venv/bin/python json_generator.py
```

Genera/actualiza todos los archivos en `frontend/public/data/`.

### Correr el frontend localmente

```bash
cd frontend/
npm run dev
# Abre http://localhost:3000
```

---

## Paleta de colores CLT

| Uso | Color | Hex |
|---|---|---|
| Primario (bordo) | Fondo header, títulos, bordes | `#6B2D2D` |
| Acento (dorado) | Estrella capitán, línea decorativa, selects | `#D4A843` |
| Texto oscuro | Texto principal | `#3A1A1A` |
| Fondo crema | Fondo del sitio | `#FAF6F1` |
| Verde victoria | Badge V | `#16a34a` |
| Amarillo empate | Badge E | `#ca8a04` |
| Rojo derrota | Badge D | `#dc2626` |

---

## Funcionalidades del dashboard

### Nav order
Actualidad → Historia → Jugadores (en ese orden en el header)

### Componente MatchModal (`components/MatchModal.tsx`)
Modal reutilizable para ver el detalle de un partido sin salir de la página.
- Props: `match`, `detail`, `onClose`, `allMatches?` (lista para navegar con flechas)
- Cierra con X, click fuera, o tecla Escape
- Flechas ← → (también teclas del teclado) navegan por `allMatches`
- Muestra contador "N de Total" cuando hay lista
- Usado en Historia (`page.tsx`) y Jugadores (`jugador/page.tsx`)

### Vista Historia (`/`)
- Tabla de partidos con filtros en cascada: Temporada → Torneo → Serie → Condición → Resultado → Jugador
- El filtro de **rival fue eliminado** (estaba antes, se quitó)
- Cards de estadísticas que se actualizan según los filtros activos (PJ, W, D, L, GF, GA, % victorias)
- Tabs: **Actualidad | Historia | Jugadores** (nav) y **Partidos | Goleadores | Más presencias | Liga** (tabs internos)
- Click en fila de partido → abre `MatchModal` con navegación entre los partidos filtrados (toda la fila es clickeable, sin botón "Ver")
- Tab **Liga** (BETA): tabla de posiciones, goleadores y valla menos vencida del Sistema B. Solo disponible para 2025. Muestra badge "BETA" + aviso explicativo.

### Vista Detalle partido (`/partido/[id]`)
- Sigue existiendo como página directa (navegación directa por URL)
- Cabecera con marcador, resultado, torneo, serie, fecha, cancha
- Titulares: número de camiseta, nombre, badge "C" dorado para capitán (no estrella)
- Cambios (minuto, sale, entra)
- Goles CLT (minuto, jugador; goles en contra marcados)
- Disciplina (🟨 amarillas, 🟥 rojas con observaciones)

### Vista Jugadores (`/jugador`)
- Buscador con autocomplete (mínimo 2 letras)
- El jugador seleccionado se guarda en la URL (`?carne=...`) — si volvés atrás o recargás, mantiene el jugador
- Ficha completa: estadísticas totales (partidos, titular, suplente, goles, amarillas, rojas) + goles por temporada
- Historial de partidos clickeable (toda la barra) → abre `MatchModal` con flechas para navegar
- **Filtros del historial** (chips togglables, combinables):
  - Titular / Suplente
  - ⚽ Con goles
  - 🟨 Amarilla / 🟥 Roja
  - Victoria / Empate / Derrota
- Las flechas del modal navegan por los partidos del jugador **con los filtros activos** aplicados

### Vista Actualidad (`/actualidad`)

Tiene 3 tabs: **Resultados | Tablas | Próximos**

**Tab Resultados:**
- Cards por categoría (las 9) mostrando el último partido jugado de la temporada actual (la de `fixtures_live.json`; ya no está fija en 113), ordenadas por fecha
- La categoría de cada partido se detecta con `classifyCategory(tournament, series)` de `lib/categories.ts` (por patrón: la liga renombra los torneos a mitad de temporada)
- Badge V/E/D + marcador (local-visitante) + fecha + Local/Visitante
- Click en card abre MatchModal con navegación entre partidos de T113

**Tab Tablas:**
- Un tab por tabla de `league_context.json` de la temporada actual, ordenados por categoría (Mayores | Reserva | Presenior | Más 40 | Más 48 | Sub-20 | Sub-18 | Sub-16 | Sub-14)
- Si una categoría tiene más de una tabla (una por fase), el tab dice la fase: "Sub-18 · 1ª Fase", "Sub-18 · 2ª Rueda"
- Tabla completa de posiciones con CLT resaltado en dorado
- Top 8 goleadores de la serie debajo de la tabla

**Tab Próximos (fixtures live):**
- Carga `fixtures_live.json` (generado por el scraper: base SQLite + APIs del Sistema B)
- Tabs por categoría; el encabezado muestra la fase actual (`round`: "2ª Rueda", "Copa de Oro"...)
- Partidos jugados: atenuados, muestran marcador en color (verde/amarillo/rojo según resultado CLT)
- Partidos próximos: badge PRÓXIMO en el siguiente, cancha si está confirmada (oculta si dice "CANCHA A FIJAR")
- Separador con el nombre de la fase cuando cambia entre un partido y el siguiente (ej. "2ª RUEDA")
- El número en el cuadradito es la fecha real de la liga (`round`) si se conoce; si no, el secuencial (`fecha`)
- `score_home`/`score_away` = siempre local/visitante del partido (no de CLT)
- El badge PRÓXIMO usa `played: false` directamente (no fecha calendario)

### Sistema de Fixtures

**`fixtures_live.json`** (principal para Mayores/Reserva/Sub-20/Presenior/Más 40/Más 48):
- Generado automáticamente por `json_generator.py` → `gen_fixtures_live()`
- Fuente: `resultados/api.php` (jugados) + `partidos/api.php` (próximos) por categoría
- Se actualiza solo con cada corrida del scraper — si la liga reprograma un partido, el próximo json_generator lo refleja

**`fixtures.json`** (fallback para categorías sin API):
- Sub-18, Sub-16, Sub-14 cuando estén disponibles
- El frontend filtra categorías que ya están en `fixtures_live.json` (`LIVE_CATEGORY_IDS`)

**Orden de categorías en la UI:** Mayores → Reserva → Presenior → Más 40 → Más 48 → Sub-20 → Sub-18 → Sub-16 → Sub-14

---

## Componentes frontend — resumen

| Archivo | Qué hace |
|---|---|
| `app/page.tsx` | Historia: filtros, tabla, tabs, modal |
| `app/jugador/page.tsx` | Ficha de jugador con buscador, filtros, modal |
| `app/actualidad/page.tsx` | Últimos partidos y próximos de la temporada activa |
| `app/partido/[id]/page.tsx` | Detalle de partido (página directa) |
| `app/layout.tsx` | Header, nav (orden: Actualidad → Historia → Jugadores), footer |
| `components/MatchModal.tsx` | Modal de detalle + flechas de navegación |
| `components/MatchTable.tsx` | Tabla de partidos (filas clickeables, sin botón "Ver") |
| `components/Filters.tsx` | Panel de filtros con dropdowns y chips |
| `components/StatsBar.tsx` | Cards de estadísticas resumidas |
| `components/RankingTable.tsx` | Tablas goleadores y presencias |
| `components/ResultBadge.tsx` | Badge V/E/D con color |
| `components/ShareButton.tsx` | Botón compartir partido. Native share en mobile, dropdown en desktop. Siempre usa URL canónica `cltfutbol.com.uy/partido/{id}` |
| `components/HeroLiveStrip.tsx` | Franja viva en el hero de la home. Resultado reciente priorizado + próximo partido aleatorio con foco en el finde. |
| `lib/types.ts` | Interfaces TypeScript de todos los datos |
| `lib/data.ts` | Funciones de carga de JSONs + helpers (rival, formatDate, toProperCase) |
| `lib/categories.ts` | Clasificación de categorías por patrón (`classifyCategory`, `categoryFromLabel`, `CATEGORY_ORDER`, nombres). Espejo de `classify_category` en `json_generator.py`. |

---

## Próximos pasos (en orden)

### Paso 1 — GitHub Actions (automatización) ✅

**Archivo:** `.github/workflows/update.yml`  
**Crons:**
- `0 * * * 5,6,0,1` — cada hora viernes, sábado, domingo y lunes (días con partidos)
- `30 11 * * 2,3,4` — 08:30 hora Uruguay (11:30 UTC) martes, miércoles y jueves

**Trigger manual:** también desde Actions → Run workflow (`workflow_dispatch`)

**Duración:** ~17 minutos por corrida (`timeout-minutes: 30`). La mayor parte se va en las consultas a la API de la liga, que responde lento.

Flujo de cada corrida:
1. Checkout del repo (incluye `scraper/clt.db` versionada).
2. Setup Python 3.12 + `pip install requests`.
3. Captura `baseline` = cantidad actual de partidos en `matches.json`.
4. Corre `extractor.py --incremental` — procesa última temporada + tablas de liga (Sistema B) vía `fetch_league_season_data`.
5. Corre `json_generator.py` — regenera TODOS los JSONs en `frontend/public/data/` (incluido `fixtures_live.json` desde APIs vivas).
6. **Health check** (aborta el commit si falla):
   - `matches.json` es lista no vacía y tiene ≥ baseline partidos.
   - `last_updated.json` tiene `updated_at` y `latest_season` válidos.
   - `fixtures_live.json` tiene al menos una categoría con partidos.
7. **Detecta cambios reales** con `scraper/should_commit.py` (ver abajo).
8. Si hay cambios: commit como `github-actions[bot]` con mensaje `chore(data): actualización automática YYYY-MM-DD` y push a `main`.
8b. **El push reintenta 5 veces** (0s, 5s, 15s, 30s, 60s) haciendo `git pull --rebase origin main` antes de cada intento. GitHub devuelve errores transitorios cada tanto (`remote: fatal error in commit_refs`) y además hay otros workflows pusheando a main; sin reintento, una corrida entera se perdía por un hipo de 15 segundos.
9. Dispara explícitamente `gh-pages.yml` con `gh workflow run` (el push del bot NO dispara workflows por diseño del `GITHUB_TOKEN`). **Reintenta 5 veces** (5s, 15s, 30s, 60s) porque la API de GitHub devuelve 503 cada tanto; si igual no sale, deja un warning y **no rompe el workflow** — los datos ya están pusheados y la próxima corrida lo reintenta.

#### `scraper/should_commit.py` — evita commits vacíos

Cada corrida de `json_generator.py` reescribe dos timestamps aunque no haya
novedades (`last_updated.json → updated_at` y `fixtures_live.json → generated`),
y SQLite reescribe bytes internos de `clt.db` sin cambiar los datos. Sin filtro,
el workflow horario commiteaba ~24 veces por día, disparando un build de Vercel
y otro de GitHub Pages cada vez.

El script compara el árbol contra el último commit **ignorando ese ruido**:
JSONs sin los campos volátiles, y `clt.db` por su dump lógico de SQLite en lugar
de los bytes del archivo. Si no hubo cambios reales revierte los archivos y no
commitea; si los hubo, commitea todo (timestamps nuevos incluidos).

Efecto práctico: medido sobre los últimos 52 commits automáticos, **el 61% era
ruido puro** (solo `fixtures_live.json` + `last_updated.json` + `clt.db`) y
ahora se evita; el 38% restante traía datos reales y se sigue commiteando igual.

`last_updated.json` pasa a marcar la última vez que **cambiaron los datos**, no
la última corrida del cron. No afecta al sitio: `getLastUpdated()` está definido
en `lib/data.ts` pero ningún componente lo usa.

Vercel redespliega solo con el push a `main` (usa su propia GitHub App, no depende del `GITHUB_TOKEN`).

### Paso 1b — Troubleshooting del cron

| Síntoma | Causa probable | Solución |
|---|---|---|
| El workflow falló en "Health check" | API de la liga caída o intermitente | Esperar unas horas y correr manual (Actions → Run workflow) |
| Falló en "Commit & push" con `remote: fatal error in commit_refs` | Error transitorio del lado de GitHub (le pasó a la corrida 806 el 13/09/2026) | **Ya no debería pasar:** el push reintenta 5 veces con espera creciente (0/5/15/30/60s) y rebasa antes de cada intento. Si aun así falla las 5, no se pierde nada: la próxima corrida regenera los datos desde la API y los vuelve a commitear |
| Falló el push por "non-fast-forward" o "rejected" | Otro workflow pusheó a main mientras esta corrida trabajaba (son ~15 min) | Idem: el reintento hace `git pull --rebase` antes de cada push. Los bots tocan archivos distintos (`clt.db` vs `welcomed_emails.json` vs `newsletter_queue.json`), así que el rebase no da conflicto |
| Corrió pero no hubo commit | No hubo datos nuevos (solo cambiaron timestamps) | **Normal y esperado** — `should_commit.py` los filtra. La mayoría de las corridas no commitean nada |
| Warning "No se pudo disparar gh-pages.yml" | La API de GitHub devolvió 503 en los 5 intentos | No hacer nada: Vercel (el sitio principal) ya se actualizó. Si Pages quedó viejo, correr `gh-pages.yml` manual desde Actions |
| Pages no se actualizó | El step `Trigger GitHub Pages rebuild` falló | Correr manual `gh-pages.yml` desde Actions |
| Vercel no redesplegó | Integration desconectada en Vercel | Revisar Settings → Git en Vercel dashboard |
| `clt.db` creció mucho | Normal, ~10 KB por partido nuevo | No hacer nada; de 2 MB hoy a ~4 MB en 10 años |
| Hora del cron corre tarde | Scheduler de GH Actions saturado | Es esperable; se tolera jitter de minutos u horas |
| El workflow se canceló solo a los ~20/30 min | Se pasó del `timeout-minutes` | Cada corrida tarda ~17 min (cientos de requests a la liga, que responde lento). El límite se subió de 20 a 30 min en sept/2026 porque una corrida se canceló a los 20m18s. **Antes de agregar consultas nuevas a la API de la liga, medir**: cada sondeo tarda ~1,5s, así que 100 consultas extra son ~2,5 minutos. La corrida 788 se canceló a los 30m por agregar ~127 sondeos en el extractor y ~250 requests en el generador. Si empiezan a cancelarse de nuevo, mirar los tiempos por step en el job antes de subir más el límite |
| Quiero forzar una corrida | — | Actions → "Update data (daily)" → Run workflow → main |
| Una categoría no muestra próximos partidos (o muestra tentativos transparentes) | La liga arrancó una fase nueva con otra serie y `config.json` todavía no la publica, o `config.json` no respondió | Ver en el log del step "Generate JSONs" la línea `config.json: N series`. Si es 0, la liga estaba caída: se arregla solo en la próxima corrida. Si es >0 pero la categoría sigue sin próximos, la liga aún no cargó la serie nueva en `config.json`: esperar. Los partidos jugados salen igual de la base. |
| "Últimos resultados" muestra un partido viejo de una categoría | El torneo cambió de nombre a algo que no matchea ningún patrón de `lib/categories.ts` | Agregar el patrón nuevo en `lib/categories.ts` Y en `CATEGORY_PATTERNS` de `json_generator.py` (deben ser iguales) |

### Paso 2 — Diseño del tab "Liga" en el frontend

El backend está listo (`league_context.json` generado, tipos TypeScript definidos). Falta decidir:
- ¿Mostrar solo la Divisional A de mayores o todas las tablas encontradas?
- ¿Relacionarlo con los filtros de Historia o mostrarlo por separado?
- ¿Dónde ponerlo: tab en Historia, sección en Actualidad, o página propia?

El código del tab "Liga" en `page.tsx` existe pero está a modo de borrador. Revisar antes de habilitar en producción.

### Paso 3 — Extracción histórica de liga para todas las temporadas

El `fetch_league_season_data` hoy solo tiene datos de temporada 112. Para poblar histórico:

```bash
cd scraper/
# Correr por cada temporada que interese (puede ser lento por el discovery):
for season in $(seq 90 112); do
  .venv/bin/python -c "
import sqlite3, extractor
conn = extractor.db_connect()
extractor.db_init(conn)
extractor.fetch_league_season_data(conn, $season)
conn.close()
"
done
.venv/bin/python json_generator.py
```

Nota: muchas temporadas antiguas pueden no tener datos en el Sistema B (la API de posiciones puede no tener histórico).

---

## Archivos que NO van al repositorio git

```
scraper/clt.db-shm   ← SQLite WAL shared memory (temporal)
scraper/clt.db-wal   ← SQLite write-ahead log (temporal)
scraper/.venv/       ← Entorno virtual Python
frontend/.next/      ← Build artifacts de Next.js
frontend/node_modules/
```

**Nota:** `scraper/clt.db` SÍ se versiona en git. El workflow diario la necesita para
mantener el histórico entre corridas (`--incremental` solo procesa la última temporada).
Son ~2 MB y crece ~10 KB por partido nuevo.

---

## IMPORTANTE el usuario no es tecnico, explicar cambios y pasos de manera simple