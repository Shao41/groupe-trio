"""Tests unitaires. Lancer depuis la racine :  python tests/test_knapsack.py"""

import math
import random
import sys
import unittest
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "src"))

from exact import proba_succes_exacte  # noqa: E402
from knapsack import (GLOUTON_DENSITE, GLOUTON_VALEUR, UNIFORME,  # noqa: E402
                      charger_instance, choisir, choix_depuis_u, normaliser_minmax,
                      probabilites, qualites, solveur_budget, tentative, valider)

COURS3 = [(4, 7), (3, 5), (3, 5)]


class TestValidation(unittest.TestCase):
    def test_cours3_verdicts(self):
        self.assertFalse(valider(COURS3, 6, 10, [0, 1]))   # poids 7 > 6
        self.assertFalse(valider(COURS3, 6, 10, [0]))      # valeur 7 < 10
        self.assertTrue(valider(COURS3, 6, 10, [1, 2]))    # poids 6, valeur 10

    def test_indices_invalides(self):
        self.assertFalse(valider(COURS3, 6, 0, [3]))       # hors bornes
        self.assertFalse(valider(COURS3, 6, 0, [-1]))      # négatif
        self.assertFalse(valider(COURS3, 6, 0, [1.0]))     # pas un entier
        self.assertFalse(valider(COURS3, 6, 0, [True]))    # bool refusé

    def test_doublon(self):
        self.assertFalse(valider(COURS3, 100, 0, [1, 1]))

    def test_sac_vide(self):
        self.assertTrue(valider(COURS3, 6, 0, []))
        self.assertFalse(valider(COURS3, 6, 1, []))


class TestProbabilites(unittest.TestCase):
    def test_question5(self):
        q = qualites(COURS3, "densite")
        p = probabilites([0, 1, 2], q, 0.10)
        # valeurs calculées indépendamment à la main
        b = math.exp((5 / 3 - 7 / 4) / 0.10)
        s = 1 + 2 * b
        self.assertAlmostEqual(p[0], 1 / s, places=12)
        self.assertAlmostEqual(p[1], b / s, places=12)
        self.assertAlmostEqual(sum(p), 1.0, places=12)
        self.assertEqual(choix_depuis_u([0, 1, 2], p, 0.60), 1)  # objet B

    def test_glouton_ties(self):
        p = probabilites([0, 1, 2], [1.0, 1.0, 0.2], 0)
        self.assertEqual(p, [0.5, 0.5, 0.0])

    def test_uniforme(self):
        self.assertEqual(probabilites([4, 7], None, None), [0.5, 0.5])

    def test_softmax_limites(self):
        q = [1.0, 0.0]
        self.assertAlmostEqual(probabilites([0, 1], q, 1e-3)[0], 1.0, places=9)
        self.assertAlmostEqual(probabilites([0, 1], q, 1e6)[0], 0.5, places=4)

    def test_pas_de_debordement(self):
        p = probabilites([0, 1], [1.0, 0.0], 1e-9)  # exposant -1e9
        self.assertEqual(p, [1.0, 0.0])

    def test_normalisation(self):
        self.assertEqual(normaliser_minmax([2, 4, 6]), [0.0, 0.5, 1.0])
        self.assertEqual(normaliser_minmax([3, 3, 3]), [1.0, 1.0, 1.0])

    def test_cumul_strict_et_repli(self):
        # u = 0.5 exactement : le cumul de A vaut 0.5, il ne DÉPASSE pas strictement
        self.assertEqual(choix_depuis_u([0, 1], [0.5, 0.5], 0.5), 1)
        # arrondis : somme < u -> dernier candidat
        self.assertEqual(choix_depuis_u([0, 1], [0.4, 0.4], 0.9), 1)


class TestTirage(unittest.TestCase):
    def test_un_seul_tirage_par_choix(self):
        class Compteur(random.Random):
            n = 0

            def random(self):
                Compteur.n += 1
                return super().random()
        r = Compteur(1)
        choisir([0, 1, 2], [0.1, 0.2, 0.3], 0.1, r)
        choisir([0, 1, 2], None, None, r)
        choisir([0, 1, 2], [0.1, 0.2, 0.3], 0, r)
        self.assertEqual(Compteur.n, 3)

    def test_frequences_softmax(self):
        q = qualites(COURS3, "densite")
        p = probabilites([0, 1, 2], q, 0.10)
        rng, N, c = random.Random(5), 100_000, [0, 0, 0]
        for _ in range(N):
            c[choisir([0, 1, 2], q, 0.10, rng)] += 1
        for i in range(3):
            self.assertAlmostEqual(c[i] / N, p[i], delta=0.01)

    def test_reproductible(self):
        a = [choisir([0, 1, 2], [.1, .5, .9], .3, random.Random(7)) for _ in range(5)]
        b = [choisir([0, 1, 2], [.1, .5, .9], .3, random.Random(7)) for _ in range(5)]
        self.assertEqual(a, b)


class TestTentative(unittest.TestCase):
    def test_temoin_toujours_valide(self):
        rng = random.Random(1)
        for _ in range(200):
            t = tentative(COURS3, 6, 10, None, None, rng)
            if t is not None:
                self.assertTrue(valider(COURS3, 6, 10, t))

    def test_cible_deja_atteinte(self):
        self.assertEqual(tentative(COURS3, 6, 0, None, None, random.Random(1)), [])

    def test_exact_cours3(self):
        self.assertAlmostEqual(proba_succes_exacte(COURS3, 6, 10, None, None), 2 / 3)

    def test_solveur_budget(self):
        rep, t, essais = solveur_budget(COURS3, 6, 10, UNIFORME, 100, random.Random(1))
        self.assertEqual(rep, "OUI")
        self.assertTrue(valider(COURS3, 6, 10, t))
        rep, t, essais = solveur_budget(COURS3, 6, 11, UNIFORME, 100, random.Random(1))
        self.assertEqual((rep, t, essais), ("INCONNU", None, 100))


class TestInstances(unittest.TestCase):
    def test_qualite6_gloutons(self):
        q6 = charger_instance(RACINE / "instances" / "qualite_6.json")
        o, K, V = q6["objets"], q6["capacite"], q6["cible"]
        ev = proba_succes_exacte(o, K, V, GLOUTON_VALEUR.scores(o), 0.0)
        ed = proba_succes_exacte(o, K, V, GLOUTON_DENSITE.scores(o), 0.0)
        self.assertEqual((ev, ed), (0.0, 1.0))
        self.assertAlmostEqual(proba_succes_exacte(o, K, V, None, None), 5 / 6)

    def test_optimum_fourni(self):
        # l'optimum du fichier est atteignable : la cible = optimum a un témoin
        # (vérifié par programmation dynamique indépendante)
        for nom in ("cours_3", "qualite_6", "compromis_10", "independante_12",
                    "correlee_12", "independante_24", "correlee_24",
                    "independante_48", "correlee_48"):
            ins = charger_instance(RACINE / "instances" / f"{nom}.json")
            K = ins["capacite"]
            dp = [0] * (K + 1)
            for w, v in ins["objets"]:
                for c in range(K, w - 1, -1):
                    dp[c] = max(dp[c], dp[c - w] + v)
            self.assertEqual(dp[K], ins["optimum"], nom)


if __name__ == "__main__":
    unittest.main(verbosity=2)
