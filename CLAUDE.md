# Get Fit — contexte pour Claude Code

App personnelle de suivi d'entraînement **gamifiée** : les vraies données d'une montre Garmin (Venu 3) font progresser un héros grec et son village. Tout le texte de l'app est en **français (Québec)**.

Lis `docs/decisions-design.md` avant toute modification de règle de jeu, et `docs/etude-progression-engagement.md` pour le pourquoi.

**Design :** l'app a deux modes, **Suivi** (vraies données, interface moderne) et **Aventure** (jeu en pixel art), avec un sélecteur en haut. Pour tout écran du Suivi, suis `docs/guide-style-suivi.md` (direction B « Accents pixel ») et utilise les icônes de `app/assets/ui/`.

## Principe central (à ne jamais casser)
- **Deux vitesses** : le *héros* (XP, niveau, butin) récompense l'**effort** chaque jour ; le *village* (bâtiments) reflète les **résultats réels**, lentement.
- Chaque bâtiment affiche la **vraie métrique** à côté de son niveau (ex. « Stade niv. 5 — FC au repos 63 bpm, −5 »).
- **Jamais de pénalité directe.** On retire des bonus, on n'enlève pas d'XP.
- L'or **ne peut jamais** acheter d'énergie ni de niveaux de bâtiment : ceux-là viennent seulement de la vraie vie.

## Règles chiffrées (référence : `app/index.html`, fonction `compute()`)
- XP séance = METs × minutes × 0,42 (saisie manuelle × 0,75). Muscu 5 METs, course 9, hockey 8 (Compendium 2024).
- Coût du niveau n du héros = 300 × n^0,75.
- Bonus de repos : +40 XP par jour sans séance, plafond 120, consommé jusqu'à 50 % de la séance suivante.
- État du jour (nuit précédente) : score ≥ 80 Reposé (XP ×1,25), < 60 Fatigué (énergie −10).
- Bâtiments : montée quand la métrique cible dépasse le niveau, au plus 1 niveau / 14 j (4 j sous le record) et seulement si actif dans les 7 derniers jours. Baisse : −1 par 14 j d'inactivité de l'activité liée, plancher = moitié du record.
- Énergie : +40 par séance montre, +30 par saisie, plafond 100 + 20 × niveau du Stade. Une quête coûte 20.
- Saisies manuelles : max 2 / semaine.

## Économie (codée dans `app/index.html` ; chiffres provisoires, pas encore simulés)
- Équipement porté : arme, bouclier, casque, armure, amulette → attaque, défense, PV (× 1 / 1,6 / 2,5 / 4 / 6 selon la rareté, +10 % par amélioration). Bonus de victoire = (attaque + défense + PV/5) × 0,2 %, total plafonné à 95 %.
- Raretés : Commun, Rare, Ultra-rare, Mythique, Légendaire. Fusion de 3 objets identiques (même nom, même rareté, non portés) → rareté supérieure, coût 50 × 2^rareté (Commun = 0).
- Amélioration +1 à +10 à la Forge, **plafonnée au niveau réel de la Forge**, coût 25 × (n visé) × (rareté + 1).
- Vente : 8 / 25 / 80 / 250 / 800 or, +5 par amélioration. Décorations du village (cosmétique seulement) : 150 / 300 / 500.
- Or passif : +3 par 1000 pas (max 12 000 pas), crédité à la fin de la journée.
- Butin seulement après une vraie séance : un objet possible par séance des 7 derniers jours.

## Structure
- `app/` : la PWA (HTML/CSS/JS sans framework pour l'instant). `index.html` = prototype jouable avec données Garmin fictives.
- `app/assets/` : pixel art (sprites, scènes, icônes). Facteur d'agrandissement ×2 à ×6, toujours `image-rendering: pixelated`.
- `app/assets/scenes/saga_base.png` + `saga_nodes.json` : carte d'aventure verticale sans les étapes, et coordonnées des 20 étapes (pixels de base, ×2 à l'affichage) pour les dessiner dynamiquement.
- `tools/pixel/` : générateurs Python (Pillow) de tout le pixel art. `cd tools/pixel && mkdir -p out && python3 anim.py && python3 saga.py`.
- `tools/simulation/` : simulation de 26 semaines pour équilibrer les courbes.
- `worker/` : Cloudflare Worker qui ira chercher les données Garmin (amorce, à compléter quand la montre et la clé API sont disponibles).

## Prochaines étapes
1. Brancher le Worker sur l'API personnelle Garmin, puis remplacer les données fictives.
2. Équilibrer l'économie par simulation.

## Conventions
- Travailler directement sur `main` : chaque modification est poussée et publiée sur GitHub Pages.
- `app/sw.js` est en « réseau d'abord » ; ajouter les nouveaux assets à sa liste pour le mode hors ligne.
- Pas de secrets dans le dépôt : la clé Garmin vit dans les secrets du Worker (`wrangler secret put`).
- Le style visuel : vase grec à figures noires — terre cuite #c4623a, noir #1b1410, bleu égéen #1f6fb2 ; polices Cinzel (titres) et Figtree (texte).
