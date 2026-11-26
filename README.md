# Analyse de mes vidéos TikTok

Un projet perso pour comprendre **pourquoi certaines de mes vidéos marchent mieux que d'autres**, et comment toucher plus de monde.

Je recopie les statistiques de chaque vidéo (écran « Analyse vidéo » de TikTok) dans un fichier CSV, puis un script Python calcule des indicateurs comparables, trace des graphiques et génère un rapport.

👉 **Résultats : [RAPPORT.md](RAPPORT.md)**

![Vues par vidéo](figures/01_vues.png)

## Les questions du projet

1. Quel type de vidéo plaît le plus : en vues, en engagement, en abonnés gagnés ?
2. Qu'est-ce qui fait qu'une vidéo est poussée par l'algorithme (page « Pour toi ») ?
3. À quel moment les gens arrêtent de regarder, et comment les garder ?
4. Qui regarde mes vidéos (âge, pays) ?
5. Est-ce que la durée, le jour ou l'heure de publication comptent ?

## Premières pistes (5 vidéos, octobre 2026)

> Avec seulement 5 vidéos, ce sont des **hypothèses à tester**, pas des certitudes.

- **Le challenge « cadeaux couleurs » est mon meilleur format.** La partie 1 a fait le plus de vues (20,9 k) et surtout le plus d'abonnés : 245, soit 11,7 pour 1 000 vues, trois fois plus que la vidéo cuisine. Des gens ont même cherché « cadeaux couleurs challenge » pour la retrouver.
- **La partie 2 a fait 3,5 fois moins de vues.** Hypothèses : elle est plus longue (2 min 12 contre 1 min 41), on en regarde une plus petite part (23 % contre 31 %), et elle a été publiée un mardi à 15 h au lieu de vers 17 h 30.
- **La vidéo cuisine retient le mieux parmi les longues**, avec 39 % de la vidéo regardée en moyenne et 15,7 % de spectateurs jusqu'au bout. Mais elle a peu de likes et peu d'abonnés : les gens regardent sans s'attacher au compte.
- **Tout se joue dans la 1re seconde.** Sur toutes les vidéos où TikTok l'indique, la plupart des gens décrochent à 0:01 ou 0:02.
- **Les vidéos hommage et skincare sont restées dans ma communauté.** Elles ont un très bon engagement, mais 23 à 44 % de leurs vues viennent de mon profil, contre moins de 5 % pour les vidéos qui ont percé. L'algorithme ne les a pas montrées à de nouvelles personnes.
- **Mon public** : environ 80 % de femmes, surtout de 25 à 34 ans, en France, avec une part notable en Belgique et dans les DOM. Les vidéos hommage et skincare touchent un public plus jeune (40 à 47 % de 18-24 ans).

Attention : la rétention de la vidéo hommage (45 %) n'est pas comparable aux autres, car elle ne dure que 16 s. Une vidéo courte est mécaniquement plus regardée en proportion.

## Ce que je vais tester

| Test | Pourquoi |
|---|---|
| Une accroche forte dès la 1re seconde (question, résultat montré d'abord, texte à l'écran) | La plupart des gens partent à 0:01 |
| Continuer la série « cadeaux couleurs », en restant autour de 1 min 30 | Meilleur format en vues et en abonnés |
| Publier vers 17 h 30 | Mes deux meilleures vidéos sont sorties à cette heure-là |
| Garder le format cuisine, mais finir par une raison de s'abonner | Bonne rétention, faible conversion |

## Structure du projet

```
├── analyse.py            # lance toute l'analyse -> RAPPORT.md + figures/
├── RAPPORT.md            # rapport généré automatiquement
├── data/
│   ├── videos.csv        # une ligne par vidéo (vues, likes, rétention, trafic...)
│   ├── audience.csv      # sexe / âge / pays par vidéo
│   └── captures/         # captures d'écran (non publiées, voir .gitignore)
├── figures/              # graphiques générés
└── src/
    ├── donnees.py        # chargement + calcul des indicateurs
    ├── graphiques.py     # graphiques
    └── ajouter_video.py  # ajouter une vidéo en répondant à des questions
```

## Utilisation

```bash
# 1. Installer (une seule fois)
pip install -r requirements.txt

# 2. Ajouter une nouvelle vidéo (le script pose les questions)
python -m src.ajouter_video

# 3. Relancer l'analyse
python analyse.py
```

## Les indicateurs

| Indicateur | Calcul | Ce qu'il dit |
|---|---|---|
| Engagement | (likes + commentaires + partages + enregistrements) ÷ vues | Est-ce que la vidéo fait réagir |
| Abonnés pour 1 000 vues | nouveaux followers ÷ vues × 1 000 | Est-ce que la vidéo donne envie de me suivre |
| Rétention moyenne | temps moyen regardé ÷ durée | Est-ce que les gens restent |
| Part « Pour toi » | % du trafic venant de la page Pour toi | Est-ce que l'algorithme pousse la vidéo vers de nouvelles personnes |

## Limites

- Peu de vidéos pour l'instant : les écarts peuvent être dus au hasard.
- Les chiffres sont recopiés à la main depuis des captures d'écran.
- Pour les vidéos 2 et 3, la rétention moyenne a été recalculée (temps moyen ÷ durée), car elle n'apparaissait pas sur les captures.

## Prochaines étapes

- [ ] Ajouter chaque nouvelle vidéo
- [ ] Noter le type d'accroche de chaque vidéo (question, action, texte...)
- [ ] À partir de ~10 vidéos : comparer les formats de façon plus solide
- [ ] Suivre l'évolution des vues dans les 7 premiers jours
