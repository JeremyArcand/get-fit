# Get Fit — Décisions de design (2 décembre 2026)

## Vision
App de **suivi de performance d'abord**, avec une couche ludique qui rend visible un progrès difficile à percevoir sur soi. Données automatiques depuis la montre Garmin (Venu 3 pour commencer, compatibilité avec d'autres modèles plus tard). Plus de log manuel des groupes musculaires.

## Données
- Source : API personnelle Garmin (clé générée dans Garmin Connect, lecture sur demande) → Cloudflare Worker qui interroge Garmin chaque heure → app.
- Plan B : intervals.icu (API simple, synchro Garmin gratuite).
- Développement d'abord avec de fausses données au format de l'API, en attendant la montre.

## Structure du jeu (inspirée de Shakes & Fidget + Clash of Clans + Candy Crush)
Chaîne : **Vraie vie → Bâtiments → Héros → Jeu**

### Deux vitesses découplées
- **Héros** (XP, niveau, butin) : récompense l'**effort**, chaque jour. Rapide.
- **Village** (bâtiments = stats) : reflète les **résultats** réels. Lent, calé sur le corps. Chaque bâtiment affiche le vrai chiffre à côté du niveau.

### Bâtiments (thème grec)
| Bâtiment | Stat | Monte avec | Bonus héros |
|---|---|---|---|
| Forge | Force | Régularité de la musculation (fréquence, minutes, rendement décroissant) | Dégâts ; plafond d'amélioration des objets |
| Stade | Endurance | FC au repos (moy. 28 j), minutes en zones 3 à 5 | Capacité max d'énergie |
| Agora | Discipline | Semaines complètes (objectif adaptatif) | Chance / butin rare |
| Temple | Récupération | État du jour, pas un niveau | Régénération / énergie du jour |

### Temple = état de récupération quotidien
Basé sur la nuit précédente (score de sommeil, VFC, Body Battery) :
- Score 80+ → **Reposé** : énergie pleine, XP ×1,25 sur la séance
- 60 à 79 → **Normal**
- < 60 → **Fatigué** : énergie réduite, pas de bonus (jamais de pénalité directe)

Écran de suivi : graphique des nuits sur 30 jours. Conseil d'une ligne si l'utilisateur s'entraîne fort en étant Fatigué.

### Règles de baisse des bâtiments
- Un bâtiment **monte grâce aux résultats** et **descend seulement par inactivité** de l'activité liée.
- 14 jours sans l'activité → −1 niveau, puis −1 par tranche de 14 jours supplémentaires.
- Plancher : jamais sous la moitié du niveau record.
- Un bâtiment ne peut monter que si l'activité liée a eu lieu dans les 7 derniers jours.
- Pas de mode pause d'examens : le héros arrête de progresser, comme la personne.

### Mémoire musculaire (niveau record)
- Chaque bâtiment garde son niveau record.
- Sous le record, progression ×2. Marque fantôme sur la barre ; bâtiment « en reconstruction ».

### Sports sans montre (ex. hockey)
- Banque d'activités basée sur le **Compendium of Physical Activities 2024** (valeurs MET). Ex. : hockey sur glace 8,0 (général) / 10,0 (compétitif).
- Saisie : sport, durée, niveau.
- **XP = METs × minutes × facteur.** Même formule pour les séances montre. Les saisies manuelles valent ~75 %.
- Nourrit : XP du héros, Agora, protection contre la baisse du bâtiment de sa catégorie (cardio / force / mixte).
- Ne fait pas monter Forge/Stade directement. Le Stade monte quand même via la FC au repos mesurée 24 h/24.
- Max 2 saisies manuelles par semaine, pas plus de 48 h en arrière.

### Économie
- **Équipement porté** : arme, bouclier, casque, armure, amulette → attaque, défense, PV, qui changent les chances de victoire.
- **Raretés** : Commun, Rare, Ultra-rare, Mythique, Légendaire. Obtention volontairement difficile.
- **Fusion** : 3 objets identiques → 1 objet de rareté supérieure (contre de l'or).
- **Amélioration à la Forge** : de +1 à +10 avec de l'or, plafonnée par le niveau réel de la Forge (Forge 3 = objets +3 max).
- **Vente** des objets inutiles contre de l'or.
- **Décorations du village** (statues, colonnes, fontaines) achetées avec de l'or : purement cosmétique.
- L'or ne peut jamais acheter d'énergie ni de niveaux de bâtiments.

### Carte d'aventure (style Candy Crush)
- Carte verticale qui défile, avec zoom, du village (en bas) aux Enfers (en haut). 20 étapes sur un chemin sinueux, un boss toutes les 5 étapes.
- Régions : Village → Forêt d'Arcadie → Grottes du Parnasse → Volcan d'Héphaïstos (Forge 4) → Labyrinthe de Crète (Agora 6) → Mont Olympe (Stade 5) → Les Enfers (tous les bâtiments 8).
- Étape terminée : or avec étoiles. Étape actuelle : bleu + marqueur « Toi ». Verrouillée : grise avec cadenas et ruban du bâtiment requis.

### Direction artistique
- Pixel art détaillé, couleurs vives sur la carte. Palette du vase grec à figures noires pour l'interface : terre cuite #c4623a, noir #1b1410, bleu égéen #1f6fb2. Polices Cinzel + Figtree.
- Le héros change d'apparence avec l'équipement : recrue (niv. 1-4), hoplite (5-14), légendaire (15+).
- Animations : attaque à la lance (5 images), harpie en vol (4 images), piqué et touchée (3 images).

### Autres règles
- Bonus de repos : les jours sans séance accumulent un bonus pour la séance suivante (plafonné).
- Séries hebdomadaires (pas quotidiennes).
- Reset/bilan le lundi (effet « nouveau départ »).
- Butin aléatoire seulement après une vraie séance.
- Nutrition : pas de pénalité (décision antérieure conservée).

## Calibrage (simulation 26 semaines, étudiant actif : 3 muscu + 2 courses + hockey)
- Courbe héros : coût du niveau n = 300 × n^0,75 → niveau ~9 à la semaine 8, ~16 à la semaine 26.
- Bâtiments : ~1 niveau / 2 à 4 semaines les 3 premiers mois, puis / 5 à 8 semaines.
- 3 semaines d'arrêt : −1 niveau par bâtiment, récupéré en ~1 semaine à la reprise.
- Stade : FC au repos simulée 68 → 61 bpm.
- À surveiller : le Stade atteint presque le maximum vers la semaine 22. Il faudra plus de niveaux ou des seuils plus durs en haut de l'échelle.
