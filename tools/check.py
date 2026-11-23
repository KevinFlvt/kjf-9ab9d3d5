#!/usr/bin/env python3
"""Contrôle avant mise en ligne.

    python3 tools/check.py            affiche le bilan
    python3 tools/check.py --strict   échoue (code 1) s'il reste des textes ou photos provisoires

Vérifie : textes à compléter (data-todo), photos provisoires, fichiers manquants,
poids des images et de la page, protections « non référencé ».
"""
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PUBLIC = ROOT / "public"
REGISTRY = Path(__file__).resolve().parent / "placeholders.json"
MAX_IMAGE_KB = 250
MAX_TOTAL_MB = 3.0

try:
    from PIL import Image
except ImportError:  # Pillow est facultatif ici
    Image = None


def main():
    strict = "--strict" in sys.argv
    html_path = PUBLIC / "index.html"
    html = html_path.read_text(encoding="utf-8")
    registry = json.loads(REGISTRY.read_text()) if REGISTRY.exists() else {}

    errors, todos = [], []

    # 1. Textes à compléter
    texts = []
    for n, line in enumerate(html.splitlines(), 1):
        for m in re.finditer(r'data-todo="([^"]*)"', line):
            texts.append((n, m.group(1)))
    print(f"Textes à compléter : {len(texts)}")
    for n, hint in texts:
        print(f"   ligne {n:>3} : {hint}")
    if texts:
        todos.append("textes")

    # Texte de remplissage resté dans la page sans balise data-todo (par exemple si la balise
    # a été retirée trop tôt) : on ne veut surtout pas l'envoyer à Jessie.
    filler = re.compile(r"lorem|ipsum|consectetur|adipiscing|eiusmod|incididunt|nostrud|exercitation|irure", re.I)
    stray = [
        (n, re.sub(r"<[^>]+>", "", line).strip()[:60])
        for n, line in enumerate(html.splitlines(), 1)
        if filler.search(line) and "data-todo" not in line and not line.lstrip().startswith("<!--")
    ]
    if stray:
        print(f"\nTexte de remplissage sans data-todo : {len(stray)}")
        for n, snippet in stray:
            print(f"   ligne {n:>3} : {snippet}")
        errors.append("texte de remplissage (lorem ipsum) encore présent")

    # 2. Photos
    srcs = re.findall(r'<img[^>]+src="([^"]+)"', html)
    placeholders, missing, heavy, odd = [], [], [], []
    for src in srcs:
        path = PUBLIC / src
        if not path.exists():
            missing.append(src)
            continue
        if registry.get(path.name) == hashlib.sha256(path.read_bytes()).hexdigest():
            placeholders.append(path.name)
        kb = path.stat().st_size / 1024
        if kb > MAX_IMAGE_KB:
            heavy.append(f"{path.name} ({kb:.0f} Ko)")
        if Image is not None:
            with Image.open(path) as im:
                w, h = im.size
            if abs(w / h - 0.8) > 0.02 or w < 600:
                odd.append(f"{path.name} ({w}x{h})")
    print(f"\nPhotos : {len(srcs)} emplacements, {len(placeholders)} encore provisoires")
    for name in placeholders:
        print(f"   provisoire : {name}")
    if placeholders:
        todos.append("photos")
    for name in missing:
        errors.append(f"photo introuvable : {name}")
    for item in heavy:
        print(f"   trop lourde (> {MAX_IMAGE_KB} Ko) : {item}")
    for item in odd:
        print(f"   format inattendu (attendu 4:5, au moins 600 px de large) : {item}")

    # 3. Poids total
    total = sum(p.stat().st_size for p in PUBLIC.rglob("*") if p.is_file())
    print(f"\nPoids total du site : {total / 1024 / 1024:.2f} Mo")
    if total / 1024 / 1024 > MAX_TOTAL_MB:
        print(f"   attention : au-dessus de {MAX_TOTAL_MB} Mo, lent sur un réseau de bateau")

    # 4. Non référencé
    robots = PUBLIC / "robots.txt"
    headers = PUBLIC / "_headers"
    checks = [
        ("balise noindex dans la page", 'name="robots"' in html and "noindex" in html),
        ("robots.txt interdit l'indexation", robots.exists() and "Disallow: /" in robots.read_text()),
        ("en-tête X-Robots-Tag (_headers)", headers.exists() and "X-Robots-Tag" in headers.read_text()),
    ]
    print("\nProtection « non référencé »")
    for label, ok in checks:
        print(f"   {'OK     ' if ok else 'MANQUE '} {label}")
        if not ok:
            errors.append(label)

    # Bilan
    print()
    for e in errors:
        print(f"ERREUR : {e}")
    if todos:
        print("À faire avant le jour J : " + " et ".join(todos) + " à finaliser.")
    if not errors and not todos:
        print("Tout est prêt.")
    sys.exit(1 if errors or (strict and todos) else 0)


if __name__ == "__main__":
    main()
