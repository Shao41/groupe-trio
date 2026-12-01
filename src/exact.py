"""Probabilité EXACTE de succès d'une tentative, par énumération de l'arbre de
décision. Réservé aux petites instances (n <= ~12) : sert de référence théorique
pour vérifier les taux mesurés par simulation."""

from functools import lru_cache
from typing import Optional, Sequence

from knapsack import Objet, probabilites


def proba_succes_exacte(objets: Sequence[Objet], K: int, V: int,
                        scores: Optional[Sequence[float]], T: Optional[float]) -> float:
    n = len(objets)

    @lru_cache(maxsize=None)
    def rec(pris: frozenset) -> float:
        poids = sum(objets[i][0] for i in pris)
        valeur = sum(objets[i][1] for i in pris)
        if valeur >= V:
            return 1.0
        cand = [j for j in range(n) if j not in pris and poids + objets[j][0] <= K]
        if not cand:
            return 0.0
        p = probabilites(cand, scores, T)
        return sum(pj * rec(pris | {j}) for j, pj in zip(cand, p) if pj > 0)

    return rec(frozenset())
