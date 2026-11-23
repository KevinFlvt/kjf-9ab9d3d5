#!/usr/bin/env python3
"""Produit dist/jessie-offline.html : la page complète dans UN seul fichier
(polices, styles, script et photos intégrés). Il s'ouvre sans réseau.

Usage de secours : tu le gardes sur ton téléphone si le réseau du bateau est mauvais.
Elle ne pourra pas le scanner en QR code, mais tu peux le lui ouvrir directement.

    python3 tools/build_offline.py
"""
import base64
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PUBLIC = ROOT / "public"
DIST = ROOT / "dist"
MIME = {
    ".webp": "image/webp", ".png": "image/png", ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg", ".woff2": "font/woff2", ".svg": "image/svg+xml",
}


def data_uri(path: Path) -> str:
    if not path.exists():
        sys.exit(f"Fichier introuvable : {path}")
    return f"data:{MIME[path.suffix.lower()]};base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def main():
    html = (PUBLIC / "index.html").read_text(encoding="utf-8")
    css = (PUBLIC / "css" / "style.css").read_text(encoding="utf-8")
    js = (PUBLIC / "js" / "main.js").read_text(encoding="utf-8")

    css = re.sub(r'url\("\.\./fonts/([^"]+)"\)', lambda m: f'url("{data_uri(PUBLIC / "fonts" / m.group(1))}")', css)
    js = js.replace("</script", "<\\/script")

    html = re.sub(r'\s*<link rel="preload"[^>]*>', "", html)
    html = html.replace('<link rel="stylesheet" href="css/style.css">', "<style>\n" + css + "\n</style>")
    html = html.replace('<script src="js/main.js"></script>', "<script>\n" + js + "\n</script>")
    html = re.sub(r'(<img[^>]*\ssrc=")(images/[^"]+)(")', lambda m: m.group(1) + data_uri(PUBLIC / m.group(2)) + m.group(3), html)

    if 'src="images/' in html or 'href="css/' in html or 'src="js/' in html:
        sys.exit("Une ressource n'a pas pu être intégrée : vérifie index.html")

    DIST.mkdir(exist_ok=True)
    out = DIST / "jessie-offline.html"
    out.write_text(html, encoding="utf-8")
    print(f"{out.relative_to(ROOT)} : {out.stat().st_size / 1024 / 1024:.2f} Mo")


if __name__ == "__main__":
    main()
