# Get Fit — Mon Héros

App de suivi d'entraînement où tes vraies données Garmin font progresser un héros de la Grèce antique et son village.

- **Le héros** gagne de l'XP à chaque séance réelle, part en quête sur la carte et collectionne de l'équipement.
- **Le village** est le miroir de ta forme : la Forge suit la régularité de ta muscu, le Stade ta FC au repos, l'Agora ta discipline, le Temple ta récupération de la nuit.

## Lancer le prototype

Aucune installation nécessaire :

```bash
cd app
python3 -m http.server 8000
# puis ouvre http://localhost:8000
```

Le prototype utilise 6 semaines de données Garmin fictives. Le bouton « Avancer d'un jour » simule les journées suivantes.

## Publier sur GitHub Pages

1. Pousse ce dépôt sur GitHub.
2. Dans le dépôt : **Settings → Pages → Source : GitHub Actions**. Le workflow `.github/workflows/pages.yml` publie le dossier `app/` à chaque push sur `main`.
3. Sur ton téléphone, ouvre l'adresse publiée puis « Ajouter à l'écran d'accueil » pour l'installer comme une app.

## Régénérer le pixel art

```bash
pip install pillow
cd tools/pixel && mkdir -p out
python3 anim.py   # sprites, animations, scènes, combat
python3 saga.py   # carte d'aventure + coordonnées des étapes
```

## Documentation

- `docs/decisions-design.md` : toutes les règles du jeu décidées.
- `docs/etude-progression-engagement.md` : la recherche derrière l'équilibre de progression.
- `CLAUDE.md` : résumé pour continuer le développement avec Claude Code.
