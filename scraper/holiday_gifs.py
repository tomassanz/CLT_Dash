"""
holiday_gifs.py — Genera las animaciones de los mails de Navidad y Año Nuevo.

Se corrió a mano (diciembre 2026) y los GIF quedaron en frontend/public/email/,
desde donde el sitio los sirve para los mails (https://www.cltfutbol.com.uy/email/...).
No corre en ningún workflow.

- navidad-clt.gif: no tiene año, sirve todos los años.
- anio-nuevo-AAAA.gif: lleva el año que empieza. Para el mail del 31/12/2027 hay
  que generar el de 2028 (si no existe, el mail sale igual pero sin animación).

Uso (necesita Pillow, que no está en requirements.txt a propósito):
    pip install pillow
    python holiday_gifs.py          # Navidad + Año Nuevo del año que viene
    python holiday_gifs.py 2028     # Navidad + Año Nuevo 2028

Colores del CLT: bordó #6B2D2D, dorado #D4A843, fondo oscuro #2A1010.
"""

import math
import random
import sys
from datetime import date
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT_DIR = Path(__file__).parent.parent / "frontend" / "public" / "email"

W, H = 520, 300          # tamaño final (el mail tiene 520 px de ancho)
SS = 3                   # supersampling para bordes suaves
FRAMES = 36
FRAME_MS = 70

BG       = (42, 16, 16)      # #2A1010
BORDO    = (107, 45, 45)     # #6B2D2D
GOLD     = (212, 168, 67)    # #D4A843
WHITE    = (255, 255, 255)
CREAM    = (250, 246, 241)
BLACK    = (30, 20, 20)
HAT_RED  = (200, 40, 40)


def s(v: float) -> int:
    return int(round(v * SS))


def regular_polygon(cx, cy, r, n, rot):
    return [(cx + r * math.cos(rot + 2 * math.pi * i / n),
             cy + r * math.sin(rot + 2 * math.pi * i / n)) for i in range(n)]


def draw_ball(img: Image.Image, cx: float, cy: float, r: float, rot: float) -> None:
    """Pelota de fútbol: círculo blanco con pentágonos negros, recortada al círculo."""
    size = s(2 * r) + 4
    ball = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(ball)
    c = size / 2
    R = s(r)
    d.ellipse([c - R, c - R, c + R, c + R], fill=CREAM)
    # pentágono central + 5 alrededor (se recortan en el borde)
    pr = R * 0.36
    d.polygon(regular_polygon(c, c, pr, 5, rot - math.pi / 2), fill=BLACK)
    for i in range(5):
        a = rot - math.pi / 2 + 2 * math.pi * i / 5 + math.pi / 5
        px, py = c + R * 0.92 * math.cos(a), c + R * 0.92 * math.sin(a)
        d.polygon(regular_polygon(px, py, pr * 0.95, 5, a + math.pi), fill=BLACK)
        # costuras
        ex, ey = c + pr * math.cos(a), c + pr * math.sin(a)
        d.line([(ex, ey), (c + R * 0.62 * math.cos(a), c + R * 0.62 * math.sin(a))],
               fill=BLACK, width=max(1, s(1.4)))
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).ellipse([c - R, c - R, c + R, c + R], fill=255)
    ball.putalpha(Image.composite(ball.getchannel("A"), Image.new("L", (size, size), 0), mask))
    ImageDraw.Draw(ball).ellipse([c - R, c - R, c + R, c + R], outline=BLACK, width=s(2))
    img.alpha_composite(ball, (int(s(cx) - c), int(s(cy) - c)))


def star(d: ImageDraw.ImageDraw, cx, cy, r, color):
    pts = []
    for i in range(10):
        rr = r if i % 2 == 0 else r * 0.45
        a = -math.pi / 2 + math.pi * i / 5
        pts.append((s(cx) + s(rr) * math.cos(a), s(cy) + s(rr) * math.sin(a)))
    d.polygon(pts, fill=color)


