"""Ajouter une nouvelle vidéo aux données, en répondant à des questions.

Lancement, depuis la racine du projet :
    python -m src.ajouter_video

Ouvre l'écran « Analyse vidéo » de ta vidéo dans TikTok et recopie les chiffres.
Laisse vide (touche Entrée) quand une info n'est pas affichée.
"""

import csv

from src.donnees import FICHIER_AUDIENCE, FICHIER_VIDEOS

# (colonne du CSV, question posée, type attendu)
QUESTIONS = [
    ("titre_provisoire", "Titre court de la vidéo", str),
    ("format", "Format (challenge, cuisine, soin / produits, storytime, tuto...)", str),
    ("nb_personnes", "Nombre de personnes à l'écran", int),
    ("date_publication", "Date de publication (AAAA-MM-JJ)", str),
    ("heure_publication", "Heure de publication (HH:MM)", str),
    ("duree_s", "Durée en secondes (ex : 93.08)", float),
    ("vues", "Vues de la vidéo (nombre exact, ex : 15700)", int),
    ("likes", "Likes", int),
    ("commentaires", "Commentaires", int),
    ("partages", "Partages", int),
    ("enregistrements", "Enregistrements (favoris)", int),
    ("temps_lecture_total_h", "Temps de lecture total en heures (ex : 186 h 54 m -> 186.9)", float),
    ("temps_visionnage_moyen_s", "Temps de visionnage moyen en secondes", float),
    ("taux_vue_complete_pct", "« A regardé toute la vidéo » en %", float),
    ("taux_fidelisation_moyen_pct", "« En moyenne, les spectateurs ont regardé X % » (vide si absent)", float),
    ("nouveaux_followers", "Nouveaux followers", int),
    ("total_spectateurs", "Total des spectateurs", int),
    ("nouveaux_spectateurs_pct", "Nouveaux spectateurs en %", float),
    ("non_followers_pct", "Non followers en %", float),
    ("trafic_pour_toi_pct", "Trafic « Pour toi » en %", float),
    ("trafic_profil_pct", "Trafic « Profil personnel » en %", float),
    ("trafic_recherche_pct", "Trafic « Recherche » en %", float),
    ("trafic_abonnements_pct", "Trafic « Abonnements » en %", float),
    ("trafic_autre_pct", "Trafic « Autre » en %", float),
    ("decrochage_principal_s", "Seconde où la plupart des gens arrêtent (ex : 1)", float),
    ("pic_likes_s", "Seconde où il y a le plus de likes", float),
]

TRANCHES_AGE = ["18-24", "25-34", "35-44", "45-54", "55+"]


def demander(question, type_attendu):
    """Pose une question jusqu'à obtenir une réponse valide (ou vide)."""
    while True:
        reponse = input(f"{question} : ").strip().replace(",", ".")
        if reponse == "" or type_attendu is str:
            return reponse
        try:
            valeur = type_attendu(float(reponse))
            return valeur
        except ValueError:
            print("  -> Je n'ai pas compris, tape juste un nombre.")


def prochain_id():
    """Trouve le prochain identifiant libre (video6, video7...)."""
    with open(FICHIER_VIDEOS, encoding="utf-8") as f:
        ids = [ligne["video_id"] for ligne in csv.DictReader(f)]
    numeros = [int(i.replace("video", "")) for i in ids if i.startswith("video")]
    return f"video{max(numeros, default=0) + 1}"


def main():
    video_id = prochain_id()
    print(f"\nNouvelle vidéo : {video_id}\n")

    ligne = {"video_id": video_id}
    for colonne, question, type_attendu in QUESTIONS:
        ligne[colonne] = demander(question, type_attendu)

    with open(FICHIER_VIDEOS, encoding="utf-8") as f:
        colonnes = next(csv.reader(f))
    with open(FICHIER_VIDEOS, "a", newline="", encoding="utf-8") as f:
        csv.DictWriter(f, fieldnames=colonnes).writerow(ligne)
    print(f"\n{video_id} ajoutée à {FICHIER_VIDEOS.name}.")

    if input("\nAjouter aussi l'audience (sexe, âge, pays) ? (o/n) : ").lower().startswith("o"):
        lignes = []
        for sexe in ["Femme", "Homme", "Autre"]:
            lignes.append(("sexe", sexe, demander(f"{sexe} en %", float)))
        for tranche in TRANCHES_AGE:
            lignes.append(("age", tranche, demander(f"Âge {tranche} en %", float)))
        print("Pays : tape le nom puis le %. Laisse le nom vide pour finir.")
        while (pays := input("  Pays : ").strip()):
            lignes.append(("pays", pays, demander(f"  {pays} en %", float)))

        with open(FICHIER_AUDIENCE, "a", newline="", encoding="utf-8") as f:
            ecrivain = csv.writer(f)
            for dimension, categorie, pct in lignes:
                if pct != "":
                    ecrivain.writerow([video_id, dimension, categorie, pct])
        print(f"Audience ajoutée à {FICHIER_AUDIENCE.name}.")

    print("\nRelance l'analyse avec : python analyse.py")


if __name__ == "__main__":
    main()
