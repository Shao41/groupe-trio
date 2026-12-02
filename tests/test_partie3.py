"""Tests supplémentaires de la partie 3 : compromis_10 et protocole.

On vérifie, avec la probabilité EXACTE (src/exact.py, aucun hasard), les
valeurs annoncées dans notes/partie3_explication_compromis_10.md.

Lancer depuis la racine :  python tests/test_partie3.py
"""

import sys
import unittest
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "src"))

from exact import proba_succes_exacte  # noqa: E402
from experiences import cible_fraction, wilson  # noqa: E402
from knapsack import (GLOUTON_DENSITE, UNIFORME, charger_instance,  # noqa: E402
                      softmax_densite)

C10 = charger_instance(RACINE / "instances" / "compromis_10.json")
OBJ, K, V = C10["objets"], C10["capacite"], C10["cible"]


def exact(politique):
    return proba_succes_exacte(OBJ, K, V, politique.scores(OBJ), politique.T)


class TestCompromis10(unittest.TestCase):
    def test_uniforme_vaut_un_quarantieme(self):
        # 2 x 1/10 x 1/8 = 1/40
        self.assertAlmostEqual(exact(UNIFORME), 1 / 40, places=12)

    def test_glouton_echoue_toujours(self):
        # A est pris en premier : il reste 2 de place, plus rien n'entre.
        self.assertEqual(exact(GLOUTON_DENSITE), 0.0)

    def test_t015_bien_meilleur_que_les_extremes(self):
        p015 = exact(softmax_densite(0.15))
        self.assertAlmostEqual(p015, 0.565, delta=0.005)
        self.assertGreater(p015, 10 * exact(UNIFORME))
        self.assertGreater(p015, exact(softmax_densite(0.05)))
        self.assertGreater(p015, exact(softmax_densite(2.0)))

    def test_courbe_en_cloche(self):
        pts = [(T, exact(softmax_densite(T))) for T in (0.05, 0.15, 0.30, 0.70, 2.0)]
        meilleur = max(pts, key=lambda x: x[1])[0]
        self.assertEqual(meilleur, 0.15)
        self.assertGreater(pts[0][1], pts[-1][1])


class TestProtocole(unittest.TestCase):
    def test_cible_fraction(self):
        self.assertEqual(cible_fraction(122, 100), 122)
        self.assertEqual(cible_fraction(122, 70), 86)     # 85,4 arrondi en haut
        self.assertEqual(cible_fraction(585, 90), 527)    # 526,5 arrondi en haut

    def test_wilson_zero_succes(self):
        bas, haut = wilson(0, 900)
        self.assertAlmostEqual(bas, 0.0, places=9)
        self.assertAlmostEqual(haut, 0.00425, places=4)


if __name__ == "__main__":
    unittest.main(verbosity=2)
