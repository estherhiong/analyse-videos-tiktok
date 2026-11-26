"""Analyse complète : crée les graphiques et le rapport RAPPORT.md.

Lancement, depuis la racine du projet :
    python analyse.py
"""

from pathlib import Path

from src.donnees import charger_audience, charger_videos
from src.graphiques import (
    graphique_age,
    graphique_qualite,
    graphique_trafic,
    graphique_vues,
)

RACINE = Path(__file__).resolve().parent
SEUIL_FIABLE = 10  # en dessous, on parle de pistes, pas de conclusions


def nombre(n):
    return f"{n:,.0f}".replace(",", " ")


def meilleure(df, colonne):
    ligne = df.loc[df[colonne].idxmax()]
    return ligne["titre_provisoire"], ligne[colonne]


def tableau(df):
    """Tableau récapitulatif en Markdown, trié par vues."""
    lignes = [
        "| Vidéo | Format | Durée | Publiée | Vues | Engagement | Abonnés / 1 000 vues | Rétention |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for _, l in df.sort_values("vues", ascending=False).iterrows():
        lignes.append(
            f"| {l['titre_provisoire']} | {l['format']} | {l['duree_s']:.0f} s "
            f"| {l['jour']} {l['heure_publication']} | {nombre(l['vues'])} "
            f"| {l['engagement_pct']:.1f} % | {l['followers_pour_1000']:.1f} "
            f"| {l['taux_fidelisation_moyen_pct']:.0f} % |"
        )
    return "\n".join(lignes)


def observations(df):
    """Constats calculés automatiquement à partir des données."""
    obs = []
    titre, vues = meilleure(df, "vues")
    obs.append(f"Plus de vues : **{titre}** ({nombre(vues)}).")
    titre, v = meilleure(df, "followers_pour_1000")
    obs.append(f"Meilleure conversion en abonnés : **{titre}** ({v:.1f} pour 1 000 vues).")
    titre, v = meilleure(df, "engagement_pct")
    obs.append(f"Meilleur engagement : **{titre}** ({v:.1f} %).")
    titre, v = meilleure(df, "taux_fidelisation_moyen_pct")
    obs.append(f"Meilleure rétention : **{titre}** ({v:.0f} % de la vidéo regardée en moyenne).")

    decrochage = df["decrochage_principal_s"].dropna()
    if len(decrochage):
        obs.append(
            f"Moment où la plupart des gens décrochent : {decrochage.median():.0f} s "
            f"en médiane (sur {len(decrochage)} vidéos où TikTok l'indique). "
            "Les premières secondes sont décisives."
        )

    # Lien entre la part de trafic « Pour toi » et les vues
    if len(df) >= 3:
        corr = df["trafic_pour_toi_pct"].corr(df["vues"], method="spearman")
        if corr >= 0.5:
            sens = "plus une vidéo est poussée sur « Pour toi », plus elle fait de vues"
        elif corr <= -0.5:
            sens = "étonnamment, les vidéos les plus poussées sur « Pour toi » font moins de vues"
        else:
            sens = "pas de lien net entre la part « Pour toi » et les vues"
        obs.append(
            f"Trafic : {sens} (corrélation de rang : {corr:.2f}, "
            "entre -1 et 1, où 1 = lien parfait)."
        )

    par_format = (df.groupby("format")["vues"].agg(["count", "mean"])
                  .sort_values("mean", ascending=False))
    details = ", ".join(
        f"{fmt} ({nombre(r['mean'])} vues en moyenne sur {r['count']:.0f} vidéo(s))"
        for fmt, r in par_format.iterrows()
    )
    obs.append(f"Par format : {details}.")
    return obs


def main():
    df = charger_videos()
    audience = charger_audience()

    figures = [
        graphique_vues(df),
        graphique_qualite(df),
        graphique_trafic(df),
        graphique_age(df, audience),
    ]

    avertissement = ""
    if len(df) < SEUIL_FIABLE:
        avertissement = (
            f"> ⚠️ Analyse basée sur **{len(df)} vidéos** seulement : ce sont des pistes "
            f"à tester, pas des conclusions. Elle deviendra plus fiable à partir "
            f"d'environ {SEUIL_FIABLE} vidéos.\n"
        )

    contenu = [
        "# Rapport d'analyse TikTok",
        "",
        "_Généré automatiquement par `python analyse.py`._",
        "",
        avertissement,
        "## Récapitulatif",
        "",
        tableau(df),
        "",
        "## Constats",
        "",
        *[f"- {o}" for o in observations(df)],
        "",
        "## Graphiques",
        "",
    ]
    for chemin in figures:
        contenu.append(f"![{chemin.stem}](figures/{chemin.name})")
        contenu.append("")

    (RACINE / "RAPPORT.md").write_text("\n".join(contenu), encoding="utf-8")
    print(f"Rapport créé : RAPPORT.md ({len(df)} vidéos, {len(figures)} graphiques)")


if __name__ == "__main__":
    main()
