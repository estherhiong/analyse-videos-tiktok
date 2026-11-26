"""Chargement des données et calcul des indicateurs.

Les chiffres bruts viennent des écrans « Analyse vidéo » de TikTok.
Ce module les lit et ajoute des indicateurs qui permettent de comparer
des vidéos qui n'ont pas le même nombre de vues.
"""

from pathlib import Path

import pandas as pd

DOSSIER_DATA = Path(__file__).resolve().parent.parent / "data"
FICHIER_VIDEOS = DOSSIER_DATA / "videos.csv"
FICHIER_AUDIENCE = DOSSIER_DATA / "audience.csv"

JOURS_FR = {
    0: "lundi", 1: "mardi", 2: "mercredi", 3: "jeudi",
    4: "vendredi", 5: "samedi", 6: "dimanche",
}


def charger_videos(chemin=FICHIER_VIDEOS):
    """Lit videos.csv et ajoute les indicateurs calculés."""
    df = pd.read_csv(chemin, parse_dates=["date_publication"])
    return ajouter_indicateurs(df)


def charger_audience(chemin=FICHIER_AUDIENCE):
    """Lit audience.csv (format long : une ligne par video / dimension / catégorie)."""
    return pd.read_csv(chemin)


def ajouter_indicateurs(df):
    """Ajoute des colonnes calculées. Tous les taux sont en pourcentage."""
    df = df.copy()

    # Quand et comment
    df["jour"] = df["date_publication"].dt.dayofweek.map(JOURS_FR)
    df["heure"] = pd.to_datetime(df["heure_publication"], format="%H:%M").dt.hour

    # Engagement : la part des vues qui se transforment en action
    interactions = (
        df["likes"] + df["commentaires"] + df["partages"] + df["enregistrements"]
    )
    df["engagement_pct"] = (interactions / df["vues"] * 100).round(1)
    df["likes_pct"] = (df["likes"] / df["vues"] * 100).round(1)
    df["partages_pour_1000"] = (df["partages"] / df["vues"] * 1000).round(1)

    # Conversion : combien d'abonnés gagnés pour 1 000 vues
    df["followers_pour_1000"] = (df["nouveaux_followers"] / df["vues"] * 1000).round(1)

    # Rétention : si TikTok ne l'a pas affichée, on la recalcule
    # (temps moyen regardé ÷ durée de la vidéo)
    calcul = (df["temps_visionnage_moyen_s"] / df["duree_s"] * 100).round(0)
    df["taux_fidelisation_moyen_pct"] = df["taux_fidelisation_moyen_pct"].fillna(calcul)

    # Portée hors communauté : la part des vues qui vient de la page « Pour toi »
    df["portee_pour_toi"] = (df["vues"] * df["trafic_pour_toi_pct"] / 100).round(0)

    return df
