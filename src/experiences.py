"""Lance les expériences du hackathon et écrit les CSV dans resultats/.

Usage (depuis la racine du dépôt) :
    python src/experiences.py partie1
    python src/experiences.py partie2
    python src/experiences.py partie3
    python src/experiences.py approfondissement
    python src/experiences.py tout

Protocole commun
----------------
* Graines : 101, 202, 303.  300 tentatives par graine et par réglage.
* Pour chaque (réglage, graine) on crée un NOUVEAU générateur
  ``random.Random(graine)`` : tous les réglages partent donc de la même graine.
* Les 300 tentatives d'une graine s'enchaînent avec ce même générateur.
* CSV brut : une ligne par (instance, cible, réglage, graine).
"""

import argparse
import csv
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from knapsack import (GLOUTON_DENSITE, GLOUTON_VALEUR, UNIFORME, Politique,  # noqa: E402
                      charger_instance, choix_depuis_u, diagnostiquer, evaluer,
                      probabilites, qualites, solveur_budget, softmax_densite,
                      tentative, choisir)
from exact import proba_succes_exacte  # noqa: E402

RACINE = Path(__file__).resolve().parent.parent
INSTANCES = RACINE / "instances"
RESULTATS = RACINE / "resultats"

GRAINES = (101, 202, 303)
TENTATIVES = 300
TEMPERATURES = (0.05, 0.15, 0.30, 0.70, 2.0)
CHAMPS = ["instance", "cible", "politique", "critere", "T", "graine",
          "tentatives", "succes", "taux"]


# --------------------------------------------------------------------------- #
# Outils
# --------------------------------------------------------------------------- #
def inst(nom):
    return charger_instance(INSTANCES / f"{nom}.json")


def ecrire_csv(nom_fichier, champs, lignes):
    RESULTATS.mkdir(exist_ok=True)
    chemin = RESULTATS / nom_fichier
    with open(chemin, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=champs)
        w.writeheader()
        w.writerows(lignes)
    print(f"  -> {chemin.relative_to(RACINE)} ({len(lignes)} lignes)")


def wilson(s, n, z=1.96):
    """Intervalle de confiance de Wilson à 95 % pour une proportion s/n."""
    if n == 0:
        return 0.0, 1.0
    p = s / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, c - h), min(1.0, c + h)


