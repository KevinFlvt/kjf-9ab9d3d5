# Pour Bibiche

Site d'une page, pensé pour un téléphone Android, qui raconte votre histoire en environ deux minutes
et se termine par la demande en mariage. Un **fil rouge** se tisse au fil du défilement, de 2015 jusqu'à
la bague. Aucun serveur, aucune base de données, aucune dépendance externe : du HTML, du CSS et un
peu de JavaScript.

```
public/            ce qui est mis en ligne
  index.html       tous les textes et les emplacements de photos
  css/style.css    l'apparence
  js/main.js       le fil rouge, le « Non » qui s'échappe, les confettis
  images/          les 12 photos (provisoires pour l'instant)
  fonts/           polices hébergées avec le site
  robots.txt, _headers   consignes « ne pas référencer »
tools/             outils pour toi, non publiés
dist/              fichiers générés (QR code, version hors ligne), non versionnés
```

## 1. Voir le site

```bash
cd public && python3 -m http.server 8000
```

Ouvre <http://localhost:8000>, idéalement avec l'outil de simulation mobile des DevTools (Chrome, F12).
Ajoute **`?dev`** à l'adresse (`http://localhost:8000/?dev`) pour surligner en jaune les textes à compléter
et sauter l'écran d'accueil.

## 2. Compléter le contenu

**Textes.** Les passages en lorem ipsum portent un attribut `data-todo="..."` dans `public/index.html`, avec une
consigne de ce qu'il faut y mettre. `python3 tools/check.py` les liste avec leur numéro de ligne.
Les phrases déjà écrites sont des propositions : modifie-les librement. Si tu retires une balise `data-todo`
trop tôt, `check.py` repère quand même le lorem ipsum resté dans la page.

**Photos.** Chaque emplacement a un nom explicite. Remplace le fichier en gardant son nom :

| N° | Fichier | À mettre |
|----|---------|----------|
| 01 | `01-seconde-2015-classe.webp` | vous deux en seconde, ou une photo de classe |
| 02 | `02-amis-2017-fou-rire.webp` | un fou rire ou une sortie entre amis |
| 03 | `03-decembre-2019-premiers-instants-couple.webp` | vos premiers moments en couple |
| 04 à 09 | `04-2020-…` à `09-2023-…` | six souvenirs de 2020 à 2023 (la galerie qui se fait glisser) |
| 10 | `10-2024-toulouse-cartons-emmenagement.webp` | l'emménagement |
| 11 | `11-2024-toulouse-premiere-soiree-chez-nous.webp` | la première soirée chez vous |
| 12 | `12-jessie-portrait.webp` | un beau portrait d'elle |

Si une photo n'est pas de la bonne période, renomme le fichier **et** son `src` dans `index.html`.
Pense aussi à adapter le texte `alt` et la légende (`figcaption`).

Pour préparer une vraie photo (redressement, recadrage portrait 4:5, compression WebP) :

```bash
pip install -r tools/requirements.txt
python3 tools/prepare_photo.py ~/Photos/IMG_1234.jpg 04
python3 tools/prepare_photo.py ~/Photos/IMG_1234.jpg 04 --center 0.5,0.3   # garder plutôt le haut (visages)
```

Le script **supprime les métadonnées** de la photo (position GPS, date, modèle de téléphone), ce qui
compte puisque le site sera accessible par une adresse web. Garde les originaux hors du dépôt (le dossier `originals/` est ignoré par git).

**Suite de l'histoire.** Le dernier écran (`#finale`) contient un commentaire « LA SUITE DE L'HISTOIRE » :
c'est là qu'il faut ajouter de nouveaux écrans.

## 3. Vérifier

```bash
python3 tools/check.py          # bilan : textes à compléter, photos encore provisoires, poids, protections
python3 tools/check.py --strict # idem, mais échoue s'il reste du provisoire (utile avant la mise en ligne)
```

## 4. Mettre en ligne (gratuit, non référencé)

