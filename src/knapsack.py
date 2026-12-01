"""Coeur du solveur de sac à dos 0-1 par recherche aléatoire.

Contenu (dans l'ordre de l'énoncé) :
  Partie 1 : charger_instance, evaluer, valider, tentative, solveur_budget
  Partie 2 : qualites, normaliser_minmax, probabilites, choisir
  Politiques : Politique (uniforme, glouton, softmax) et ses scores

Conventions
-----------
* Un objet i est un couple (poids, valeur) ; ``objets[i]`` avec indices à partir de 0.
* Une décision x est représentée par la LISTE des indices i tels que x_i = 1.
* Un témoin est une décision qui passe ``valider`` ; l'absence de témoin est ``None``.
* Tout le hasard passe par un objet ``random.Random(graine)`` fourni par l'appelant,
  avec UN SEUL tirage ``rng.random()`` par choix (reproductibilité).
"""

import json
import math
import random
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional, Sequence, Tuple

Objet = Tuple[int, int]  # (poids, valeur)

# Tolérance pour reconnaître des scores « égaux » (ex. 5/3 calculé deux fois).
EPS = 1e-12


# --------------------------------------------------------------------------- #
# Chargement
# --------------------------------------------------------------------------- #
def charger_instance(chemin) -> dict:
    """Lit un fichier JSON d'instance et renvoie un dictionnaire.

    Clés utiles : nom, capacite, cible, optimum, objets (liste de (w, v)), noms.
    """
    with open(Path(chemin), encoding="utf-8") as f:
        inst = json.load(f)
    inst["objets"] = [(int(w), int(v)) for w, v in inst["objets"]]
    return inst


# --------------------------------------------------------------------------- #
# Partie 1 : validation
# --------------------------------------------------------------------------- #
def evaluer(objets: Sequence[Objet], indices: Sequence[int]) -> Tuple[int, int]:
    """Poids et valeur emportés par une décision (suppose les indices corrects)."""
    poids = sum(objets[i][0] for i in indices)
    valeur = sum(objets[i][1] for i in indices)
    return poids, valeur


def diagnostiquer(objets: Sequence[Objet], K: int, V: int,
                  indices: Sequence[int]) -> Tuple[bool, str]:
    """Comme ``valider`` mais renvoie aussi la raison du verdict."""
    n = len(objets)
    for i in indices:
        # bool est un sous-type de int : on l'écarte explicitement.
        if isinstance(i, bool) or not isinstance(i, int) or not (0 <= i < n):
            return False, f"indice invalide : {i!r} (attendu entier dans [0, {n - 1}])"
    if len(set(indices)) != len(indices):
        return False, "doublon : un objet est pris plus d'une fois"
    poids, valeur = evaluer(objets, indices)
    if poids > K:
        return False, f"poids {poids} > capacité {K}"
    if valeur < V:
        return False, f"valeur {valeur} < cible {V}"
    return True, f"poids {poids} <= {K} et valeur {valeur} >= {V}"


def valider(objets: Sequence[Objet], K: int, V: int, indices: Sequence[int]) -> bool:
    """Vrai si ``indices`` est un témoin : indices valides, sans doublon,
    poids <= K et valeur >= V."""
    return diagnostiquer(objets, K, V, indices)[0]


# --------------------------------------------------------------------------- #
# Partie 2 : qualités, probabilités, tirage
# --------------------------------------------------------------------------- #
def qualites(objets: Sequence[Objet], critere: str) -> List[float]:
    """Score brut de chaque objet : 'valeur' (q = v) ou 'densite' (q = v / w)."""
    if critere == "valeur":
        return [float(v) for _, v in objets]
    if critere == "densite":
        return [v / w for w, v in objets]
    raise ValueError(f"critère inconnu : {critere!r}")


def normaliser_minmax(scores: Sequence[float]) -> List[float]:
    """Normalisation min-max dans [0, 1], une fois par instance.
    Si tous les scores sont égaux, ils valent tous 1."""
    lo, hi = min(scores), max(scores)
    if hi - lo < EPS:
        return [1.0] * len(scores)
    return [(q - lo) / (hi - lo) for q in scores]