def to_gif(frames: list[Image.Image], path: Path) -> None:
    """Paleta única para todos los cuadros (evita parpadeos) y GIF en loop."""
    small = [f.convert("RGB").resize((W, H), Image.LANCZOS) for f in frames]
    sheet = Image.new("RGB", (W, H * 4))
    for i, f in enumerate(small[:: max(1, len(small) // 4)][:4]):
        sheet.paste(f, (0, H * i))
    pal = sheet.quantize(colors=128, method=Image.Quantize.MEDIANCUT)
    q = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in small]
    q[0].save(path, save_all=True, append_images=q[1:], duration=FRAME_MS,
              loop=0, optimize=True, disposal=1)
    print(f"✓ {path.name}: {path.stat().st_size / 1024:.0f} KB, {len(q)} cuadros")


# ── Navidad: pelota con gorro de Papá Noel picando, nieve y estrellas ────────

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def title(d: ImageDraw.ImageDraw, text: str, y: float, size: int, color) -> None:
    font = ImageFont.truetype(FONT_BOLD, s(size))
    d.text((s(W / 2), s(y)), text, font=font, fill=color, anchor="mm")


def navidad() -> None:
    rnd = random.Random(24)
    flakes = [(rnd.uniform(0, W), rnd.uniform(0, H), rnd.choice([1, 1, 2]),
               rnd.uniform(1.2, 2.8), rnd.uniform(0, 2 * math.pi)) for _ in range(70)]
    stars = [(rnd.uniform(20, W - 20), rnd.uniform(64, 150), rnd.uniform(3, 6),
              rnd.uniform(0, 2 * math.pi)) for _ in range(9)]
    ground = H - 38
    r = 46
    frames = []
    for t in range(FRAMES):
        ph = t / FRAMES
        img = Image.new("RGBA", (s(W), s(H)), BG + (255,))
        d = ImageDraw.Draw(img)
        # cancha nevada
        d.rectangle([0, s(ground), s(W), s(H)], fill=BORDO)
        d.line([0, s(ground), s(W), s(ground)], fill=GOLD, width=s(3))
        # estrellas que titilan (doradas)
        for sx, sy, sr, sp in stars:
            k = 0.55 + 0.45 * math.sin(2 * math.pi * ph * 2 + sp)
            star(d, sx, sy, sr * (0.7 + 0.5 * k), tuple(int(c * k + BG[i] * (1 - k)) for i, c in enumerate(GOLD)))
        # pelota: 2 piques por vuelta, se aplasta un poco al tocar el piso
        bounce = abs(math.sin(math.pi * ph * 2))
        cy = ground - r - 52 * bounce
        cx = W / 2
        draw_ball(img, cx, cy, r, rot=2 * math.pi / 5 * ph * 2)
        d = ImageDraw.Draw(img)
        # sombra
        sw = 40 * (1 - 0.5 * bounce)
        d.ellipse([s(cx - sw), s(ground + 6), s(cx + sw), s(ground + 14)], fill=(70, 28, 28))
        # gorro de Papá Noel (no gira con la pelota; la punta se balancea)
        top = cy - r * 0.55
        sway = 10 * math.sin(2 * math.pi * ph * 2 + 1.2)
        hat = [(s(cx - r * 0.88), s(top + 6)), (s(cx + r * 0.80), s(top - 2)),
               (s(cx + 34 + sway), s(top - 62)), (s(cx + 6), s(top - 46))]
        d.polygon(hat, fill=HAT_RED)
        d.rounded_rectangle([s(cx - r * 0.98), s(top - 6), s(cx + r * 0.92), s(top + 12)],
                            radius=s(9), fill=WHITE)
        pr = 9
        d.ellipse([s(cx + 34 + sway - pr), s(top - 62 - pr), s(cx + 34 + sway + pr), s(top - 62 + pr)], fill=WHITE)
        # nieve (cada copo recorre la altura un número entero de veces por vuelta)
        for fx, fy, fr, sp, fp in flakes:
            speed = 1 if fr == 1 else 2
            y = (fy + speed * H * ph) % H
            x = fx + 6 * math.sin(2 * math.pi * ph + fp)
            d.ellipse([s(x - fr), s(y - fr), s(x + fr), s(y + fr)], fill=WHITE)
        title(d, "¡FELIZ NAVIDAD, FAMILIA CLT!", 34, 25, GOLD)
        frames.append(img)
    to_gif(frames, OUT_DIR / "navidad-clt.gif")


# ── Año Nuevo: "2027" con la pelota como cero y fuegos artificiales ──────────

def anio_nuevo(year: int) -> None:
    rnd = random.Random(31)
    font = ImageFont.truetype(FONT_BOLD, s(96))
    colors = [GOLD, WHITE, (232, 120, 120), GOLD]
    bursts = []
    for i in range(5):
        bursts.append((rnd.uniform(50, W - 50), rnd.uniform(30, 110),
                       i / 5 + rnd.uniform(-0.03, 0.03), colors[i % len(colors)]))
    digits = str(year)
    frames = []
    for t in range(FRAMES):
        ph = t / FRAMES
        img = Image.new("RGBA", (s(W), s(H)), BG + (255,))
        d = ImageDraw.Draw(img)
        # fuegos artificiales: cada uno explota una vez por vuelta y se apaga
        for bx, by, start, col in bursts:
            age = (ph - start) % 1.0
            if age > 0.45:
                continue
            k = age / 0.45
            rad = 10 + 55 * math.sqrt(k)
            fade = 1 - k
            c = tuple(int(col[i] * fade + BG[i] * (1 - fade)) for i in range(3))
            for j in range(14):
                a = 2 * math.pi * j / 14
                x, y = bx + rad * math.cos(a), by + rad * math.sin(a) + 12 * k * k
                pr = 2.6 * (1 - 0.5 * k)
                d.ellipse([s(x - pr), s(y - pr), s(x + pr), s(y + pr)], fill=c)
                x2, y2 = bx + rad * 0.7 * math.cos(a), by + rad * 0.7 * math.sin(a) + 8 * k * k
                d.line([s(x2), s(y2), s(x), s(y)], fill=c, width=s(1.2))
        # "2027" con la pelota en lugar del 0 (se ubica por la tinta de cada dígito)
        base_y = 182
        gap = 12
        ball_r = 40
        inks = [font.getbbox(ch, anchor="ls") for ch in digits]
        widths = [(b[2] - b[0]) / SS if ch != "0" else 2 * ball_r for ch, b in zip(digits, inks)]
        x = (W - sum(widths) - gap * (len(digits) - 1)) / 2
        for ch, w, b in zip(digits, widths, inks):
            if ch == "0":
                bob = 4 * math.sin(2 * math.pi * ph * 2)
                draw_ball(img, x + ball_r, base_y - 36 + bob, ball_r, rot=2 * math.pi / 5 * ph * 2)
                d = ImageDraw.Draw(img)
            else:
                d.text((s(x) - b[0], s(base_y)), ch, font=font, fill=GOLD, anchor="ls")
            x += w + gap
        # línea dorada y destellos
        d.line([s(W / 2 - 150), s(base_y + 26), s(W / 2 + 150), s(base_y + 26)], fill=GOLD, width=s(3))
        for i in range(6):
            k = 0.5 + 0.5 * math.sin(2 * math.pi * (ph * 3 + i / 6))
            if k > 0.6:
                sx = W / 2 - 150 + 60 * i
                star(d, sx, base_y + 26, 5 * k, WHITE)
        title(d, "¡FELIZ AÑO NUEVO, FAMILIA CLT!", 262, 22, CREAM)
        frames.append(img)
    to_gif(frames, OUT_DIR / f"anio-nuevo-{year}.gif")


if __name__ == "__main__":
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    navidad()
    anio_nuevo(int(sys.argv[1]) if len(sys.argv) > 1 else date.today().year + 1)
