"""Reel animado de Natal - JC Hair Studio's 62 (1080x1920, 30 fps, 16 s)."""
import math
import os
import random
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
FONT_DIR = os.environ.get("FONT_DIR", "/home/claude/fonts")
OUT_DIR = os.environ.get("OUT_DIR", "/home/claude/reel/out")
os.makedirs(OUT_DIR, exist_ok=True)

BG = (11, 11, 11)
BRASS = (201, 164, 92)
BRASS_LIGHT = (230, 201, 138)
IVORY = (240, 234, 222)


def font(name, size, weight):
    f = ImageFont.truetype(os.path.join(FONT_DIR, name), size)
    f.set_variation_by_axes([weight])
    return f


SERIF = lambda s, w=700: font("PlayfairDisplay.ttf", s, w)
SANS = lambda s, w=500: font("Montserrat.ttf", s, w)

# ---------- fundo: preto com vinheta suave (pré-calculado) ----------
yy, xx = np.mgrid[0:H, 0:W]
d = np.sqrt(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H * 0.45) / (H * 0.6)) ** 2)
glow = np.clip(1.0 - d, 0, 1) ** 2
base = np.zeros((H, W, 3), dtype=np.float32)
for i, c in enumerate(BG):
    base[..., i] = c + glow * (34 if i < 2 else 22)  # leve calor dourado no centro
BASE_IMG = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8), "RGB")

# ---------- partículas douradas (brilhos de festa) ----------
rng = random.Random(62)
PARTICLES = [
    dict(x=rng.uniform(0, W), y=rng.uniform(0, H), r=rng.uniform(1.5, 4.5),
         speed=rng.uniform(18, 55), phase=rng.uniform(0, 6.28), tw=rng.uniform(1.0, 2.6))
    for _ in range(80)
]


def ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def window(t, t_in, t_out, fade=0.45):
    """Opacidade 0..1: entra em t_in, sai em t_out."""
    a = ease((t - t_in) / fade)
    b = 1 - ease((t - (t_out - fade)) / fade)
    return max(0.0, min(a, b))


def text_size(draw, text, f, spacing=0):
    if spacing == 0:
        b = draw.textbbox((0, 0), text, font=f)
        return b[2] - b[0], b[3] - b[1]
    w = sum(draw.textlength(ch, font=f) for ch in text) + spacing * (len(text) - 1)
    b = draw.textbbox((0, 0), text, font=f)
    return w, b[3] - b[1]


def draw_text(layer, text, f, cy, color, alpha, spacing=0, rise=0.0):
    """Texto centralizado horizontalmente; cy = centro vertical."""
    if alpha <= 0:
        return
    draw = ImageDraw.Draw(layer)
    w, h = text_size(draw, text, f, spacing)
    x = (W - w) / 2
    y = cy - h / 2 + rise
    fill = color + (int(255 * alpha),)
    if spacing == 0:
        draw.text((x, y), text, font=f, fill=fill)
    else:
        for ch in text:
            draw.text((x, y), ch, font=f, fill=fill)
            x += draw.textlength(ch, font=f) + spacing


def hline(layer, cy, half_width, alpha, color=BRASS, width=3):
    if alpha <= 0 or half_width <= 0:
        return
    ImageDraw.Draw(layer).line([(W / 2 - half_width, cy), (W / 2 + half_width, cy)],
                               fill=color + (int(255 * alpha),), width=width)


def diamond(layer, cx, cy, r, alpha):
    if alpha <= 0:
        return
    ImageDraw.Draw(layer).polygon([(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)],
                                  fill=BRASS + (int(255 * alpha),))


