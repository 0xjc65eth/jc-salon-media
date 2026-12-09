"""Motor de vídeos da marca JC Hair Studio's 62 (1080x1920, 30 fps).
Cada vídeo = lista de cenas; cada cena = lista de elementos com tempo de entrada.
Fundo preto com vinheta dourada, moldura fina e brilhos — mesma identidade do Reel de Natal."""
import math
import os
import random
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
FONT_DIR = os.environ.get("FONT_DIR", "/home/claude/fonts")
BG = (11, 11, 11)
BRASS = (201, 164, 92)
BRASS_LIGHT = (230, 201, 138)
IVORY = (240, 234, 222)

_font_cache = {}


def font(name, size, weight):
    key = (name, size, weight)
    if key not in _font_cache:
        f = ImageFont.truetype(os.path.join(FONT_DIR, name), size)
        f.set_variation_by_axes([weight])
        _font_cache[key] = f
    return _font_cache[key]


# estilos: (fonte, tamanho, peso, cor, espaçamento entre letras)
STYLES = {
    "hero": ("PlayfairDisplay.ttf", 200, 700, BRASS_LIGHT, 0),
    "title": ("PlayfairDisplay.ttf", 130, 700, BRASS_LIGHT, 0),
    "title_s": ("PlayfairDisplay.ttf", 96, 700, BRASS_LIGHT, 0),
    "serif": ("PlayfairDisplay.ttf", 84, 400, IVORY, 0),
    "serif_s": ("PlayfairDisplay.ttf", 64, 500, IVORY, 0),
    "label": ("Montserrat.ttf", 38, 600, BRASS, 12),
    "body": ("Montserrat.ttf", 46, 400, IVORY, 0),
    "body_s": ("Montserrat.ttf", 40, 400, IVORY, 0),
    "handle": ("Montserrat.ttf", 46, 600, BRASS_LIGHT, 0),
    "num": ("PlayfairDisplay.ttf", 320, 700, BRASS, 0),
}

yy, xx = np.mgrid[0:H, 0:W]
_d = np.sqrt(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H * 0.45) / (H * 0.6)) ** 2)
_glow = np.clip(1.0 - _d, 0, 1) ** 2
_base = np.zeros((H, W, 3), dtype=np.float32)
for _i, _c in enumerate(BG):
    _base[..., _i] = _c + _glow * (34 if _i < 2 else 22)
BASE_IMG = Image.fromarray(np.clip(_base, 0, 255).astype(np.uint8), "RGB").convert("RGBA")


def make_particles(seed):
    rng = random.Random(seed)
    return [dict(x=rng.uniform(0, W), y=rng.uniform(0, H), r=rng.uniform(1.5, 4.5),
                 speed=rng.uniform(18, 55), phase=rng.uniform(0, 6.28), tw=rng.uniform(1.0, 2.6))
            for _ in range(80)]


def ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def window(t, t_in, t_out, fade=0.45):
    return max(0.0, min(ease((t - t_in) / fade), 1 - ease((t - (t_out - fade)) / fade)))


def _measure(draw, text, f, spacing):
    b = draw.textbbox((0, 0), text, font=f)
    w = b[2] - b[0] if spacing == 0 else sum(draw.textlength(c, font=f) for c in text) + spacing * (len(text) - 1)
    return w, b[3] - b[1]


def draw_text(layer, text, style, cy, alpha, rise=0.0, color=None):
    if alpha <= 0:
        return
    name, size, weight, col, spacing = STYLES[style]
    f = font(name, size, weight)
    draw = ImageDraw.Draw(layer)
    w, h = _measure(draw, text, f, spacing)
    if w > W - 200:  # nunca passa da área segura lateral
        raise ValueError(f"Texto largo demais ({int(w)}px): {text!r}")
    x, y = (W - w) / 2, cy - h / 2 + rise
    fill = (color or col) + (int(255 * alpha),)
    if spacing == 0:
        draw.text((x, y), text, font=f, fill=fill)
    else:
        for c in text:
            draw.text((x, y), c, font=f, fill=fill)
            x += draw.textlength(c, font=f) + spacing


def hline(layer, cy, half, alpha):
    if alpha > 0 and half > 0:
        ImageDraw.Draw(layer).line([(W / 2 - half, cy), (W / 2 + half, cy)],
                                   fill=BRASS + (int(255 * alpha),), width=3)