def cible_fraction(optimum, pct):
    """ceil(pct % de l'optimum) en arithmétique entière (pas d'erreur de flottant)."""
    return -((-optimum * pct) // 100)


def mesurer(instance, politique, graines=GRAINES, n_tent=TENTATIVES, cible=None):
    """Une ligne par graine : nombre de succès sur n_tent tentatives."""
    objets, K = instance["objets"], instance["capacite"]
    V = instance["cible"] if cible is None else cible
    scores = politique.scores(objets)
    lignes = []
    for g in graines:
        rng = random.Random(g)
        succes = sum(tentative(objets, K, V, scores, politique.T, rng) is not None
                     for _ in range(n_tent))
        lignes.append({
            "instance": instance["nom"], "cible": V, "politique": politique.nom,
            "critere": politique.critere or "", "T": "" if politique.T is None else politique.T,
            "graine": g, "tentatives": n_tent, "succes": succes,
            "taux": round(succes / n_tent, 6)})
    return lignes


def agreger(lignes, cles=("instance", "cible", "politique")):
    """Somme des succès / tentatives sur les graines, par réglage."""
    groupes = {}
    for l in lignes:
        k = tuple(l[c] for c in cles)
        g = groupes.setdefault(k, {"succes": 0, "tentatives": 0, "T": l["T"]})
        g["succes"] += l["succes"]
        g["tentatives"] += l["tentatives"]
    sortie = []
    for k, g in groupes.items():
        lo, hi = wilson(g["succes"], g["tentatives"])
        ligne = dict(zip(cles, k))
        ligne.update({"T": g["T"], "succes": g["succes"], "tentatives": g["tentatives"],
                      "taux": round(g["succes"] / g["tentatives"], 6),
                      "ic95_bas": round(lo, 6), "ic95_haut": round(hi, 6)})
        sortie.append(ligne)
    return sortie


def exact_pour(instance, politique, cible=None):
    V = instance["cible"] if cible is None else cible
    return proba_succes_exacte(instance["objets"], instance["capacite"],
                               V, politique.scores(instance["objets"]), politique.T)


# --------------------------------------------------------------------------- #
# Partie 1
# --------------------------------------------------------------------------- #
def partie1():
    print("== Partie 1 ==")
    # Question 1 : validation à la main sur cours_3
    c3 = inst("cours_3")
    print("Question 1 (cours_3, K=6, V=10) :")
    for nom, ens in (("{A,B}", [0, 1]), ("{A}", [0]), ("{B,C}", [1, 2])):
        p, v = evaluer(c3["objets"], ens)
        ok, raison = diagnostiquer(c3["objets"], c3["capacite"], c3["cible"], ens)
        print(f"  {nom}: poids={p} valeur={v} -> {'VALIDE' if ok else 'INVALIDE'} ({raison})")
    pe = proba_succes_exacte(c3["objets"], c3["capacite"], c3["cible"], None, None)
    print(f"  Probabilité exacte d'une tentative uniforme : {pe:.6f}")

    # Premier contrôle : 3 graines x 300 tentatives
    lignes = mesurer(c3, UNIFORME)
    ecrire_csv("partie1_cours3.csv", CHAMPS, lignes)
    for l in lignes:
        print(f"  graine {l['graine']}: {l['succes']}/{l['tentatives']} = {l['taux']:.4f}")
    tot = sum(l["succes"] for l in lignes)
    print(f"  total {tot}/{len(lignes) * TENTATIVES} = {tot / (len(lignes) * TENTATIVES):.4f}")

    # Solveur à budget sur cours_3 et impossible_3
    budget = 1000
    out = []
    for nom in ("cours_3", "impossible_3"):
        ins = inst(nom)
        for g in GRAINES:
            rep, temoin, essais = solveur_budget(ins["objets"], ins["capacite"], ins["cible"],
                                                 UNIFORME, budget, random.Random(g))
            if temoin is not None:
                p, v = evaluer(ins["objets"], temoin)
            else:
                p = v = ""
            out.append({"instance": nom, "cible": ins["cible"], "graine": g,
                        "budget": budget, "reponse": rep, "tentatives_utilisees": essais,
                        "temoin": " ".join(ins["noms"][i] for i in temoin) if temoin else "",
                        "poids": p, "valeur": v})
            print(f"  solveur {nom} graine {g}: {rep} en {essais} tentative(s)"
                  + (f", témoin {out[-1]['temoin']}" if temoin else ""))
    ecrire_csv("partie1_solveur.csv",
               ["instance", "cible", "graine", "budget", "reponse",
                "tentatives_utilisees", "temoin", "poids", "valeur"], out)


# --------------------------------------------------------------------------- #
# Partie 2
# --------------------------------------------------------------------------- #
def partie2():
    print("== Partie 2 ==")
    # Question 5 : probabilités à la main sur cours_3, densités BRUTES, T = 0,10
    c3 = inst("cours_3")
    q = qualites(c3["objets"], "densite")
    cand = [0, 1, 2]
    p = probabilites(cand, q, 0.10)
    m = max(q)
    a = [math.exp((x - m) / 0.10) for x in q]
    cumul, lignes5 = 0.0, []
    for i, nom in enumerate(c3["noms"]):
        cumul += p[i]
        lignes5.append({"objet": nom, "densite": round(q[i], 6), "a": round(a[i], 6),
                        "P": round(p[i], 6), "cumul": round(cumul, 6)})
    u = 0.60
    tire = c3["noms"][choix_depuis_u(cand, p, u)]
    print(f"Question 5 : somme P = {sum(p):.6f}, u=0.60 -> {tire}")
    for l in lignes5:
        print("  ", l)
    ecrire_csv("partie2_question5.csv", ["objet", "densite", "a", "P", "cumul"], lignes5)

    # Question 6 : vérification du tirage pondéré sur une liste fixe
    N = 200_000
    rng = random.Random(101)
    compte = {j: 0 for j in cand}
    for _ in range(N):
        compte[choisir(cand, q, 0.10, rng)] += 1
    lig = []
    for i, nom in enumerate(c3["noms"]):
        lig.append({"objet": nom, "tirages": N, "probabilite_attendue": round(p[i], 6),
                    "frequence_observee": round(compte[i] / N, 6),
                    "ecart_absolu": round(abs(compte[i] / N - p[i]), 6)})
        print("  ", lig[-1])
    ecrire_csv("partie2_frequences.csv",
               ["objet", "tirages", "probabilite_attendue", "frequence_observee",
                "ecart_absolu"], lig)

    # Mesures sur qualite_6 (scores normalisés min-max)
    q6 = inst("qualite_6")
    brutes, synth = [], []
    for pol in (UNIFORME, GLOUTON_VALEUR, GLOUTON_DENSITE):
        brutes += mesurer(q6, pol)
        s = agreger([l for l in brutes if l["politique"] == pol.nom])[0]
        s["taux_exact"] = round(exact_pour(q6, pol), 6)
        synth.append(s)
    ecrire_csv("partie2_qualite6.csv", CHAMPS, brutes)
    ecrire_csv("partie2_qualite6_synthese.csv",
               ["instance", "cible", "politique", "T", "succes", "tentatives", "taux",
                "ic95_bas", "ic95_haut", "taux_exact"], synth)
    for s in synth:
        print(f"  qualite_6 {s['politique']}: {s['succes']}/{s['tentatives']} = "
              f"{s['taux']:.4f} (exact {s['taux_exact']:.4f})")


# --------------------------------------------------------------------------- #
# Partie 3
# --------------------------------------------------------------------------- #
def reglages_partie3():
    return [UNIFORME, GLOUTON_DENSITE] + [softmax_densite(T) for T in TEMPERATURES]


def partie3():
    print("== Partie 3 ==")
    c10 = inst("compromis_10")
    brutes, synth = [], []
    for pol in reglages_partie3():
        lignes = mesurer(c10, pol)
        brutes += lignes
        s = agreger(lignes)[0]
        s["taux_exact"] = round(exact_pour(c10, pol), 6)
        synth.append(s)
        print(f"  {pol.nom:16s} {s['succes']:4d}/{s['tentatives']} = {s['taux']:.4f} "
              f"IC95 [{s['ic95_bas']:.3f}, {s['ic95_haut']:.3f}]  exact {s['taux_exact']:.4f}")
    ecrire_csv("partie3_compromis10.csv", CHAMPS, brutes)
    ecrire_csv("partie3_synthese.csv",
               ["instance", "cible", "politique", "T", "succes", "tentatives", "taux",
                "ic95_bas", "ic95_haut", "taux_exact"], synth)
    tracer_courbe(c10, synth)
    meilleur = max(synth, key=lambda s: s["taux"])
    print(f"  Meilleur réglage essayé : {meilleur['politique']} ({meilleur['taux']:.4f})")


def tracer_courbe(c10, synth):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    soft = [s for s in synth if s["politique"].startswith("softmax")]
    uni = next(s for s in synth if s["politique"] == "uniforme")
    glo = next(s for s in synth if s["politique"] == "glouton_densite")
    Ts = [float(s["T"]) for s in soft]
    taux = [100 * s["taux"] for s in soft]
    err = [[100 * (s["taux"] - s["ic95_bas"]) for s in soft],
           [100 * (s["ic95_haut"] - s["taux"]) for s in soft]]

    # courbe théorique exacte (référence), grille log en T
    grille = [10 ** (-1.7 + 2.2 * i / 80) for i in range(81)]  # 0,02 .. ~3,2
    theo = [100 * proba_succes_exacte(c10["objets"], c10["capacite"], c10["cible"],
                                      softmax_densite(T).scores(c10["objets"]), T)
            for T in grille]

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(grille, theo, color="#9aa5b1", lw=1.5, label="probabilité exacte (théorie)")
    ax.errorbar(Ts, taux, yerr=err, fmt="o-", color="#1f6feb", capsize=4, lw=2,
                label="softmax mesuré (3 graines × 300, IC 95 %)")
    ax.axhline(100 * uni["taux"], color="#d1242f", ls="--",
               label=f"uniforme : {100 * uni['taux']:.1f} %")
    ax.axhline(100 * glo["taux"], color="#1a7f37", ls=":", lw=2,
               label=f"glouton par densité (T=0) : {100 * glo['taux']:.1f} %")
    imax = max(range(len(soft)), key=lambda i: taux[i])
    ax.annotate(f"meilleur essayé\nT={Ts[imax]:g} : {taux[imax]:.1f} %",
                (Ts[imax], taux[imax]), textcoords="offset points", xytext=(18, 10),
                arrowprops=dict(arrowstyle="->"))
    ax.set_xscale("log")
    ax.set_xticks(Ts)
    ax.set_xticklabels([f"{t:g}" for t in Ts])
    ax.minorticks_off()
    ax.set_xlabel("température T (échelle logarithmique)")
    ax.set_ylabel("taux de succès (%)")
    ax.set_ylim(-3, 100)
    ax.set_title("compromis_10 — taux de succès d'une tentative en fonction de T\n"
                 "(densités normalisées min-max)")
    ax.grid(alpha=0.3)
    ax.legend(loc="upper right", fontsize=8)
    fig.tight_layout()
    chemin = RESULTATS / "courbe_temperature.png"
    fig.savefig(chemin, dpi=150)
    plt.close(fig)
    print(f"  -> {chemin.relative_to(RACINE)}")


# --------------------------------------------------------------------------- #
# Approfondissement
# --------------------------------------------------------------------------- #
def approfondissement():
    print("== Approfondissement ==")
    pols = [UNIFORME, GLOUTON_DENSITE, softmax_densite(0.15)]
    brutes = []
    for famille in ("independante", "correlee"):
        for n in (12, 24, 48):
            ins = inst(f"{famille}_{n}")
            for pct in (70, 90, 100):
                V = cible_fraction(ins["optimum"], pct)
                for pol in pols:
                    for l in mesurer(ins, pol, cible=V):
                        l["famille"], l["n"], l["pct_optimum"] = famille, n, pct
                        brutes.append(l)
    champs = ["famille", "n", "instance", "pct_optimum"] + CHAMPS[1:]
    ecrire_csv("approfondissement.csv", champs, brutes)
    synth = agreger(brutes, cles=("instance", "cible", "politique"))
    meta = {}
    for l in brutes:
        meta[(l["instance"], l["cible"])] = (l["famille"], l["n"], l["pct_optimum"])
    for s in synth:
        s["famille"], s["n"], s["pct_optimum"] = meta[(s["instance"], s["cible"])]
    ecrire_csv("approfondissement_synthese.csv",
               ["famille", "n", "instance", "pct_optimum", "cible", "politique", "T",
                "succes", "tentatives", "taux", "ic95_bas", "ic95_haut"], synth)
    print("  famille       n  %opt cible  " + "  ".join(f"{p.nom:>16s}" for p in pols))
    for famille in ("independante", "correlee"):
        for n in (12, 24, 48):
            for pct in (70, 90, 100):
                ligne = [s for s in synth if s["famille"] == famille and s["n"] == n
                         and s["pct_optimum"] == pct]
                ligne.sort(key=lambda s: [p.nom for p in pols].index(s["politique"]))
                print(f"  {famille:12s} {n:3d} {pct:4d} {ligne[0]['cible']:5d}  "
                      + "  ".join(f"{100 * s['taux']:15.2f}%" for s in ligne))


# --------------------------------------------------------------------------- #
COMMANDES = {"partie1": partie1, "partie2": partie2, "partie3": partie3,
             "approfondissement": approfondissement}

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("commande", choices=list(COMMANDES) + ["tout"])
    args = ap.parse_args()
    for nom in (COMMANDES if args.commande == "tout" else [args.commande]):
        COMMANDES[nom]()
