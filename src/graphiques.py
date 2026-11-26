"""Graphiques de l'analyse (images PNG enregistrées dans figures/)."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # pas besoin de fenêtre, on enregistre des images
import matplotlib.pyplot as plt
from matplotlib import font_manager

DOSSIER_FIGURES = Path(__file__).resolve().parent.parent / "figures"

# Palette (couleurs testées pour rester lisibles par les daltoniens)
BLEU = "#257de0"
ORANGE = "#f47230"
GRIS = "#c4c4c4"
TEXTE = "#191919"
TEXTE_2 = "#666666"
GRILLE = "#e6e6e6"
# Dégradé d'un seul bleu, du clair au foncé, pour les tranches d'âge
BLEUS = ["#cfe2f9", "#9cc3f1", "#5f9ee8", "#257de0", "#1a559a"]


def _style():
    """Style commun : fond blanc, grille discrète, police Inter si installée."""
    polices = {f.name for f in font_manager.fontManager.ttflist}
    plt.rcParams.update({
        "font.family": "Inter" if "Inter" in polices else "DejaVu Sans",
        "font.size": 10,
        "text.color": TEXTE,
        "axes.labelcolor": TEXTE_2,
        "axes.edgecolor": GRILLE,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.spines.left": False,
        "xtick.color": TEXTE_2,
        "ytick.color": TEXTE,
        "ytick.left": False,
        "axes.titleweight": "bold",
        "axes.titlesize": 11,
        "axes.titlelocation": "left",
        "figure.dpi": 150,
    })


def _etiquette(ligne):
    titre = ligne["titre_provisoire"].replace(" (à confirmer)", "")
    return f"{titre}"


def _enregistrer(fig, nom):
    DOSSIER_FIGURES.mkdir(exist_ok=True)
    chemin = DOSSIER_FIGURES / nom
    fig.savefig(chemin, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return chemin


def _barres(ax, df, colonne, couleur, format_valeur, titre):
    """Barres horizontales fines avec la valeur écrite au bout."""
    y = range(len(df))
    ax.barh(y, df[colonne], color=couleur, height=0.55)
    ax.set_yticks(list(y), [_etiquette(l) for _, l in df.iterrows()])
    ax.invert_yaxis()
    ax.grid(axis="x", color=GRILLE, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.set_title(titre, pad=10)
    maxi = df[colonne].max()
    ax.set_xlim(0, maxi * 1.22)
    for i, v in enumerate(df[colonne]):
        ax.text(v + maxi * 0.02, i, format_valeur(v), va="center", color=TEXTE, fontsize=9)


def graphique_vues(df):
    """Combien de vues a fait chaque vidéo."""
    _style()
    d = df.sort_values("vues", ascending=False)
    fig, ax = plt.subplots(figsize=(8, 3.2))
    _barres(ax, d, "vues", BLEU, lambda v: f"{v:,.0f}".replace(",", " "), "Vues par vidéo")
    ax.xaxis.set_major_formatter(lambda v, _: f"{v/1000:.0f} k" if v else "0")
    return _enregistrer(fig, "01_vues.png")


def graphique_qualite(df):
    """Trois indicateurs qui ne dépendent pas du nombre de vues, côte à côte."""
    _style()
    d = df.sort_values("vues", ascending=False)
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.4), sharey=True)
    _barres(axes[0], d, "engagement_pct", BLEU, lambda v: f"{v:.1f} %",
            "Engagement\n(likes + com. + partages + enreg.) ÷ vues")
    _barres(axes[1], d, "followers_pour_1000", BLEU, lambda v: f"{v:.1f}",
            "Abonnés gagnés\npour 1 000 vues")
    _barres(axes[2], d, "taux_fidelisation_moyen_pct", BLEU, lambda v: f"{v:.0f} %",
            "Rétention moyenne\n(part de la vidéo regardée)")
    fig.tight_layout(w_pad=2)
    return _enregistrer(fig, "02_qualite.png")


def graphique_trafic(df):
    """D'où viennent les vues : la page Pour toi (nouveau public) ou ton profil."""
    _style()
    d = df.sort_values("vues", ascending=False).reset_index(drop=True)
    pour_toi = d["trafic_pour_toi_pct"]
    profil = d["trafic_profil_pct"]
    autre = 100 - pour_toi - profil
    y = range(len(d))

    fig, ax = plt.subplots(figsize=(8, 3.2))
    # Petit espace blanc entre les segments pour bien les séparer
    kw = dict(height=0.55, edgecolor="white", linewidth=1.5)
    ax.barh(y, pour_toi, color=BLEU, label="Pour toi", **kw)
    ax.barh(y, profil, left=pour_toi, color=ORANGE, label="Profil personnel", **kw)
    ax.barh(y, autre, left=pour_toi + profil, color=GRIS,
            label="Autre, recherche, abonnements", **kw)
    for i in y:
        ax.text(pour_toi[i] - 2, i, f"{pour_toi[i]:.0f} %", va="center", ha="right",
                color="white", fontsize=9, fontweight="bold")
    ax.set_yticks(list(y), [_etiquette(l) for _, l in d.iterrows()])
    ax.invert_yaxis()
    ax.set_xlim(0, 100)
    ax.xaxis.set_major_formatter(lambda v, _: f"{v:.0f} %")
    ax.set_title("D'où viennent les vues", pad=28)
    ax.legend(ncol=3, frameon=False, loc="lower left", bbox_to_anchor=(0, 1.0),
              fontsize=9, handlelength=1, handleheight=1)
    return _enregistrer(fig, "03_trafic.png")


def graphique_age(df, audience):
    """Répartition des âges du public pour chaque vidéo."""
    _style()
    ordre = df.sort_values("vues", ascending=False)
    ages = (audience[audience["dimension"] == "age"]
            .pivot(index="video_id", columns="categorie", values="pct")
            .reindex(ordre["video_id"]))
    tranches = ["18-24", "25-34", "35-44", "45-54", "55+"]

    fig, ax = plt.subplots(figsize=(8, 3.2))
    gauche = [0] * len(ages)
    y = range(len(ages))
    for tranche, couleur in zip(tranches, BLEUS):
        valeurs = ages[tranche].fillna(0).tolist()
        ax.barh(y, valeurs, left=gauche, color=couleur, label=tranche,
                height=0.55, edgecolor="white", linewidth=1.5)
        gauche = [g + v for g, v in zip(gauche, valeurs)]
    ax.set_yticks(list(y), [_etiquette(l) for _, l in ordre.iterrows()])
    ax.invert_yaxis()
    ax.set_xlim(0, 100)
    ax.xaxis.set_major_formatter(lambda v, _: f"{v:.0f} %")
    ax.set_title("Âge du public", pad=28)
    ax.legend(ncol=5, frameon=False, loc="lower left", bbox_to_anchor=(0, 1.0),
              fontsize=9, handlelength=1, handleheight=1)
    return _enregistrer(fig, "04_age.png")
