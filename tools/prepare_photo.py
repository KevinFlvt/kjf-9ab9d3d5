#!/usr/bin/env python3
"""Prépare une vraie photo pour un emplacement du site.

    python3 tools/prepare_photo.py ~/Photos/IMG_1234.jpg 04
    python3 tools/prepare_photo.py ~/Photos/IMG_1234.jpg 04 --center 0.5,0.3

Ce que fait le script :
  - redresse la photo selon son orientation (portrait / paysage du téléphone)
  - la recadre au format portrait 4:5 (800 x 1000 px)
  - SUPPRIME les métadonnées (position GPS, date, modèle de téléphone)
  - l'enregistre en WebP compressé, avec le nom exact attendu par la page

--center X,Y règle le point à garder au centre du recadrage, de 0 à 1
(0.5,0.5 = milieu ; 0.5,0.3 = plutôt le haut de la photo, pratique pour les visages).
"""
import argparse
import re
import sys
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
PUBLIC = ROOT / "public"
SIZE = (800, 1000)


def slot_filename(number: str) -> str:
    html = (PUBLIC / "index.html").read_text(encoding="utf-8")
    names = re.findall(r'src="images/(\d\d-[^"]+\.webp)"', html)
    wanted = f"{int(number):02d}-"
    for name in names:
        if name.startswith(wanted):
            return name
    sys.exit(f"Aucun emplacement numéro {number}. Emplacements : " + ", ".join(n[:2] for n in names))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("photo", help="chemin de la photo d'origine (jpg, png, heic converti...)")
    ap.add_argument("slot", help="numéro de l'emplacement, de 01 à 12")
    ap.add_argument("--center", default="0.5,0.4", help="point à garder au centre, ex. 0.5,0.3")
    ap.add_argument("--quality", type=int, default=80, help="qualité WebP (défaut 80)")
    args = ap.parse_args()

    try:
        cx, cy = (float(v) for v in args.center.split(","))
    except ValueError:
        sys.exit("--center attend deux nombres entre 0 et 1, par exemple 0.5,0.3")

    name = slot_filename(args.slot)
    img = ImageOps.exif_transpose(Image.open(args.photo)).convert("RGB")
    img = ImageOps.fit(img, SIZE, method=Image.LANCZOS, centering=(cx, cy))

    out = PUBLIC / "images" / name
    img.save(out, "WEBP", quality=args.quality, method=6)  # aucune métadonnée n'est recopiée
    print(f"{out.relative_to(ROOT)} : {out.stat().st_size // 1024} Ko")


if __name__ == "__main__":
    main()
