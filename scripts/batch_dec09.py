"""Lote de 09/12: 1 Reel (5 gestes hiver) + 8 stories. Uso: python3 batch_dec09.py [stills]"""
import os
import sys

from engine import Video
from PIL import Image

OUT = os.environ.get("OUT_DIR", "/home/claude/reel/09-12")
os.makedirs(OUT, exist_ok=True)


def T(text, style, y, at=0.0):
    return dict(kind="text", text=text, style=style, y=y, at=at)


def Ln(y, at=0.0, half=150):
    return dict(kind="line", y=y, at=at, half=half)


def D(y, at=0.0):
    return dict(kind="diamond", y=y, at=at)


CTA = [T("Salonkee · Planity · Treatwell", "body", 1050, 0.8),
       T("Rue des Éburons 25 — Bruxelles", "body_s", 1125, 1.0),
       T("@jchairstudio.brussels", "handle", 1220, 1.2)]

# ---------- Reel: 5 gestes pour l'hiver ----------
tips = [
    ("1", ["Eau tiède"], ["L'eau très chaude", "dessèche les longueurs."]),
    ("2", ["Un masque", "par semaine"], ["5 à 10 minutes de pose."]),
    ("3", ["Protecteur", "thermique"], ["Avant sèche-cheveux", "et lisseur."]),
    ("4", ["Taie en soie"], ["Moins de frottements,", "moins de frisottis."]),
    ("5", ["Les pointes", "coupées"], ["Toutes les 8 à 10 semaines."]),
]
scenes = [(0, 4.0, [T("CET HIVER", "label", 560), T("5 gestes", "hero", 720, 0.2),
                    T("pour des cheveux", "serif", 950, 0.5), T("sublimes", "serif", 1050, 0.7),
                    Ln(1150, 0.9)])]
for i, (num, title, body) in enumerate(tips):
    s0 = 4.0 + i * 3.0
    els = [T(num, "num", 540)]
    for j, line in enumerate(title):
        els.append(T(line, "title_s", 880 + j * 105, 0.2 + j * 0.1))
    yb = 880 + len(title) * 105 + 40
    for j, line in enumerate(body):
        els.append(T(line, "body", yb + j * 62, 0.5 + j * 0.1))
    scenes.append((s0, s0 + 3.0, els))
scenes.append((19.0, 24.0, [T("PRENEZ SOIN DE VOUS", "label", 560), T("Réservez", "title", 710, 0.2),
                            T("votre rendez-vous", "serif", 860, 0.4), Ln(960, 0.6)] + CTA))
VIDEOS = {"Reel 5 gestes hiver": (Video(scenes, 24.0, seed=5), 11)}

# ---------- 8 stories de 6 s ----------
stories = [
    ("Story 1 Agenda decembre", [T("DÉCEMBRE", "label", 620), T("Agenda", "title", 760, 0.2),
                                 T("ouvert", "title", 900, 0.35), Ln(1045, 0.6),
                                 T("Cheveux, ongles ou barbe :", "body", 1135, 0.8),
                                 T("réservez votre look de fête", "body_s", 1205, 1.0)]),
    ("Story 2 J-16 avant Noel", [T("COMPTE À REBOURS", "label", 600), T("J-16", "num", 820, 0.2),
                                 T("avant Noël", "serif", 1125, 0.5),
                                 T("Réservez votre créneau", "body", 1220, 0.8)]),
    ("Story 3 Nos signatures", [T("NOS SIGNATURES", "label", 520)] + [
        e for i, it in enumerate(["Brazilian Signature Ombré", "Lissage brésilien",
                                  "Coloration & Balayage", "Manucure & Onglerie",
                                  "Coupe homme & Barbe"])
        for e in ([T(it, "serif_s", 650 + i * 135, 0.3 + i * 0.3)]
                  + ([D(650 + i * 135 + 68, 0.3 + i * 0.3)] if i < 4 else []))]),
    ("Story 4 Brazilian Signature Ombre", [T("LA SIGNATURE DU SALON", "label", 600),
                                           T("Brazilian", "title_s", 760, 0.2),
                                           T("Signature Ombré", "title_s", 870, 0.35), Ln(980, 0.6),
                                           T("Blond lumineux, racines douces,", "body", 1070, 0.8),
                                           T("fondu sur mesure.", "body", 1132, 0.9)]),
    ("Story 5 Ongles de fete", [T("ONGLES DE FÊTE", "label", 620), T("Rouge,", "title", 760, 0.2),
                                T("doré,", "title", 900, 0.35), T("glitter", "title", 1040, 0.5),
                                Ln(1170, 0.7), T("Manucure & onglerie au salon", "body", 1250, 0.9)]),
    ("Story 6 Lissage bresilien", [T("LISSAGE BRÉSILIEN", "label", 640),
                                   T("Une brillance", "title_s", 790, 0.2),
                                   T("pour les fêtes", "title_s", 900, 0.35), Ln(1010, 0.6),
                                   T("Cheveux lisses, doux", "body", 1100, 0.8),
                                   T("et disciplinés.", "body", 1162, 0.9)]),
    ("Story 7 Coupe et barbe", [T("HOMMES", "label", 640), T("Coupe", "title", 780, 0.2),
                                T("& barbe", "title", 910, 0.35), Ln(1055, 0.6),
                                T("Prêt pour Noël, sans attendre.", "body", 1145, 0.8)]),
    ("Story 8 Infos fetes", [T("INFOS FÊTES", "label", 560), T("Fermé le", "serif", 700, 0.2),
                             T("26/12 et 01/01", "title_s", 830, 0.35), Ln(950, 0.6),
                             T("Réservez sur", "body_s", 1040, 0.8)] + [
        dict(e, y=e["y"] + 70, at=e["at"] + 0.2) for e in CTA]),
]
for k, (name, els) in enumerate(stories):
    VIDEOS[name] = (Video([(0, 6.0, els)], 6.0, seed=100 + k), 200 + k)

if __name__ == "__main__":
    if sys.argv[1:] == ["stills"]:
        thumbs = []
        for name, (v, _) in VIDEOS.items():
            ts = [s[0] + 1.9 for s in v.scenes] if len(v.scenes) > 1 else [4.5]
            for t in ts:
                thumbs.append(v.frame(t).resize((270, 480)))
        cols = 8
        rows = (len(thumbs) + cols - 1) // cols
        sheet = Image.new("RGB", (270 * cols, 480 * rows))
        for i, im in enumerate(thumbs):
            sheet.paste(im, ((i % cols) * 270, (i // cols) * 480))
        sheet.save(os.path.join(OUT, "contact.png"))
        print(len(thumbs), "quadros")
    else:
        for name, (v, mseed) in VIDEOS.items():
            path = os.path.join(OUT, name + ".mp4")
            v.render(path, mseed, os.path.join(OUT, "_work", name.replace(" ", "_")))
            print("ok", path)