GitHub Pages, avec un compte gratuit, ne fonctionne que pour les dépôts **publics**
([offres GitHub](https://docs.github.com/en/get-started/learning-about-github/githubs-plans)) : tes photos seraient
lisibles par tous. La solution proposée est **Cloudflare Pages** : son offre gratuite
([limites](https://developers.cloudflare.com/pages/platform/limits) : 500 déploiements par mois, 20 000 fichiers,
25 Mo par fichier) est très largement suffisante pour un site de 2 Mo. Deux façons de l'utiliser :

### Option A : avec un dépôt GitHub privé

La documentation indique que les dépôts privés et publics sont acceptés
([Git integration](https://developers.cloudflare.com/pages/get-started/git-integration/)).

1. Crée un dépôt GitHub **privé** et pousse le projet :
   ```bash
   git init && git add . && git commit -m "Site pour Jessie"
   git branch -M main && git remote add origin git@github.com:TON-COMPTE/TON-DEPOT.git && git push -u origin main
   ```
2. Dans le tableau de bord Cloudflare : *Workers & Pages* → *Create application* → *Pages* → *Connect to Git*,
   choisis le dépôt, puis :
   - **Production branch** : `main`
   - **Build command** : laisse vide (si le champ est obligatoire : `exit 0`)
   - **Build output directory** : `public`
3. Nomme le projet avec un suffixe aléatoire pour que l'adresse ne soit pas devinable :
   ```bash
   python3 -c "import secrets; print('souvenirs-' + secrets.token_hex(4))"
   ```
   L'adresse sera de la forme `https://souvenirs-1a2b3c4d.pages.dev`.

### Option B : sans GitHub, par glisser-déposer

Cloudflare accepte aussi l'envoi direct d'un dossier ou d'un zip
([Direct Upload](https://developers.cloudflare.com/pages/get-started/direct-upload/)) : le code et les photos ne
passent alors par aucun dépôt.

1. Dans le tableau de bord : *Workers & Pages* → *Create application* → *Get started* → *Drag and drop your files*.
2. Donne un nom au projet (avec le suffixe aléatoire de l'étape 3 ci-dessus), glisse le dossier `public`
   (ou un zip de son contenu), puis lance le déploiement.
3. En ligne de commande, le même envoi se fait avec `npx wrangler pages project create` puis
   `npx wrangler pages deploy public` (voir la documentation pour les options).

Contrepartie : à chaque modification, tu renvoies le dossier, et selon la documentation un projet créé par envoi
direct ne peut pas passer ensuite à l'intégration Git.

L'interface de Cloudflare évolue : si un libellé a changé, suis la documentation à jour.

**Ce que « privé » veut dire ici.** La page n'est pas indexée (`noindex` dans la page, `robots.txt`, en-tête
`X-Robots-Tag`), ne contient aucun outil de statistiques et n'envoie pas de référent. Mais **toute personne qui a le lien
peut l'ouvrir** : ce n'est pas un contrôle d'accès. Évite les photos très intimes et ne partage pas l'adresse.

## 5. Version de secours hors ligne

```bash
python3 tools/build_offline.py    # produit dist/jessie-offline.html (un seul fichier, ~2 Mo avec les vraies photos)
```

Garde ce fichier sur ton téléphone. Si le réseau du bateau est mauvais, tu l'ouvres directement
(elle ne pourra pas scanner le QR code, mais tu peux lui tendre ton téléphone). Pense à le régénérer après
chaque modification.

## 6. QR code

À faire **en dernier**, avec l'adresse définitive :

```bash
python3 tools/make_qr.py https://souvenirs-1a2b3c4d.pages.dev/
```

Il écrit `dist/qr-jessie.svg` (impression) et `dist/qr-jessie.png` (écran). Teste-le avec l'appareil photo d'un
téléphone Android avant de l'imprimer. Une adresse courte donne un QR code plus simple à scanner.

## 7. Calendrier

| Quand | Quoi |
|-------|------|
| Avant le 6 décembre | textes et photos finalisés, `check.py --strict` sans erreur, site en ligne |
| Avant le départ | test sur le téléphone de Jessie (ou le même modèle), en 4G puis en wifi faible, en vérifiant que « C'est parti » réagit et que les 12 photos s'affichent ; QR code imprimé ou prêt à l'écran ; version hors ligne sur ton téléphone |
| Sur le bateau (13 au 20 décembre) | vérifier le réseau avant le 14 ; charger la page à l'avance sur ton téléphone si besoin ; la demande le 14/12 |

## Fonctionnement du « Non »

Le bouton fuit à chaque appui vers une autre zone de l'écran (jamais sur « Oui »), avec des messages de plus en plus
francs, jusqu'à « Option indisponible 😌 ». « Oui » déclenche les confettis, la vibration du téléphone, le passage au
thème de nuit, puis l'écran final. Le texte des messages est dans `js/main.js` (tableau `lines`).
