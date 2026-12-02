# Guide de style — partie Suivi (direction B « Accents pixel »)

Maquettes de référence : canevas Claude Design « Get Fit — écrans Mon Héros », écrans B · Aujourd'hui, Tendances, Activités, Profil.

## Principe
L'app a deux modes, sélectionnés en haut de l'écran par un sélecteur **Suivi | Aventure**.
- **Suivi** : interface moderne et lisible (vraies données Garmin et saisies). Les chiffres sont toujours nets, jamais en police pixel.
- **Aventure** : le jeu en pixel art (village, carte, combats).
- **Le fil conducteur** : icônes pixel, barres en blocs, cartes « vase grec », et surtout le **pied « alimente »** sur chaque carte de métrique, qui dit ce que la donnée réelle fait dans le jeu.

## Couleurs
| Rôle | Valeur |
|---|---|
| Fond | `#f3e7d6` |
| Carte | `#fffaf2` |
| Encre / contours | `#1b1410` |
| Texte secondaire | `#6b5a48` |
| Accent terre cuite | `#c4623a` |
| Or (niveau, sélecteur Aventure) | `#ffcf3a` |
| Bleu (pas, info) | `#4fb3ff` |
| Rouge (FC) | `#e0452f` |
| Vert (amélioration) | `#2f7a3a` sur `#d5ecd6` |
| Bloc vide | `#e1cfb6` / `#eadbc4` |
| Pointillés de séparation | `#d9c4a0` |

## Typographie (Google Fonts)
- **Cinzel 800** : titres d'écran (26 px) et noms propres.
- **Figtree** 400/600/800 : tout le texte et **tous les chiffres** (24 px, 800, `font-variant-numeric: tabular-nums`).
- **Silkscreen** : seulement les petites étiquettes de jeu (« NIV 9 », « +122 XP », bouton « Aventure »).

## Composants
- **Carte** : `background #fffaf2; border: 2px solid #1b1410; border-radius: 14px; padding: 12px; box-shadow: 3px 3px 0 #1b1410`.
- **Frise de méandres** sous le titre d'écran : `height 8px; background: repeating-linear-gradient(90deg, #c4623a 0 8px, transparent 8px 14px); opacity .6`.
- **Barre en blocs** (remplace toute barre de progression) : N blocs égaux, `gap 3px`, `height 12px`, coins carrés ; pleins = couleur de la métrique, vides = `#e1cfb6`. Séances = 1 bloc par séance visée ; pas = 10 blocs.
- **Histogramme en blocs** (Tendances) : colonnes de 7 blocs empilés.
- **Courbe** : trait de 3 px à angles vifs, points = carrés 8×8 avec contour `#1b1410`.
- **Pied « alimente »** : bordure du haut `1px dashed #d9c4a0`, icône du bâtiment 16 px, texte 11 px `#6b5a48`. Ex. : « Stade niv. 5 », « Temple : bonus XP ×1,25 aujourd'hui », « 5 METs × 58 min → +122 XP ».
- **Badge de source** : « Garmin » (bleu `#1d5fa8`) ou « Saisie » (brun `#8a5a2a`), contour 1,5 px, rayon 6 px.
- **Pastille d'état** : fond clair + contour de la même teinte (ex. Reposé `#d5ecd6` / `#1f5a2a`).
- **Bouton principal** : terre cuite, contour 2 px encre, ombre décalée 3 px, icône pixel à gauche.
- **Sélecteurs** (période, filtres) : boutons contour 2 px, actif = fond encre + texte clair.
- **Barre de navigation du Suivi** : Aujourd'hui, Tendances, Activités, Profil, avec les icônes pixel ; actif en terre cuite.

## Icônes pixel (`app/assets/ui/`)
Images 64×64 (16×16 agrandies ×4), toujours avec `image-rendering: pixelated`, affichées à 16, 20, 22, 24, 28 ou 32 px.
- Métriques : `coeur` (FC), `lune` (sommeil), `pas`, `haltere` (muscu/séances), `flamme` (intensité/cardio), `batterie` (Body Battery/montre), `chrono` (durée/saisie).
- Bâtiments : `forge`, `stade`, `agora`, `temple`.
- Générateur : `tools/pixel/icons_ui.py` (`python3 icons_ui.py` → dossier `ui/`).

## Correspondances métrique → jeu (pied « alimente »)
| Métrique | Bâtiment |
|---|---|
| Sommeil, VFC, Body Battery | Temple (état du jour) |
| FC au repos, minutes en zones 3 à 5 | Stade |
| Régularité muscu | Forge |
| Séances par semaine | Agora (et Forge pour la muscu) |
| Pas | Or passif |
