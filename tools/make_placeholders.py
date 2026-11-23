#!/usr/bin/env python3
"""Génère les 12 photos provisoires dans public/images/.

Chaque image affiche son numéro, ce qu'elle doit représenter et son nom de fichier :
il suffit de la remplacer par la vraie photo en gardant le même nom
(voir tools/prepare_photo.py pour la recadrer et la compresser).

Un fichier existant n'est jamais écrasé, sauf avec --force.
"""
import argparse
import colorsys
import hashlib
import json
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "public" / "images"
REGISTRY = Path(__file__).resolve().parent / "placeholders.json"
W, H = 800, 1000

# (fichier, titre, ce que la photo doit montrer)
PHOTOS = [
    ("01-seconde-2015-classe.webp", "Classe de seconde, 2015", "Vous deux en seconde, ou une photo de classe"),
    ("02-amis-2017-fou-rire.webp", "Les années amis", "Un fou rire ou une sortie entre amis (2016 à 2019)"),
    ("03-decembre-2019-premiers-instants-couple.webp", "Décembre 2019", "Vos premiers moments en couple"),
    ("04-2020-nous-confinement.webp", "2020", "Un souvenir de 2020 (confinement, balade...)"),
    ("05-2021-nous-vacances.webp", "2021", "Un souvenir de 2021 (vacances...)"),
    ("06-2022-nous-voyage.webp", "2022", "Un souvenir de 2022 (voyage...)"),
    ("07-2022-nous-soiree-amis.webp", "2022", "Un souvenir de 2022 (soirée entre amis...)"),
    ("08-2023-nous-weekend.webp", "2023", "Un souvenir de 2023 (week-end...)"),
    ("09-2023-nous-anniversaire.webp", "2023", "Un souvenir de 2023 (anniversaire...)"),
    ("10-2024-toulouse-cartons-emmenagement.webp", "Toulouse, 2024", "L'emménagement : les cartons"),
    ("11-2024-toulouse-premiere-soiree-chez-nous.webp", "Toulouse, 2024", "Votre première soirée chez vous"),
    ("12-jessie-portrait.webp", "Jessie", "Un beau portrait d'elle"),
]


def load_font(size):
    for base in ("/usr/share/fonts/truetype/dejavu/", "/usr/share/fonts/dejavu/",
                 "/Library/Fonts/", "C:/Windows/Fonts/"):
        for name in ("DejaVuSans-Bold.ttf", "Arial Bold.ttf", "arialbd.ttf"):
            p = Path(base) / name
            if p.exists():
                return ImageFont.truetype(str(p), size)
    try:
        return ImageFont.load_default(size)
    except TypeError:  # très vieille version de Pillow
        return ImageFont.load_default()


def wrap(draw, text, font, max_w):
    lines, cur = [], ""
    for word in text.split():
        test = (cur + " " + word).strip()
        if draw.textlength(test, font=font) <= max_w:
            cur = test
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def make(index, filename, title, subject):
    hue = 0.52 + index * 0.036  # du bleu mer au rose
    top = tuple(int(c * 255) for c in colorsys.hsv_to_rgb(hue % 1, 0.42, 0.78))
    bottom = tuple(int(c * 255) for c in colorsys.hsv_to_rgb((hue + 0.05) % 1, 0.55, 0.40))

    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / (H - 1)
        d.line([(0, y), (W, y)], fill=tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)))
    img = img.convert("RGBA")

    rng = random.Random(index)
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for _ in range(7):
        r = rng.randint(70, 210)
        x, y = rng.randint(-40, W + 40), rng.randint(-40, H + 40)
        gd.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, rng.randint(20, 46)))
    img = Image.alpha_composite(img, glow.filter(ImageFilter.GaussianBlur(26)))

    text = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    td = ImageDraw.Draw(text)
    margin = 64
    td.text((margin - 8, 40), f"{index + 1:02d}", font=load_font(300), fill=(255, 255, 255, 52))

    y = 560
    for line in wrap(td, title, load_font(60), W - 2 * margin):
        td.text((margin, y), line, font=load_font(60), fill=(255, 255, 255, 255))
        y += 72
    y += 12
    for line in wrap(td, subject, load_font(32), W - 2 * margin):
        td.text((margin, y), line, font=load_font(32), fill=(255, 255, 255, 225))
        y += 42

    td.text((margin, H - 150), "Photo provisoire : à remplacer par la vraie", font=load_font(26), fill=(255, 255, 255, 235))
    td.text((margin, H - 112), "(portrait 4:5, voir tools/prepare_photo.py)", font=load_font(22), fill=(255, 255, 255, 190))
    for i, line in enumerate(wrap(td, filename, load_font(21), W - 2 * margin)):
        td.text((margin, H - 76 + i * 26), line, font=load_font(21), fill=(255, 255, 255, 255))

    return Image.alpha_composite(img, text).convert("RGB")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--force", action="store_true", help="écrase aussi les fichiers existants")
    args = ap.parse_args()

    OUT.mkdir(parents=True, exist_ok=True)
    registry = json.loads(REGISTRY.read_text()) if REGISTRY.exists() else {}
    made = skipped = 0
    for i, (filename, title, subject) in enumerate(PHOTOS):
        path = OUT / filename
        if path.exists() and not args.force:
            skipped += 1
            continue
        make(i, filename, title, subject).save(path, "WEBP", quality=78, method=6)
        registry[filename] = hashlib.sha256(path.read_bytes()).hexdigest()
        made += 1
    REGISTRY.write_text(json.dumps(registry, indent=2, sort_keys=True) + "\n")
    print(f"{made} photo(s) provisoire(s) créée(s), {skipped} déjà présente(s) dans {OUT}")


if __name__ == "__main__":
    main()
