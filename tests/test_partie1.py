"""Tests supplémentaires de la partie 1 sur un petit exemple à 3 objets.

Objets : (poids 2, valeur 3), (poids 2, valeur 3), (poids 5, valeur 4).
Capacité K = 4. Avec la cible V = 6, le seul témoin est {0, 1}
(poids 4, valeur 6). L'objet 2 pèse 5 > 4 : il n'est jamais admissible.

Lancer depuis la racine :  python tests/test_partie1.py
"""

import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from knapsack import UNIFORME, solveur_budget, tentative, valider  # noqa: E402

OBJETS = [(2, 3), (2, 3), (5, 4)]
K = 4


class TestExemplePartie1(unittest.TestCase):
    def test_verdicts(self):
        self.assertTrue(valider(OBJETS, K, 6, [0, 1]))    # poids 4, valeur 6
        self.assertFalse(valider(OBJETS, K, 6, [0]))      # valeur 3 < 6
        self.assertFalse(valider(OBJETS, K, 6, [2]))      # poids 5 > 4
        self.assertFalse(valider(OBJETS, K, 6, [0, 0]))   # doublon

    def test_tentative_reussit_toujours_avec_V6(self):
        # 1er tirage : 0 ou 1 (l'objet 2 est trop lourd). Il reste 2 de place,
        # l'autre objet de poids 2 entre : valeur 6, succes. Probabilité = 1.
        rng = random.Random(1)
        for _ in range(100):
            t = tentative(OBJETS, K, 6, None, None, rng)
            self.assertIsNotNone(t)
            self.assertEqual(sorted(t), [0, 1])

    def test_tentative_echoue_toujours_avec_V7(self):
        # La valeur maximale possible est 6 < 7 : aucune tentative ne réussit.
        rng = random.Random(1)
        for _ in range(100):
            self.assertIsNone(tentative(OBJETS, K, 7, None, None, rng))

    def test_solveur_oui_puis_inconnu(self):
        rep, t, essais = solveur_budget(OBJETS, K, 6, UNIFORME, 50, random.Random(1))
        self.assertEqual((rep, essais), ("OUI", 1))
        rep, t, essais = solveur_budget(OBJETS, K, 7, UNIFORME, 50, random.Random(1))
        self.assertEqual((rep, t, essais), ("INCONNU", None, 50))


if __name__ == "__main__":
    unittest.main(verbosity=2)