def probabilites(candidats: Sequence[int], scores: Sequence[float],
                 T: Optional[float]) -> List[float]:
    """Loi de probabilité sur les candidats (dans l'ordre fourni).

    * T is None : uniforme.
    * T == 0    : uniforme parmi les candidats de score maximal.
    * T > 0     : softmax  P_i = exp((q_i - m)/T) / somme, m = max sur les candidats.
    """
    k = len(candidats)
    if k == 0:
        raise ValueError("aucun candidat")
    if T is None:
        return [1.0 / k] * k
    if T < 0:
        raise ValueError("la température doit être >= 0")
    q = [scores[j] for j in candidats]
    m = max(q)
    if T == 0:
        meilleurs = [i for i, x in enumerate(q) if m - x <= EPS]
        p = 1.0 / len(meilleurs)
        return [p if i in meilleurs else 0.0 for i in range(k)]
    a = [math.exp((x - m) / T) for x in q]  # exposant <= 0 : pas de débordement
    s = sum(a)
    return [x / s for x in a]


def choix_depuis_u(candidats: Sequence[int], probas: Sequence[float], u: float) -> int:
    """Premier candidat dont la probabilité cumulée dépasse STRICTEMENT u.
    Si les arrondis empêchent tout dépassement, renvoie le dernier candidat."""
    cumul = 0.0
    for j, p in zip(candidats, probas):
        cumul += p
        if cumul > u:
            return j
    return candidats[-1]


def choisir(candidats: Sequence[int], scores: Optional[Sequence[float]],
            T: Optional[float], rng: random.Random) -> int:
    """Tire UN indice parmi ``candidats`` (un seul rng.random() par appel).

    T is None -> uniforme ; T == 0 -> glouton ; T > 0 -> softmax.
    ``scores`` est indexé par l'indice d'objet (ignoré si T is None).
    """
    u = rng.random()  # u dans [0, 1[
    p = probabilites(candidats, scores, T)
    return choix_depuis_u(candidats, p, u)


# --------------------------------------------------------------------------- #
# Politiques : (critère de qualité, température)
# --------------------------------------------------------------------------- #
@dataclass(frozen=True)
class Politique:
    """Règle de choix. ``critere`` : 'valeur' | 'densite' | None (uniforme).
    ``T`` : None (uniforme), 0 (glouton) ou > 0 (softmax)."""
    nom: str
    critere: Optional[str]
    T: Optional[float]
    normaliser: bool = True

    def scores(self, objets: Sequence[Objet]) -> Optional[List[float]]:
        if self.T is None:
            return None
        q = qualites(objets, self.critere)
        return normaliser_minmax(q) if self.normaliser else q


UNIFORME = Politique("uniforme", None, None)
GLOUTON_VALEUR = Politique("glouton_valeur", "valeur", 0.0)
GLOUTON_DENSITE = Politique("glouton_densite", "densite", 0.0)


def softmax_densite(T: float, normaliser: bool = True) -> Politique:
    return Politique(f"softmax_T={T:g}", "densite", float(T), normaliser)


# --------------------------------------------------------------------------- #
# Partie 1 : tentative et solveur à budget
# --------------------------------------------------------------------------- #
def tentative(objets: Sequence[Objet], K: int, V: int,
              scores: Optional[Sequence[float]], T: Optional[float],
              rng: random.Random) -> Optional[List[int]]:
    """Une tentative : on part du sac vide et on ajoute un objet admissible tiré
    par ``choisir`` jusqu'à atteindre la cible (témoin) ou ne plus pouvoir rien
    ajouter (None). Une nouvelle tentative repart toujours du sac vide."""
    n = len(objets)
    pris = [False] * n
    choisis: List[int] = []
    poids = 0
    valeur = 0
    while True:
        if valeur >= V:  # test de la cible à CHAQUE étape (sac vide compris)
            assert valider(objets, K, V, choisis)  # le témoin est toujours vérifié
            return choisis
        candidats = [j for j in range(n)
                     if not pris[j] and poids + objets[j][0] <= K]
        if not candidats:
            return None
        j = choisir(candidats, scores, T, rng)
        pris[j] = True
        choisis.append(j)
        poids += objets[j][0]
        valeur += objets[j][1]


def solveur_budget(objets: Sequence[Objet], K: int, V: int, politique: Politique,
                   budget: int, rng: random.Random):
    """Enchaîne au plus ``budget`` tentatives et s'arrête au premier témoin.

    Renvoie ("OUI", témoin, nb_tentatives_utilisées) ou
            ("INCONNU", None, budget). Jamais "NON" : l'échec de tentatives
    aléatoires ne prouve pas l'absence de solution.
    """
    scores = politique.scores(objets)
    for essai in range(1, budget + 1):
        t = tentative(objets, K, V, scores, politique.T, rng)
        if t is not None:
            return "OUI", t, essai
    return "INCONNU", None, budget
