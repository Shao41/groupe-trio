# Partie 2 : calculs (question 5 et qualite_6)

> Ce fichier a été rédigé avec l'aide de Claude (déclaré en section 7 du README).

## Question 5 : cours_3, densités brutes, T = 0,10

Objets : A (poids 4, valeur 7), B (poids 3, valeur 5), C (poids 3, valeur 5).

Densités (valeur ÷ poids) : A = 7/4 = 1,75 ; B = C = 5/3 ≈ 1,6667.
Le meilleur score vaut m = 1,75.

Pour chaque objet : a = exp((q − m) / T).

- a(A) = exp(0) = 1
- a(B) = a(C) = exp((1,6667 − 1,75) / 0,10) = exp(−0,8333) ≈ 0,4346

Somme des a = 1 + 0,4346 + 0,4346 = 1,8692.

| Objet | Densité q | a | Probabilité P = a / somme | Cumul |
|---|---|---|---|---|
| A | 1,7500 | 1,0000 | 0,5350 | 0,5350 |
| B | 1,6667 | 0,4346 | 0,2325 | 0,7675 |
| C | 1,6667 | 0,4346 | 0,2325 | 1,0000 |

La somme des probabilités vaut 1.

### Quel objet est tiré pour u = 0,60 ?

On cherche le premier objet dont le cumul **dépasse strictement** 0,60.
- Cumul de A = 0,5350, qui ne dépasse pas 0,60.
- Cumul de B = 0,7675, qui dépasse 0,60.

L'objet tiré est **B**.

## Prévision pour qualite_6 (avant exécution)

Objets : un gros (poids 9, valeur 19) et cinq petits (poids 2, valeur 5).
Capacité K = 10, cible V = 25. Le seul témoin est « les cinq petits »
(poids 10, valeur 25).

- **Glouton par valeur** : il prend le gros objet en premier (19 > 5).
  Il reste 1 de place, aucun petit (poids 2) ne rentre. Valeur 19 < 25 :
  échec à chaque tentative. Taux prévu : 0 %.
- **Glouton par densité** : un petit vaut 5/2 = 2,5 par unité de poids, le gros
  vaut 19/9 ≈ 2,11. Il prend donc un petit, puis encore des petits ; le gros
  (poids 9) ne rentre plus dès le premier petit pris. Au bout de cinq petits :
  poids 10, valeur 25. Succès à chaque tentative. Taux prévu : 100 %.
- **Uniforme** : le gros est tiré en premier avec la probabilité 1/6 (échec) ;
  sinon un petit est tiré et le sac se remplit avec les petits (succès).
  Probabilité de succès : 5/6 ≈ 83,3 %.

## Mesures du programme (3 graines × 300 tentatives = 900)

| Politique | Succès / tentatives | Taux | Taux exact |
|---|---|---|---|
| Uniforme | 755 / 900 | 83,9 % | 83,3 % |
| Glouton par valeur | 0 / 900 | 0 % | 0 % |
| Glouton par densité | 900 / 900 | 100 % | 100 % |

Les prévisions sont confirmées. Un glouton est déterministe : son taux vaut
toujours 0 % ou 100 %, et refaire des tentatives n'apporte rien.

