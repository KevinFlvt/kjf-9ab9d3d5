#!/usr/bin/env python3
"""Génère le QR code final (SVG pour l'impression, PNG pour l'écran).

    python3 tools/make_qr.py https://ton-site.pages.dev/

À faire EN DERNIER, avec l'adresse définitive. Noir sur blanc, marge de 4 modules et
correction d'erreur élevée : c'est ce qui se scanne le mieux, même en plein soleil.
"""
import sys
from pathlib import Path

try:
    import segno
except ImportError:
    sys.exit("Module manquant. Installe-le avec : pip install -r tools/requirements.txt")

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"


def main():
    if len(sys.argv) != 2 or not sys.argv[1].startswith("https://"):
        sys.exit("Usage : python3 tools/make_qr.py https://ton-site.pages.dev/")
    url = sys.argv[1]
    qr = segno.make(url, error="q", micro=False)
    DIST.mkdir(exist_ok=True)
    qr.save(DIST / "qr-jessie.svg", scale=12, border=4)
    qr.save(DIST / "qr-jessie.png", scale=20, border=4)
    qr.terminal(compact=True)
    print(f"{url}\n-> dist/qr-jessie.svg et dist/qr-jessie.png (QR code de version {qr.version}, correction d'erreur Q)")
    print("Teste-le avec l'appareil photo d'un téléphone Android avant de l'imprimer.")


if __name__ == "__main__":
    main()