def frame(t):
    img = BASE_IMG.copy().convert("RGBA")

    # partículas
    sp = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sp)
    for p in PARTICLES:
        y = (p["y"] - p["speed"] * t) % H
        a = 0.25 + 0.75 * (0.5 + 0.5 * math.sin(p["phase"] + t * p["tw"] * 2))
        r = p["r"]
        sd.ellipse([p["x"] - r, y - r, p["x"] + r, y + r], fill=BRASS_LIGHT + (int(150 * a),))
    img = Image.alpha_composite(img, sp.filter(ImageFilter.GaussianBlur(1.2)))

    L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(L)

    # moldura dourada fina, desenhada no início e mantida
    m = 64
    k = ease(t / 1.2)
    if k > 0:
        col = BRASS + (int(200 * k),)
        dr.line([(m, m), (m + (W - 2 * m) * k, m)], fill=col, width=2)
        dr.line([(W - m, H - m), (W - m - (W - 2 * m) * k, H - m)], fill=col, width=2)
        dr.line([(m, H - m), (m, H - m - (H - 2 * m) * k)], fill=col, width=2)
        dr.line([(W - m, m), (W - m, m + (H - 2 * m) * k)], fill=col, width=2)

    # Cena 1 (0-3 s): marca
    a = window(t, 0.3, 3.0)
    r = (1 - ease((t - 0.3) / 0.8)) * 40
    draw_text(L, "JC", SERIF(300, 600), 600, BRASS_LIGHT, a, rise=r)
    hline(L, 880, 180 * ease((t - 0.7) / 0.8), a)
    draw_text(L, "HAIR STUDIO'S 62", SANS(52, 500), 950, IVORY, window(t, 0.9, 3.0), spacing=10)
    draw_text(L, "BRUXELLES", SANS(32, 400), 1030, BRASS, window(t, 1.2, 3.0), spacing=14)

    # Cena 2 (3-6.5 s): Noël approche
    a = window(t, 3.0, 6.5)
    r = (1 - ease((t - 3.0) / 0.8)) * 50
    draw_text(L, "Noël", SERIF(230, 700), 690, BRASS_LIGHT, a, rise=r)
    draw_text(L, "approche…", SERIF(96, 400), 905, IVORY, window(t, 3.4, 6.5))
    hline(L, 1010, 140 * ease((t - 3.7) / 0.7), window(t, 3.7, 6.5))
    draw_text(L, "Votre look de fête", SANS(48, 400), 1095, IVORY, window(t, 4.0, 6.5))
    draw_text(L, "commence ici.", SANS(48, 400), 1160, IVORY, window(t, 4.2, 6.5))

    # Cena 3 (6.5-10.5 s): serviços
    draw_text(L, "NOS SIGNATURES", SANS(38, 600), 470, BRASS, window(t, 6.5, 10.5), spacing=12)
    items = ["Brazilian Signature Ombré", "Lissage brésilien", "Coloration & Balayage",
             "Manucure & Onglerie", "Coupe homme & Barbe"]
    for i, it in enumerate(items):
        t0 = 6.8 + i * 0.35
        a = window(t, t0, 10.5)
        r = (1 - ease((t - t0) / 0.6)) * 30
        cy = 620 + i * 140
        draw_text(L, it, SERIF(64, 500), cy, IVORY, a, rise=r)
        if i < len(items) - 1:
            diamond(L, W / 2, cy + 70 + r, 7, a * 0.9)

    # Cena 4 (10.5-13 s): vagas limitadas + dias fechados
    a = window(t, 10.5, 13.0)
    r = (1 - ease((t - 10.5) / 0.7)) * 40
    draw_text(L, "PLACES", SERIF(150, 700), 700, BRASS_LIGHT, a, rise=r)
    draw_text(L, "LIMITÉES", SERIF(150, 700), 870, BRASS_LIGHT, window(t, 10.7, 13.0), rise=r)
    hline(L, 1000, 160 * ease((t - 11.0) / 0.6), window(t, 11.0, 13.0))
    draw_text(L, "Fermé le 26/12 et le 01/01", SANS(44, 500), 1090, IVORY, window(t, 11.2, 13.0))

    # Cena 5 (13-16 s): chamada para reservar (fica até o fim)
    a = window(t, 13.0, 99)
    r = (1 - ease((t - 13.0) / 0.7)) * 40
    draw_text(L, "Réservez", SERIF(160, 700), 620, BRASS_LIGHT, a, rise=r)
    draw_text(L, "maintenant", SERIF(110, 400), 790, IVORY, window(t, 13.25, 99), rise=r)
    hline(L, 900, 170 * ease((t - 13.5) / 0.6), window(t, 13.5, 99))
    draw_text(L, "Salonkee · Planity · Treatwell", SANS(44, 500), 990, IVORY, window(t, 13.7, 99))
    draw_text(L, "Rue des Éburons 25 — Bruxelles", SANS(38, 400), 1070, IVORY, window(t, 13.9, 99))
    draw_text(L, "@jchairstudio.brussels", SANS(46, 600), 1170, BRASS_LIGHT, window(t, 14.1, 99))

    img = Image.alpha_composite(img, L)
    # fade de entrada do primeiro quadro
    if t < 0.3:
        img = Image.blend(Image.new("RGBA", (W, H), BG + (255,)), img, t / 0.3)
    return img.convert("RGB")


SCENES = [(0, 3.0), (3.0, 6.5), (6.5, 10.5), (10.5, 13.0), (13.0, 16.0)]


def render_scene(idx, t0, t1):
    final = os.path.join(OUT_DIR, f"scene{idx}.mp4")
    tmp = os.path.join(OUT_DIR, f"scene{idx}.tmp.mp4")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "18",
           "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    n0, n1 = round(t0 * FPS), round(t1 * FPS)
    for n in range(n0, n1):
        p.stdin.write(frame(n / FPS).tobytes())
    p.stdin.close()
    if p.wait() != 0:
        raise SystemExit(f"ffmpeg falhou na cena {idx}")
    os.replace(tmp, final)
    return final


if __name__ == "__main__":
    if sys.argv[1:] == ["stills"]:
        for t in (1.8, 5.2, 9.5, 12.2, 15.5):
            frame(t).save(os.path.join(OUT_DIR, f"still_{t}.png"))
    else:
        files = [render_scene(i, a, b) for i, (a, b) in enumerate(SCENES)]
        lst = os.path.join(OUT_DIR, "list.txt")
        with open(lst, "w") as fh:
            fh.writelines(f"file '{f}'\n" for f in files)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0",
                        "-i", lst, "-c", "copy", "-movflags", "+faststart",
                        os.environ.get("FINAL_MP4", "/home/claude/reel/Reel Noel JC Hair Studios 62.mp4")], check=True)
        print("ok")