def diamond(layer, cy, r, alpha):
    if alpha > 0:
        cx = W / 2
        ImageDraw.Draw(layer).polygon([(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)],
                                      fill=BRASS + (int(255 * alpha),))


class Video:
    """scenes: lista de (t_inicio, t_fim, elementos). Elemento: dict(kind, ...).
    kind 'text': text, style, y, at  |  'line': y, half, at  |  'diamond': y, at.
    A última cena fica na tela até o fim (sem fade de saída)."""

    def __init__(self, scenes, duration, seed=0):
        self.scenes, self.duration = scenes, duration
        self.particles = make_particles(seed)

    def frame(self, t):
        img = BASE_IMG.copy()
        sp = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        sd = ImageDraw.Draw(sp)
        for p in self.particles:
            y = (p["y"] - p["speed"] * t) % H
            a = 0.25 + 0.75 * (0.5 + 0.5 * math.sin(p["phase"] + t * p["tw"] * 2))
            r = p["r"]
            sd.ellipse([p["x"] - r, y - r, p["x"] + r, y + r], fill=BRASS_LIGHT + (int(150 * a),))
        img = Image.alpha_composite(img, sp.filter(ImageFilter.GaussianBlur(1.2)))
        L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dr = ImageDraw.Draw(L)
        m, k = 64, ease(t / 1.2)
        if k > 0:
            col = BRASS + (int(200 * k),)
            dr.line([(m, m), (m + (W - 2 * m) * k, m)], fill=col, width=2)
            dr.line([(W - m, H - m), (W - m - (W - 2 * m) * k, H - m)], fill=col, width=2)
            dr.line([(m, H - m), (m, H - m - (H - 2 * m) * k)], fill=col, width=2)
            dr.line([(W - m, m), (W - m, m + (H - 2 * m) * k)], fill=col, width=2)
        last = len(self.scenes) - 1
        for si, (s0, s1, els) in enumerate(self.scenes):
            if t < s0 - 0.01 or t > s1 + 0.01:
                continue
            end = 1e9 if si == last else s1
            for e in els:
                at = s0 + e.get("at", 0)
                a = window(t, at, end)
                r = (1 - ease((t - at) / 0.7)) * e.get("rise", 36)
                if e["kind"] == "text":
                    draw_text(L, e["text"], e["style"], e["y"], a, r, e.get("color"))
                elif e["kind"] == "line":
                    hline(L, e["y"], e.get("half", 150) * ease((t - at) / 0.7), a)
                elif e["kind"] == "diamond":
                    diamond(L, e["y"] + r, 8, a)
        img = Image.alpha_composite(img, L)
        if t < 0.3:
            img = Image.blend(Image.new("RGBA", (W, H), BG + (255,)), img, t / 0.3)
        return img.convert("RGB")

    def render(self, out_mp4, music_seed, workdir):
        os.makedirs(workdir, exist_ok=True)
        files = []
        bounds = [s[0] for s in self.scenes] + [self.duration]
        for i in range(len(self.scenes)):
            t0, t1 = bounds[i], bounds[i + 1]
            final = os.path.join(workdir, f"s{i}.mp4")
            tmp = os.path.join(workdir, f"s{i}.tmp.mp4")
            p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo",
                                  "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                                  "-c:v", "libx264", "-crf", "18", "-preset", "veryfast",
                                  "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
            for n in range(round(t0 * FPS), round(t1 * FPS)):
                p.stdin.write(self.frame(n / FPS).tobytes())
            p.stdin.close()
            if p.wait() != 0:
                raise RuntimeError(f"ffmpeg falhou: {out_mp4} cena {i}")
            os.replace(tmp, final)
            files.append(final)
        lst = os.path.join(workdir, "list.txt")
        with open(lst, "w") as fh:
            fh.writelines(f"file '{f}'\n" for f in files)
        silent = os.path.join(workdir, "silent.mp4")
        wav = os.path.join(workdir, "music.wav")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0",
                        "-i", lst, "-c", "copy", silent], check=True)
        subprocess.run(["python3", os.path.join(os.path.dirname(os.path.abspath(__file__)), "make_music.py"), str(self.duration), wav,
                        str(music_seed)], check=True, stdout=subprocess.DEVNULL)
        tmp_out = out_mp4[:-4] + ".tmp.mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", silent, "-i", wav,
                        "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        "-shortest", "-movflags", "+faststart", tmp_out], check=True)
        os.replace(tmp_out, out_mp4)
        return out_mp4
