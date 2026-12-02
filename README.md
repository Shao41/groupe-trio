# Sac à dos 0–1 — compte rendu

**Groupe :** Trio (3 étudiants) · **Mention et niveau :** ISAIA et ESIIA (M1)

| Membre (NOM, prénom) | Compte GitHub |
|---|---|
| RAKOTOARIVELO Jean Norrishe Shaomi | @Shao41 |
| RAJONSON Tantely Arisata | @JadeGreyy |
| RAZAFINDRAMARO Johary Fifaliana | @joharyjf |

| | |
|---|---|
| **Dépôt** | https://github.com/Shao41/groupe-trio |
| **Adresse renseignée dans le [formulaire de rendu](https://docs.google.com/forms/d/e/1FAIpQLSfdw0EA7a1sWar1eDTjVG7BGPA1To9a1hycb2p0MtQXJVK3vQ/viewform)** | Oui |
| **Date du dernier commit** | 02/12/2026 |

Sujet : [github.com/AndryRAB/hackathon-sac-a-dos](https://github.com/AndryRAB/hackathon-sac-a-dos) · ISPM — [www.ispm-edu.com](https://www.ispm-edu.com)

> Tous les chiffres de ce document proviennent des fichiers CSV du dossier `resultats/` ; les tableaux ont été remplis à partir d'eux.
> Les champs « … » (noms, comptes GitHub, adresse du dépôt, dates) sont à compléter par le groupe.

---

## 0. Reproduire nos résultats

| | |
|---|---|
| **Langage et version** | Python 3.12.3 (module `unittest` pour les tests) |
| **Bibliothèques utilisées** (et pourquoi) | Bibliothèque standard uniquement pour le solveur (`random`, `json`, `csv`, `math`, `dataclasses`) : code court, facile à expliquer à l'oral. `matplotlib` uniquement pour tracer la courbe (`requirements.txt`). |
| **Générateur pseudo-aléatoire** | `random.Random(graine)` (Mersenne Twister), créé une fois par couple (réglage, graine) ; **un seul** `rng.random()` par choix d'objet. |
| **Graines** | 101, 202, 303 |
| **Tentatives par graine et par réglage** | 300 (soit 900 par réglage). Les 300 tentatives d'une graine s'enchaînent avec le même générateur. |

Commandes pour relancer chaque expérience, depuis la racine du dépôt :

```
pip install -r requirements.txt                 # matplotlib
python tests/test_knapsack.py                   # 20 tests unitaires (solveur complet)
python tests/test_partie1.py                    # 4 tests supplémentaires (partie 1)
python tests/test_partie2.py                    # 6 tests supplémentaires (partie 2)
python tests/test_partie3.py                    # 6 tests supplémentaires (partie 3)
python src/experiences.py partie1               # Q1, premier contrôle, solveur à budget
python src/experiences.py partie2               # Q5, tirage pondéré, qualite_6
python src/experiences.py partie3               # compromis_10, CSV, courbe
python src/experiences.py approfondissement     # bonus
python src/experiences.py tout                  # tout enchaîner (quelques secondes)
```

Organisation du dépôt (un mot par fichier ou dossier) :

```
src/knapsack.py       solveur : valider, qualites, choisir (uniforme/glouton/softmax), tentative, solveur_budget
src/exact.py          probabilité EXACTE de succès (énumération de l'arbre) : référence théorique
src/experiences.py    protocole de mesure, écriture des CSV, courbe
tests/                tests unitaires (test_knapsack.py + un fichier de tests par partie)
notes/                calculs et explications de chaque partie (déclarés rédigés avec Claude)
instances/            les 10 instances JSON du sujet (inchangées)
resultats/            CSV bruts + synthèses + courbe_temperature.png
README.md             ce compte rendu
```

Format de nos fichiers CSV (une ligne par réglage et par graine) :

| Colonne | Sens |
|---|---|
| `instance`, `cible` | instance et seuil V utilisé |
| `politique`, `critere`, `T` | règle de choix (`uniforme`, `glouton_valeur`, `glouton_densite`, `softmax_T=…`), score utilisé, température (vide = uniforme) |
| `graine` | graine du générateur |
| `tentatives`, `succes`, `taux` | nombre d'essais, de témoins trouvés, `succes/tentatives` |

Les fichiers `*_synthese.csv` additionnent les 3 graines (succès / tentatives), ajoutent l'intervalle de confiance de Wilson à 95 % (`ic95_bas`, `ic95_haut`) et, pour les petites instances, la probabilité exacte `taux_exact` calculée par énumération (aucun hasard).

---

## 1. Partie 1 — valider et construire une tentative uniforme

### Question 1 — à la main, sur `cours_3` (K = 6, V = 10)

| Décision x | Ensemble | Poids emporté Σ wᵢxᵢ | Valeur emportée Σ vᵢxᵢ | Verdict du validateur (et raison) |
|---|---|---|---|---|
| (1, 1, 0) | {A, B} | 7 | 12 | **Invalide** : poids 7 > K = 6 (la valeur 12 serait suffisante) |
| (1, 0, 0) | {A} | 4 | 7 | **Invalide** : le poids passe (4 ≤ 6) mais valeur 7 < V = 10 |
| (0, 1, 1) | {B, C} | 6 | 10 | **Valide** : poids 6 ≤ 6 et valeur 10 ≥ 10 |

**Prédiction** de la probabilité de succès d'une tentative uniforme, avec le raisonnement :

Le seul témoin est {B, C} (A + B ou A + C pèsent 7 > 6 ; A seul vaut 7 < 10). Au premier tirage, les trois objets tiennent : chacun a la probabilité 1/3.
- Si A est tiré (1/3) : capacité restante 2, plus aucun objet n'est admissible → échec.
- Si B est tiré (1/3) : capacité restante 3, A (poids 4) est exclu, seul C est admissible ; il est tiré avec probabilité 1 → succès. Idem si C est tiré en premier.

Donc **P(succès) = 2/3 ≈ 66,7 %**.

### Questions 2 et 3 — nos choix d'implémentation

- Représentation des objets, d'une décision x et d'un témoin : un objet est un couple `(poids, valeur)` rangé à l'indice `i` ; une décision est la **liste des indices** i tels que xᵢ = 1 ; un témoin est une telle liste qui passe `valider` ; l'absence de témoin est `None`.
- Ce que vérifie notre fonction de validation, dans quel ordre : (1) chaque indice est un entier (les booléens sont refusés) dans [0, n−1] ; (2) pas de doublon ; (3) poids ≤ K ; (4) valeur ≥ V. `diagnostiquer` renvoie en plus la raison du verdict.
- Comment notre tentative liste les candidats (xⱼ = 0 et wⱼ + Σ wᵢxᵢ ≤ K) et s'arrête : on part du sac vide ; à chaque étape on teste d'abord valeur ≥ V (sac vide compris) et on renvoie alors le témoin (revalidé par `valider`) ; sinon on construit la liste des candidats ; si elle est vide, on renvoie `None` ; sinon `choisir` tire un seul objet qu'on ajoute. Chaque tentative repart d'un sac vide.

### Premier contrôle

| Instance | Graine | Tentatives | Succès | Taux |
|---|---|---|---|---|
| `cours_3` | 101 | 300 | 188 | 62,67 % |
| `cours_3` | 202 | 300 | 206 | 68,67 % |
| `cours_3` | 303 | 300 | 208 | 69,33 % |
| **Total** | | 900 | 602 | 66,89 % |

Écart entre notre prédiction et notre mesure, et explication :

Le taux mesuré (66,89 %) est très proche de la prédiction 2/3 = 66,67 % : l'écart est de 0.22 point. Il est compatible avec le hasard d'échantillonnage : l'écart-type d'une proportion sur 900 essais vaut √(2/3 × 1/3 / 900) ≈ 1,6 point. Les taux par graine (62,7 % à 69,3 %) fluctuent pour la même raison. La probabilité exacte, calculée par énumération de l'arbre de décision (`src/exact.py`), vaut bien 0,666667.

Notre solveur à budget sur `cours_3` et sur `impossible_3` (budget de 1000 tentatives, graines 101, 202, 303) :

| Instance | Graine | Budget | Réponse | Tentatives utilisées | Témoin |
|---|---|---|---|---|---|
| `cours_3` | 101 | 1000 | **OUI** | 1 | B C |
| `cours_3` | 202 | 1000 | **OUI** | 1 | C B |
| `cours_3` | 303 | 1000 | **OUI** | 2 | C B |
| `impossible_3` | 101 | 1000 | **INCONNU** | 1000 | — |
| `impossible_3` | 202 | 1000 | **INCONNU** | 1000 | — |
| `impossible_3` | 303 | 1000 | **INCONNU** | 1000 | — |

Sur `cours_3` le solveur répond **OUI** en 1 ou 2 tentatives et fournit le témoin {B, C}. Sur `impossible_3` (V = 11), il épuise les 1000 tentatives et répond **INCONNU** pour les trois graines.

**Pourquoi le solveur renvoie-t-il `INCONNU` quand toutes les tentatives échouent ? Que peut-on conclure, et que ne peut-on pas conclure ?**

Une tentative aléatoire n'explore qu'**un chemin** parmi 2ⁿ décisions possibles, et un budget fini n'en explore qu'une petite partie : l'échec de toutes les tentatives ne prouve pas qu'aucune solution n'existe, une solution rare a pu simplement être manquée. Le solveur est **incomplet** : il ne peut qu'affirmer OUI (un témoin est toujours vérifiable, la réponse OUI est certaine) mais jamais NON. **On peut conclure** : « aucune solution trouvée avec ce budget » (et, statistiquement, que la probabilité par tentative est probablement faible). **On ne peut pas conclure** que le problème est insoluble. Ici, nous savons que `impossible_3` est insoluble uniquement parce que son optimum vaut 10 < 11 (optimum fourni par le sujet ; mêmes objets que `cours_3`, dont l'optimum 10 est recalculé par programmation dynamique dans les tests) : cette preuve ne vient pas du solveur.

---

## 2. Partie 2 — du score au tirage

### `qualite_6` : prévision AVANT exécution

Objets : un gros (9, 19) et cinq petits (2, 5) ; K = 10, V = 25. Le seul témoin est « les cinq petits » (poids 10, valeur 25).

- Premier choix du glouton par valeur : le gros objet (valeur 19 > 5) ; conséquence sur le remplissage : capacité restante 1, plus aucun petit objet (poids 2) n'est admissible → valeur 19 < 25, **échec systématique** (taux prévu 0 %).
- Premier choix du glouton par densité : un petit objet (densité 5/2 = 2,5 > 19/9 ≈ 2,11) ; conséquence sur le remplissage : les petits objets restent préférés, le gros (poids 9) devient inadmissible dès le premier petit pris ; le sac se remplit avec les cinq petits : poids 10, valeur 25 → **succès systématique** (taux prévu 100 %).

### Question 4 — notre tirage pondéré

Comment nous calculons les probabilités, le cumul et le cas où les arrondis empêchent tout dépassement :

`probabilites` calcule, pour la liste des candidats, m = max des scores des candidats, aᵢ = exp((qᵢ − m)/T), puis Pᵢ = aᵢ / Σ aⱼ (l'exposant est toujours ≤ 0 : pas de débordement, même pour T très petit). Pour T = 0, c'est la loi uniforme sur les candidats de score maximal (les égalités sont reconnues à 10⁻¹² près) ; sans température (`None`), c'est l'uniforme. `choisir` tire **un seul** u = `rng.random()` ∈ [0, 1[ et `choix_depuis_u` parcourt les candidats en cumulant les probabilités : on renvoie le premier dont le cumul dépasse **strictement** u. Si les arrondis empêchent tout dépassement (somme des Pᵢ légèrement inférieure à u), on renvoie le **dernier candidat**. Ces deux comportements sont couverts par des tests unitaires.

### Question 5 — calcul à la main (`cours_3`, densités brutes, T = 0,10)

| Objet | Densité qᵢ | aᵢ | Pᵢ | Cumul |
|---|---|---|---|---|
| A | 1,7500 | 1,0000 | 0,5350 | 0,5350 |
| B | 1,6667 | 0,4346 | 0,2325 | 0,7675 |
| C | 1,6667 | 0,4346 | 0,2325 | 1,0000 |

Calcul : m = 7/4 = 1,75 ; aₐ = 1 ; a_B = a_C = exp((5/3 − 7/4)/0,1) = exp(−0,8333) ≈ 0,4346 ; somme = 1 + 2 × 0,4346 = 1,8692 ; Pₐ = 1/1,8692 ≈ 0,5350 ; P_B = P_C ≈ 0,2325.

Somme des probabilités : 1,0000 · Objet tiré pour u = 0,60 : **B** (le cumul de A vaut 0,5350, qui ne dépasse pas 0,60 ; celui de B vaut 0,7675 > 0,60).

### Question 6 — vérification et mesures

Vérification du tirage pondéré sur une liste fixe (200 000 tirages, graine 101, candidats A, B, C, densités brutes, T = 0,10) :

| Objet | Probabilité attendue | Fréquence observée |
|---|---|---|
| A | 0,5350 | 0,5334 |
| B | 0,2325 | 0,2346 |
| C | 0,2325 | 0,2320 |

L'écart maximal est de 0,21 point (objet B) ; l'écart-type théorique d'une fréquence sur 200 000 tirages est d'environ 0,1 point, soit un écart de l'ordre de 2 écarts-types au plus : l'échantillonneur est conforme à la loi attendue (confirmé aussi par un test unitaire sur 100 000 tirages).

Mesures sur `qualite_6` (scores normalisés min-max, 3 graines × 300 tentatives) :

| Politique | Succès / tentatives | Taux |
|---|---|---|
| Uniforme | 755 / 900 | 83,9 % (exact 83,3 %) |
| Glouton par valeur | 0 / 900 | 0,0 % (exact 0,0 %) |
| Glouton par densité | 900 / 900 | 100,0 % (exact 100,0 %) |

Les gloutons se sont-ils comportés comme prévu ? Comparaison des deux qualités :

Oui, exactement : le glouton par **valeur** échoue 900 fois sur 900 (il prend toujours le gros objet en premier) et le glouton par **densité** réussit 900 fois sur 900. Le glouton sans égalité de score est **déterministe** : son taux est 0 % ou 100 %, et répéter les tentatives n'apporte rien. L'uniforme tombe à 83,9 % (exact : 5/6 = 83,3 % : seul le cas « le gros objet est tiré en premier », de probabilité 1/6, est perdant). Le choix de la qualité compte donc autant que la règle de tirage : la valeur brute favorise l'objet qui encombre le sac, la densité mesure ce que chaque unité de capacité rapporte. Attention : ce n'est pas une loi générale, la densité n'est pas toujours la meilleure qualité (voir `compromis_10` où le glouton par densité échoue aussi).

---

## 3. Partie 3 — trouver un réglage et le justifier

Avant de mesurer, sur `compromis_10` : que se passe-t-il si le tirage favorise presque toujours le plus grand score ? Et si les dix objets sont presque équiprobables ?

Le seul témoin est {B, C} (poids 6, valeur 10), les sept objets D (poids 3, valeur 1) sont des leurres.
- **Si le tirage choisit presque toujours le plus grand score** : A a la plus forte densité (7/4 = 1,75 contre 5/3 ≈ 1,67), il est pris en premier ; la capacité restante est 2 et plus rien n'est admissible → échec. On s'attend à un taux proche de 0 %.
- **Si les dix objets sont presque équiprobables** : il faut tirer B ou C en premier (2 chances sur 10), puis l'autre parmi 8 candidats admissibles (C et les sept D, A étant exclu) : 2 × 1/10 × 1/8 = 1/40 = 2,5 %. Taux très faible également.

Il faut donc un tirage **biaisé vers les bons objets sans être aveugle** : un compromis, d'où l'intérêt d'une température intermédiaire.

### Question 7 — mesures (graines 101, 202, 303 ; 300 tentatives par graine)

| Réglage | Succès / tentatives (total des 3 graines) | Taux | IC 95 % (Wilson) | Taux exact (théorie) |
|---|---|---|---|---|
| Uniforme | 20 / 900 | 2,2 % | [1,4 % ; 3,4 %] | 2,5 % |
| Glouton par densité (T = 0) | 0 / 900 | 0,0 % | [0,0 % ; 0,4 %] | 0,0 % |
| T = 0,05 | 341 / 900 | 37,9 % | [34,8 % ; 41,1 %] | 38,1 % |
| T = 0,15 | 503 / 900 | 55,9 % | [52,6 % ; 59,1 %] | 56,5 % |
| T = 0,3 | 390 / 900 | 43,3 % | [40,1 % ; 46,6 %] | 43,6 % |
| T = 0,7 | 121 / 900 | 13,4 % | [11,4 % ; 15,8 %] | 14,4 % |
| T = 2,0 | 42 / 900 | 4,7 % | [3,5 % ; 6,2 %] | 5,0 % |

### Question 8 — courbe et analyse

![Taux de succès en fonction de T](resultats/courbe_temperature.png)

La courbe grise est la probabilité exacte (calculée sans hasard) : les mesures la suivent à l'intérieur de leurs intervalles de confiance.

**Meilleur réglage essayé :** **T = 0,15**, avec 503 succès sur 900 soit **55,9 %**, contre 2,2 % pour l'uniforme (≈ 25 fois mieux) et 0 % pour le glouton. (Meilleur réglage *essayé* : le vrai optimum en T peut se situer entre deux valeurs testées ; la probabilité exacte, balayée finement en T, atteint son maximum vers T ≈ 0,16 (≈ 56,6 %), tout près de la valeur testée 0,15.)

**Explication de sa position** (rôle du premier choix, objets encore admissibles au deuxième tirage) :

Le succès exige deux choses, dans l'ordre : (1) que **le premier choix soit B ou C** (si A est pris, le sac est bloqué ; si un D est pris, la valeur 10 devient inatteignable) ; (2) qu'**au deuxième tirage on prenne l'autre** parmi les objets encore admissibles : après B, la capacité restante est 3, A est exclu et il reste C et les sept D. Le taux vaut donc P(1er ∈ {B, C}) × P(bon 2e).

| T | P(1er = A) | P(1er ∈ {B, C}) | P(1er = un D) | P(bon 2e \| B pris) | Produit = taux exact |
|---|---|---|---|---|---|
| 0,05 | 61,9 % | 38,1 % | 0,0 % | 100,0 % | 38,1 % |
| 0,15 | 42,4 % | 57,3 % | 0,4 % | 98,7 % | 56,5 % |
| 0,3 | 34,6 % | 56,8 % | 8,6 % | 76,7 % | 43,6 % |
| 0,7 | 22,1 % | 40,7 % | 37,1 % | 35,4 % | 14,4 % |
| 2,0 | 13,9 % | 27,0 % | 59,1 % | 18,6 % | 5,0 % |

- **T trop petit (0,05)** : le 2e choix est parfait (100 %), mais le 1er choix prend A avec 61,9 % — le sac se bloque ; à la limite T → 0, c'est le glouton et son 0 %.
- **T trop grand (0,7 ; 2)** : on évite A, mais les leurres D deviennent probables au 1er tirage (37 % puis 59 %) et le 2e choix se dilue parmi les 8 candidats (35 % puis 19 %) ; à la limite T → ∞, c'est l'uniforme et ses 2,5 %.
- **T = 0,15** réalise le meilleur équilibre : A est déjà nettement moins favorisé (42,4 %), les D restent quasi exclus (0,4 %), et le 2e choix reste très fiable (98,7 %). Aucune des deux phases n'est sacrifiée, d'où le maximum d'environ 56 %. Le compromis tient à l'écart de densité normalisée : B et C (0,94) sont très proches de A (1), si bien qu'une température modérée suffit à écarter les D (0) sans trop favoriser A.

---

## 4. Approfondissement (facultatif)

Tableau ou fichier CSV de référence : `resultats/approfondissement.csv` (brut, 162 lignes) et `resultats/approfondissement_synthese.csv` (agrégé). Politiques : uniforme, glouton par densité, softmax T = 0,15 (densités normalisées). Cible = ⌈fraction × optimum⌉ calculée en entiers. 3 graines × 300 tentatives.

| Famille | n | Fraction de l'optimum | Cible V | Uniforme | Glouton densité | Softmax T = 0,15 |
|---|---|---|---|---|---|---|
| independante | 12 | 70 % | 86 | 54,3 % | 100,0 % | 80,9 % |
| independante | 12 | 90 % | 110 | 6,3 % | 100,0 % | 16,3 % |
| independante | 12 | 100 % | 122 | 2,0 % | 100,0 % | 4,0 % |
| independante | 24 | 70 % | 211 | 35,9 % | 100,0 % | 98,6 % |
| independante | 24 | 90 % | 271 | 0,0 % | 100,0 % | 13,2 % |
| independante | 24 | 100 % | 301 | 0,0 % | 100,0 % | 0,0 % |
| independante | 48 | 70 % | 410 | 44,8 % | 100,0 % | 97,6 % |
| independante | 48 | 90 % | 527 | 0,0 % | 100,0 % | 3,4 % |
| independante | 48 | 100 % | 585 | 0,0 % | 0,0 % | 0,0 % |
| correlee | 12 | 70 % | 124 | 100,0 % | 100,0 % | 100,0 % |
| correlee | 12 | 90 % | 159 | 53,6 % | 100,0 % | 59,7 % |
| correlee | 12 | 100 % | 176 | 0,9 % | 0,0 % | 2,0 % |
| correlee | 24 | 70 % | 257 | 100,0 % | 100,0 % | 100,0 % |
| correlee | 24 | 90 % | 330 | 76,3 % | 100,0 % | 100,0 % |
| correlee | 24 | 100 % | 366 | 0,1 % | 0,0 % | 5,7 % |
| correlee | 48 | 70 % | 514 | 100,0 % | 100,0 % | 100,0 % |
| correlee | 48 | 90 % | 661 | 70,3 % | 100,0 % | 99,0 % |
| correlee | 48 | 100 % | 734 | 0,0 % | 0,0 % | 0,0 % |

1. **Deux cibles sur la même instance** : plus la cible monte, plus le taux chute. Sur `independante_24` : uniforme 35,9 % → 0,0 % → 0,0 % pour 70 % → 90 % → 100 % ; softmax 98,6 % → 13,2 % → 0,0 %. Sur `correlee_12`, glouton : 100,0 % à 90 % mais 0,0 % à 100 %. Atteindre 100 % de l'optimum exige un sous-ensemble **exact**, bien plus rare qu'un sous-ensemble « assez bon ».
2. **Les trois tailles à fraction d'optimum fixée** : l'effet n'est pas monotone. À 70 %, le softmax est *meilleur* pour n = 24 et 48 que pour n = 12 sur `independante` (80,9 % → 98,6 % → 97,6 %) : avec plus d'objets il existe beaucoup plus de sous-ensembles qui atteignent 70 %. À 90 % sur `independante`, au contraire, l'uniforme passe de 6,3 % à 0,0 % et 0,0 %, et le softmax de 16,3 % à 13,2 % puis 3,4 % : la taille pénalise lorsque la cible est exigeante.
3. **Comparaison des deux familles** : dans `correlee` (valeur = poids + 10) la densité 1 + 10/w ne sépare que les petits objets des grands, et toutes les cibles à 70 % sont atteintes à 100 % par les trois règles ; à 90 % le softmax atteint 100,0 % (n = 24) et 99,0 % (n = 48). À 100 %, le problème devient un « sous-ensemble de somme exacte » : tous les taux tombent entre 0 % et 5,7 %, y compris celui du glouton par densité (0 % partout) : il ne retombe jamais sur la somme exacte. Dans `independante`, la densité est très informative et le glouton par densité atteint 100 % jusqu'à 90 % de l'optimum à n = 48, et même 100 % de l'optimum pour n = 12 et 24 (mais 0 % pour n = 48).
4. **Effet de la taille, conclusion** : on ne peut pas conclure « plus grand = plus difficile ». Les résultats dépendent de la famille et de la fraction visée : plus d'objets donnent plus de solutions faciles (cibles à 70 %) mais noient la solution rare (cibles à 90–100 %). La fraction de l'optimum est le facteur dominant ; la taille n'agit qu'ensuite, et pas toujours dans le même sens. Les comparaisons de familles doivent se faire à fraction fixée, sinon on confond les effets.
5. **Comment interpréter un taux mesuré de 0 %** : c'est « aucun succès sur 900 tentatives », pas « impossible ». Avec 0 succès sur 900, l'intervalle de Wilson à 95 % est [0 ; 0,43 %] : la probabilité par tentative est très probablement inférieure à ~0,4 %. Pour ces instances, la cible est ≤ à l'optimum donc **une solution existe** : un 0 % mesure seulement la rareté. Pour un glouton déterministe, un 0 % est de plus **définitif** : recommencer ne change rien. Pour l'uniforme ou le softmax, le remède est d'augmenter le budget ou de changer la règle.

---

## 5. Lien avec l'IA

En deux phrases : quelle partie du tirage serait réutilisable pour choisir le prochain token d'un modèle de langage, et d'où proviendraient alors les scores ?

La partie réutilisable est **la transformation scores → probabilités → tirage** : le softmax à température T, suivi d'un unique u uniforme parcouru dans les probabilités cumulées (c'est l'échantillonnage par température, éventuellement restreint aux candidats « admissibles », comme top-k ou top-p). Les scores ne viendraient plus d'une qualité calculée à la main (valeur ou densité), mais des **logits** produits par le réseau de neurones pour chaque token du vocabulaire, compte tenu du contexte déjà généré.

---

## 6. Conclusion

Quelle stratégie trouve le plus souvent une solution avec un budget fixé, et dans quelles conditions ? Appuyez chaque affirmation sur un chiffre mesuré.

- **Sur `compromis_10`, le softmax à température intermédiaire gagne** : T = 0,15 réussit 55,9 % des tentatives (503/900) contre 2,2 % pour l'uniforme et 0 % pour le glouton par densité. La courbe en cloche s'explique par un compromis entre éviter le piège (A) et ne pas se disperser sur les leurres (D) ; elle coïncide avec la probabilité exacte.
- **Le glouton est tout ou rien** : 100 % sur `qualite_6` avec la densité, mais 0 % avec la valeur sur la même instance, et 0 % sur `compromis_10` avec la densité. Un glouton déterministe ne profite pas d'un budget plus grand.
- **L'uniforme est robuste mais pauvre** : 83,9 % sur `qualite_6`, 66,9 % sur `cours_3`, mais 2,2 % sur `compromis_10` : dès que les mauvais objets sont nombreux, il se dilue.
- **Quand la cible approche l'optimum, tout s'effondre** : à 100 % de l'optimum le softmax T = 0,15 tombe à 4,0 % (n = 12), 0,0 % (n = 24) sur `independante`, et au mieux 5,7 % sur `correlee`. Il faut alors un budget bien supérieur à 900 tentatives ou un autre algorithme.
- **Limites** : un seul réglage de T (0,15) a été testé sur les instances de l'approfondissement ; ce T optimal pour `compromis_10` n'a aucune raison d'être optimal ailleurs. Les conclusions valent pour les instances fournies et ce budget.

---

## 7. Transparence sur l'usage de l'IA

> Les outils d'IA sont **autorisés**, à condition d'être **déclarés ici en totalité**. Un usage non déclaré est sanctionné. Une déclaration honnête n'est jamais pénalisée en elle-même. Chaque membre doit pouvoir expliquer à l'oral tout le code rendu, y compris celui produit avec une IA.

Cochez une case :

- [ ] Aucun membre du groupe n'a utilisé d'outil d'IA pour ce hackathon.
- [x] Un ou plusieurs membres ont utilisé des outils d'IA, détaillés ci-dessous.

### Outils utilisés

| Membre | Outil (nom, version ou modèle) | Usage (comprendre, concevoir, coder, déboguer, rédiger, traduire…) | Parties concernées (fichiers, fonctions, questions) |
|---|---|---|---|
| Shao41, JadeGreyy, joharyjf | Claude (Anthropic), assistant conversationnel (Claude Sonnet 5.5 sur claude.ai) | Explication de l'énoncé ; conception de l'architecture ; écriture du code (`src/`, `tests/`) ; exécution des expériences ; génération des CSV et de la courbe ; rédaction du README ; rédaction des fichiers `notes/` et des tests de chaque partie | Parties 1, 2 et 3 et approfondissement ; presques toutes les questions |

### Principales invites (prompts)

Copiez les invites les plus importantes, telles qu'elles ont été écrites, en indiquant le membre concerné. Ajoutez le lien de partage de la conversation si l'outil le permet.

1. (Shao41) Demande initiale, en français : Donnez les solutions pour ce projet « en tant qu'expert dans ce domaine », en Python, à trois personnes, après avoir étudié l'énoncé HTML joint ; poser des questions avant ; expliquer clairement l'énoncé.
2. (Shao41) Réponses aux questions de cadrage : livrable = projet (code + README + courbe) ; instances JSON fournies ; bibliothèque standard + matplotlib). Envoi du modèle `RENDU_README.md` et du README du sujet.
3. (JadeGreyy) « Je travaille sur la partie 2 de ce projet, donnez la solution de la partie 2. »
4. (joharyjf) « J'ai déjà cloné le projet, je travaille sur la partie 3 du projet, alors maintenant donnez la solution pour que je puisse avancer » (partie 3).

### Ce que nous avons fait des réponses

| Partie | Repris tel quel | Modifié (comment, pourquoi) | Rejeté (pourquoi) |
|---|---|---|---|
| Code (`src/`, `tests/test_knapsack.py`) | Repris tel quel : écrit par Claude | Aucune modification | Aucun |
| Notes et tests de la partie 1 | Repris tels quels (rédigés par Claude) | Premier commit « mes calculs à la main » : fichier créé avec le modèle vide par erreur, puis remplacé par le fichier complet rédigé avec Claude. Le message de ce commit ne reflète donc pas l'origine du contenu. | Aucun |
| Notes et tests de la partie 2 | Repris tels quels (rédigés par Claude) | Aucune | Aucun |
| Notes et tests de la partie 3 | Repris tels quels (rédigés par Claude) | Aucune | Aucun |
| README | Rédigé par Claude à partir des CSV | En-tête, section 0 et sections 7 à 9 complétées par le groupe | Aucun |

### Comment nous avons vérifié

Chaque membre a lancé les tests de sa partie sur son ordinateur (`python tests/...`) : résultat `OK`. [Jade : à confirmer.] Le leader a vérifié sur GitHub que les trois Pull Requests sont fusionnées sans conflit (12 commits, 3 contributeurs). Vérifications faites par Claude : 20 tests unitaires ; calculs de la partie 1 et de la question 5 recoupés avec le programme ; fréquences du tirage pondéré comparées aux probabilités attendues ; taux mesurés comparés aux probabilités exactes obtenues par énumération (`src/exact.py`) ; optima des instances recalculés par programmation dynamique.

Erreurs ou limites repérées dans les réponses de Claude : (1) une commande Git fausse, `git reset --soft HEAD~2`, alors que le dépôt n'avait que 2 commits (il fallait `HEAD~1`) ; (2) un long bloc PowerShell qui a fait planter le terminal ; Claude a ensuite fourni les fichiers à copier par l'Explorateur ; (3) une erreur de comptage des fichiers de tests (« 5 » annoncés au lieu de 4). Limite du calcul de la probabilité exacte : il réutilise la fonction `probabilites` du solveur, donc il n'est pas indépendant de celle-ci pour cette partie.

---

## 8. Répartition du travail

Répartition réelle, d'après l'historique des commits :

| Membre | Contributions principales (parties, fichiers, fonctions) |
|---|---|
| Shao41 | Création du dépôt, branche `shao/partie1` : `notes/partie1_calculs_cours_3.md` et `tests/test_partie1_exemple.py` ; fusion des trois Pull Requests ; finalisation du README |
| JadeGreyy | Branche `jade/partie2` : `notes/partie2_calculs_question5_qualite6.md` et `tests/test_partie2_exemple.py` |
| [Johary] | Branche `johary/partie3` : `notes/partie3_explication_compromis_10.md` et `tests/test_partie3.py` |

Le code du solveur (`src/`) et les expériences ont été produits avec Claude (voir section 7).

---

## 9. Autres aides

Personnes consultées hors du groupe, sites, documentation, livres :

Énoncé et dépôt du sujet (ISPM, RABOANARY H. A.) ; documentation Python (`random`, `csv`, `unittest`) et matplotlib. Aucune personne extérieure au groupe. Site de GitHub pour le travail en groupe.

---

Nous certifions que ce compte rendu décrit fidèlement le travail du groupe, que la section 7 est complète et que chacun de nous peut expliquer tout le code rendu.

| Membre | Date |
|---|---|
| RAKOTOARIVELO Jean Norrishe Shaomi (Shao41) | 02/12/2026 |
| RAJONSON Tantely Arisata (JadeGreyy) | 02/12/2026 |
| RAZAFINDRAMARO Johary Fifaliana (joharyjf) | 02/12/2026 |
