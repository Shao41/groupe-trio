"""Tests supplémentaires de la partie 2 : qualités, probabilités, tirage.

Exemple : deux objets (poids 2, valeur 3) et (poids 4, valeur 4).
Densités : 3/2 = 1,5 et 4/4 = 1,0.  Après normalisation min-max : 1 et 0.
Avec T = 0,5 : a = [exp(0), exp(-1/0,5)] = [1 ; 0,1353],
donc P = [0,8808 ; 0,1192].

Lancer depuis la racine :  python tests/test_partie2.py
"""

import math
import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from knapsack import (choisir, choix_depuis_u, normaliser_minmax,  # noqa: E402
                      probabilites, qualites)

OBJETS = [(2, 3), (4, 4)]


class TestExemplePartie2(unittest.TestCase):
    def test_qualites(self):
        self.assertEqual(qualites(OBJETS, "valeur"), [3.0, 4.0])
        self.assertEqual(qualites(OBJETS, "densite"), [1.5, 1.0])

    def test_normalisation(self):
        self.assertEqual(normaliser_minmax([1.5, 1.0]), [1.0, 0.0])

    def test_softmax_a_la_main(self):
        s = normaliser_minmax(qualites(OBJETS, "densite"))
        p = probabilites([0, 1], s, 0.5)
        b = math.exp(-1 / 0.5)
        self.assertAlmostEqual(p[0], 1 / (1 + b), places=12)
        self.assertAlmostEqual(p[1], b / (1 + b), places=12)
        self.assertAlmostEqual(sum(p), 1.0, places=12)

    def test_glouton_et_uniforme(self):
        self.assertEqual(probabilites([0, 1], [1.0, 0.0], 0), [1.0, 0.0])
        self.assertEqual(probabilites([0, 1], None, None), [0.5, 0.5])

    def test_roulette(self):
        p = [0.8808, 0.1192]
        self.assertEqual(choix_depuis_u([0, 1], p, 0.50), 0)
        self.assertEqual(choix_depuis_u([0, 1], p, 0.95), 1)

    def test_frequences(self):
        s = normaliser_minmax(qualites(OBJETS, "densite"))
        p = probabilites([0, 1], s, 0.5)
        rng = random.Random(101)
        n, compte = 50_000, [0, 0]
        for _ in range(n):
            compte[choisir([0, 1], s, 0.5, rng)] += 1
        self.assertAlmostEqual(compte[0] / n, p[0], delta=0.01)


if __name__ == "__main__":
    unittest.main(verbosity=2)
