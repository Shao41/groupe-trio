# Partie 1 : calculs sur cours_3 (K = 6, V = 10)

> Ce fichier a été rédigé avec l'aide de Claude (déclaré en section 7 du README).
> Objets : A (poids 4, valeur 7), B (poids 3, valeur 5), C (poids 3, valeur 5).

## Question 1 : verdict du validateur

| Ensemble | Poids     | Valeur     | Verdict  | Raison                                           |
| -------- | --------- | ---------- | -------- | ------------------------------------------------ |
| {A, B}   | 4 + 3 = 7 | 7 + 5 = 12 | Invalide | poids 7 > K = 6 (la valeur 12 serait suffisante) |
| {A}      | 4         | 7          | Invalide | poids 4 ≤ 6 mais valeur 7 < V = 10               |
| {B, C}   | 3 + 3 = 6 | 5 + 5 = 10 | Valide   | poids 6 ≤ 6 et valeur 10 ≥ 10                    |

Le seul témoin est donc {B, C}.

## Prédiction de la probabilité de succès (tirage uniforme)

Au premier tirage, les trois objets tiennent dans le sac (poids 4, 3 et 3, tous ≤ 6) :
chacun a la probabilité 1/3.

- Si A est tiré (1/3) : il reste 6 − 4 = 2 de place. B et C pèsent 3 > 2, donc
  aucun candidat. Valeur 7 < 10 : échec.
- Si B est tiré (1/3) : il reste 3 de place. A (poids 4) ne rentre plus, C rentre.
  C est le seul candidat, donc tiré avec probabilité 1. Valeur 10 ≥ 10 : succès.
- Si C est tiré (1/3) : même raisonnement avec B : succès.

P(succès) = 1/3 × 0 + 1/3 × 1 + 1/3 × 1 = 2/3, soit environ 66,7 %.

Mesure du programme (3 graines × 300 tentatives) : 602 / 900 = 66,9 %.
L'écart avec la prédiction est de 0,2 point, compatible avec le hasard
(écart-type d'environ 1,6 point sur 900 essais).

## Pourquoi le solveur renvoie INCONNU et pas NON

Une tentative aléatoire n'explore qu'un seul chemin parmi toutes les décisions
possibles. Si toutes les tentatives échouent, on ne peut pas prouver qu'aucune
solution n'existe : la solution a peut-être été manquée.

- On peut conclure : « aucune solution trouvée avec ce budget ».
- On ne peut pas conclure : « il n'existe aucune solution ».

Sur impossible_3 (V = 11), le solveur répond INCONNU. On sait que c'est
impossible parce que le meilleur possible vaut 10 (donné par le sujet), pas
parce que le solveur l'a prouvé.
