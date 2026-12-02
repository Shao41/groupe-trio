# Partie 3 : pourquoi une température intermédiaire gagne sur compromis_10

> Ce fichier a été rédigé avec l'aide de Claude (déclaré en section 7 du README).

## L'instance

compromis_10 contient dix objets : A (poids 4, valeur 7), B et C (poids 3,
valeur 5) et sept objets D (poids 3, valeur 1). La capacité est K = 6 et la
cible V = 10. Le **seul témoin** est {B, C} (poids 6, valeur 10).

## Prévision avant de mesurer

- **Tirage presque toujours sur le plus grand score** (glouton) : A a la
  meilleure densité (1,75 contre 1,67), il est pris en premier. Il reste 2 de
  place et plus rien n'entre : échec à chaque fois. Taux prévu : 0 %.
- **Dix objets presque équiprobables** (uniforme) : il faut tirer B ou C en
  premier (2 chances sur 10), puis l'autre parmi les 8 candidats restants
  (C et les sept D ; A ne rentre plus) : 2 × 1/10 × 1/8 = 1/40 = 2,5 %.

## Ce qu'il faut pour réussir

1. Le **premier choix** doit être B ou C. Si c'est A, le sac est bloqué. Si
   c'est un D, la valeur 10 devient inatteignable.
2. Le **deuxième choix** doit être l'autre objet parmi B et C. Après B, il
   reste 3 de place : A est exclu, il reste C et les sept D.

Taux de succès = P(1er choix dans {B, C}) × P(bon 2e choix).

| T | P(1er = A) | P(1er dans {B, C}) | P(1er = un D) | P(bon 2e) | Taux exact |
|---|---|---|---|---|---|
| 0,05 | 61,9 % | 38,1 % | 0,0 % | 100,0 % | 38,1 % |
| 0,15 | 42,4 % | 57,2 % | 0,4 % | 98,7 % | 56,5 % |
| 0,30 | 34,6 % | 56,8 % | 8,6 % | 76,7 % | 43,6 % |
| 0,70 | 22,1 % | 40,7 % | 37,1 % | 35,4 % | 14,4 % |
| 2 | 13,9 % | 27,0 % | 59,1 % | 18,6 % | 5,0 % |

- **T trop petit (0,05)** : le deuxième choix est parfait, mais A est pris
  au premier tirage dans 61,9 % des cas et bloque le sac.
- **T trop grand (0,7 et 2)** : A est évité, mais les leurres D deviennent
  probables au premier tirage, et le deuxième choix se dilue.
- **T = 0,15** : A est moins favorisé, les D restent presque exclus et le
  deuxième choix reste fiable. C'est le meilleur équilibre essayé.

## Mesures (3 graines × 300 tentatives = 900 par réglage)

| Réglage | Succès / tentatives | Taux mesuré | Taux exact |
|---|---|---|---|
| Uniforme | 20 / 900 | 2,2 % | 2,5 % |
| Glouton par densité (T = 0) | 0 / 900 | 0,0 % | 0,0 % |
| T = 0,05 | 341 / 900 | 37,9 % | 38,1 % |
| T = 0,15 | 503 / 900 | 55,9 % | 56,5 % |
| T = 0,30 | 390 / 900 | 43,3 % | 43,6 % |
| T = 0,70 | 121 / 900 | 13,4 % | 14,4 % |
| T = 2 | 42 / 900 | 4,7 % | 5,0 % |

Le meilleur réglage essayé est **T = 0,15** (55,9 %), soit environ 25 fois
mieux que l'uniforme. La courbe `resultats/courbe_temperature.png` montre une
cloche : les mesures suivent la probabilité exacte, calculée sans hasard
par `src/exact.py`.
