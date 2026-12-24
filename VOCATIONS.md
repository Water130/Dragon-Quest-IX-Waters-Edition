[← Accueil](FRANCAIS.md) · [English](VOCATIONS-EN.md) · [Installation](INSTALL.md#français) · [Nouveautés](CHANGELOG.md#français)

[Butins et vol](BUTIN.md) · [Recettes](RECETTES.md) · [Boutique VPC](VPC.md) · [Réputation](VPC.md#rep) · [Invités](VPC.md#vip)

# Les douze vocations · Water’s Edition

**v0.11.10 · Build 142**

Une double vocation compte pour **un seul personnage**. Seuls les membres permanents qui participent au combat déterminent le [palier de difficulté](CHANGELOG.md#équilibrage-des-ennemis). Les invités sont exclus.

[Duos](#duos) · [Passifs](#passifs) · [Armes](#armes) · [Compétences](#compétences) · [Sorts](#sorts) · [Statistiques](#statistiques)

## Duos

Choisis deux vocations différentes par personnage. **La principale garde toute son EXP.** La secondaire reçoit en plus la moitié de cette EXP à chaque victoire et apporte **25 % de chacune de ses caractéristiques naturelles** à son niveau actuel. Chaque gain est arrondi à l’entier inférieur. Les deux vocations conservent leurs propres niveaux.

Pour 101 EXP, la barre verte avance de 101 et la bleue de 50. Quand la secondaire monte de niveau, la fiche indique les gains réels du personnage après application des 25 %.

Dans **Sorts et aptitudes → Reconversion**, choisis le personnage, puis **Changer de vocation**. Le père Blaise propose les mêmes services à l’Abbaye une fois de retour. Le Célestien connaît Reconversion dès l’ouverture du service. Les compagnons l’apprennent avec 10 points en Instruction chez le Sage.

- **Vocation principale** permet aussi de permuter les rôles en choisissant la secondaire actuelle.
- **Vocation secondaire** permet d’en choisir une ou de la retirer en la sélectionnant à nouveau.
- **Réinitialiser une vocation** rend gratuitement les points d’un arbre choisi avec **← / →**. Un arbre commun est réinitialisé pour toutes les vocations du personnage. Retire d’abord les équipements qui dépendent de sa maîtrise. La réserve ne peut pas dépasser 2 600 points. Les sorts et les aptitudes des parchemins restent acquis.

**Que deviennent les PV et les PM lors d’une permutation ?** Reconversion conserve la proportion restante de chaque jauge. En test, un Guerrier à 87/96 PV et 22/45 PM est passé à 52/57 PV et 13/26 PM en Paladin. En redevenant Guerrier, il a retrouvé ses 87 PV et 22 PM, même après avoir sauvegardé et rechargé sa partie. Les dégâts reçus et les PM dépensés restent pris en compte.

### Six idées pour jouer les douze vocations

Chaque duo peut maximiser ses arbres avec les **900 points** des deux vocations au niveau 99. Chaque arbre commun ne coûte qu’une fois 100 points.

| Duo | Style de jeu | Coût total |
| --- | --- | --- |
| Guerrier / Paladin | Le Guerrier attire les coups et possède la meilleure résistance physique. Le Paladin a le plus de PV et protège le groupe de la magie de zone. | 700 |
| Voleur / Ranger | Le Voleur agit tôt pour dérober le butin. Passe au Ranger pour gagner en force et profiter de la meilleure adresse du jeu à distance. | 700 |
| Artiste martial / Gladiateur | L’Artiste martial est le plus rapide et peut riposter après une esquive. Le Gladiateur reste le plus fort pour frapper une cible lourdement protégée. | 800 |
| Mage / Armagicien | Le Mage conserve la meilleure puissance magique. L’Armagicien exploite cette magie au corps à corps et joue sur les faiblesses élémentaires. | 900 |
| Prêtre / Sage | Le Prêtre reste le meilleur soigneur. Avec autant de magie offensive que de soins magiques, le Sage peut attaquer et soigner à tour de rôle. | 800 |
| Troubadour / Sommité | Le Troubadour prolonge les améliorations du groupe. Le charme de la Sommité augmente les dégâts de ses spectacles et peut faire perdre un tour aux ennemis. | 700 |

## Passifs

Les deux passifs sont actifs. Si un coup de grâce devient disponible, choisis celui de l’une des deux vocations. Les deux partagent une seule charge. Annuler la sélection la conserve.

| Vocation | Effet en combat |
| --- | --- |
| Guerrier | Poids de ciblage +20 %. Dégâts physiques reçus −10 %. |
| Paladin | Tant qu’un Paladin est en vie, les sorts et souffles de zone infligent 8 % de dégâts en moins à toute l’équipe. Plusieurs Paladins ne cumulent pas cet effet. |
| Voleur | Poids de ciblage −15 %. Chances de Fauche ×1,25 par objet, plafonnées à 100 %. |
| Ranger | L’arc et le boomerang ignorent l’esquive naturelle. Les parades et les immunités restent possibles. Seul l’arc reçoit le bonus de dégâts du Ranger. |
| Artiste martial | Esquive +5 points de pourcentage. Après avoir esquivé une attaque individuelle au contact, riposte à demi-puissance une fois par tour au maximum. |
| Gladiateur | Les attaques physiques individuelles ignorent 10 % de la défense. Les métaux gardent leurs règles spéciales. |
| Mage | Chaque sort offensif a 15 % de chances d’infliger 50 % de dégâts supplémentaires sur le même impact. Un seul tirage par sort, hors Abracadoubla. |
| Armagicien | Les attaques physiques ajoutent 20 % de la puissance magique, répartis entre les coups prévus. Un coup manqué perd sa part. |
| Prêtre | Un soin individuel rend aussi la moitié du montant à l’autre allié vivant au plus faible pourcentage de PV. Pour Soins complets, le calcul se fait sur les PV réellement rendus. |
| Sage | Risque de subir Antimagie ou Confusion divisé par deux. |
| Troubadour | Les bonus temporaires de caractéristiques sur les alliés durent un tour de plus. Les relancer renouvelle leur durée. |
| Sommité | Séduction de base de 10 %. Au-delà de 100 de charme, gain progressif de 3 points par tranche de 100, jusqu’à 25 % à 600. Chaque point au-delà ignore 0,1 % de résistance. Les immunités restent en vigueur. |

Le poids de ciblage intervient quand l’ennemi choisit au hasard une cible individuelle. Un Guerrier/Voleur a un poids de 105 pour une base de 100. Les provocations et les attaques de zone conservent leurs règles.

### Vol et butin

Une fois apprise, Fauche reste accessible dans toutes les vocations. Elle tente séparément les deux objets du monstre, avec des chances de base doublées. Tu peux obtenir les deux en une action. Après un seul succès, n’importe quel équipier qui connaît Fauche peut retenter l’autre objet. Chaque emplacement ne peut être volé qu’une fois sur ce monstre.

Chaque ennemi ordinaire vaincu et éligible donne aussi un tirage de butin, même après un double vol. Le jeu tente le rare puis, en cas d’échec, le commun, avec des taux doublés. Cela donne au plus un objet par tirage, dans la limite de huit entrées. Les fuyards sont exclus. Le parchemin du Voleur conserve son tirage par groupe avec un taux doublé.

## Armes

Les deux vocations donnent accès à leurs armes et armures. Une arme supplémentaire est utilisable sans investir de points, mais seul un arbre permet d’en apprendre les techniques. À 100 points, la maîtrise universelle reste valable après une reconversion. Les manuels de vocation peuvent aussi reconnaître la secondaire.

| Vocation | Trois arbres d’armes | En plus, sans arbre | Prédilection +5 % |
| --- | --- | --- | --- |
| Guerrier | Épée, Lance, Hache | Masse | Épée |
| Paladin | Lance, Hache, Masse | Épée | Lance |
| Voleur | Poignard, Boomerang, Arc | Griffes | Poignard |
| Ranger | Griffes, Boomerang, Arc | Poignard | Arc |
| Artiste martial | Bâton, Griffes, Éventail | Hache, Masse | Bâton, Griffes |
| Gladiateur | Griffes, Hache, Masse | Bâton, Éventail | Hache |
| Mage | Poignard, Baguette, Bâton | Fouet | Baguette |
| Armagicien | Épée, Fouet, Arc | Poignard, Baguette | Épée, Fouet |
| Prêtre | Lance, Baguette, Masse | — | Masse |
| Sage | Poignard, Baguette, Bâton | Masse | Baguette |
| Troubadour | Épée, Fouet, Éventail | Poignard, Boomerang, Arc | Éventail |
| Sommité | Fouet, Éventail, Boomerang | Poignard, Arc | Boomerang |

Chaque affinité ajoute **5 % de dégâts** aux attaques et techniques de l’arme équipée. Les bonus s’additionnent dans les deux sens du duo. **Guerrier/Armagicien** obtient +10 % à l’épée. **Mage/Sage** obtient +10 % à la baguette, y compris sur les sorts offensifs. Les soins restent inchangés.

<details>
<summary>Comparer les arbres d’armes du jeu d’origine et du mod</summary>

| Vocation | Jeu d’origine | Water’s Edition |
| --- | --- | --- |
| Guerrier | Épée, Lance, Poignard, Bouclier | Épée, Lance, Hache, Bouclier |
| Paladin | Masse, Lance, Baguette, Bouclier | Lance, Hache, Masse, Bouclier |
| Voleur | Poignard, Épée, Griffes, Mains nues | Poignard, Boomerang, Arc, Mains nues |
| Ranger | Boomerang, Hache, Arc, Mains nues | Griffes, Boomerang, Arc, Mains nues |
| Artiste martial | Griffes, Bâton, Éventail, Mains nues | Bâton, Griffes, Éventail, Mains nues |
| Gladiateur | Hache, Masse, Épée, Mains nues | Griffes, Hache, Masse, Mains nues |
| Mage | Baguette, Poignard, Fouet, Bouclier | Poignard, Baguette, Bâton, Bouclier |
| Armagicien | Arc, Épée, Baguette, Bouclier | Épée, Fouet, Arc, Bouclier |
| Prêtre | Lance, Baguette, Bâton, Bouclier | Lance, Baguette, Masse, Bouclier |
| Sage | Baguette, Arc, Boomerang, Bouclier | Poignard, Baguette, Bâton, Bouclier |
| Troubadour | Épée, Fouet, Éventail, Bouclier | Épée, Fouet, Éventail, Bouclier |
| Sommité | Éventail, Fouet, Boomerang, Bouclier | Fouet, Éventail, Boomerang, Bouclier |

</details>

## Compétences

Chaque famille d’armes figure dans les arbres de trois vocations. À ses trois armes, chaque vocation ajoute le bouclier ou les mains nues et un arbre unique. Les coûts d’origine s’appliquent à nouveau. Fauche et Reconversion restent gratuites. Autographe demande de l’or. Tension et Accompagnement restent à 0 PM.

| Vocation | 4ᵉ arbre | Arbre unique | Première aptitude | Points | PM |
| --- | --- | --- | --- | --- | --- |
| Guerrier | Bouclier | Courage | Bouclier humain | 8 | 0 |
| Paladin | Bouclier | Vertu | Hérixe | 4 | 0 |
| Voleur | Mains nues | Coup de main | Fauche | 10 | 0 |
| Ranger | Mains nues | Robustesse | Mot juste | 4 | 2 |
| Artiste martial | Mains nues | Concentration | Cri de guerre | 4 | 0 |
| Gladiateur | Mains nues | Cran | Grosse claque | 10 | 1 |
| Mage | Bouclier | Sorcellerie | Antisort | 8 | 5 |
| Armagicien | Bouclier | Puissance | Pyroforce | 4 | 4 |
| Prêtre | Bouclier | Foi | Divination | 8 | 0 |
| Sage | Bouclier | Instruction | Reconversion | 10 | 0 |
| Troubadour | Bouclier | Dextérité | Solo d’enfer | 4 | 2 |
| Sommité | Bouclier | Quelque chose en plus | Autographe | 10 | 0 |

### Points disponibles et plafond

Du niveau 2 au niveau 99, chaque vocation rapporte **4 ou 5 points par niveau**. Sur l’écran de répartition, appuie sur **L ou R** avant de commencer à investir pour changer de page. Le plafond de chaque arbre vaut **10 + 1,8 × le niveau de la vocation affichée**, arrondi à l’entier inférieur et limité à 100. Les points déjà investis au-delà du plafond restent acquis. Tu peux garder les autres en réserve.

| Niveau | Cumul d’origine | Cumul du mod | Plafond par arbre |
| --- | --- | --- | --- |
| 1 | 0 | 0 | 11 |
| 2 | 0 | 5 | 13 |
| 10 | 12 | 41 | 28 |
| 20 | 38 | 87 | 46 |
| 30 | 72 | 133 | 64 |
| 40 | 108 | 179 | 82 |
| 49 | 132 | 220 | 98 |
| 50 | 134 | 225 | 100 |
| 65 | 154 | 294 | 100 |
| 99 | 200 | 450 | 100 |

### Dégâts de cinq techniques

La valeur ci-dessous alimente la courbe de dégâts. La tension, les résistances et la variation aléatoire affectent le résultat.

| Technique | Valeur utilisée | PM |
| --- | --- | --- |
| Tir de lumière | Adresse | 14 |
| Lancer étoilé | Adresse + ½ puissance magique | 6 |
| Main de dieu | Force + ½ agilité | 14 |
| Solo d’enfer | Charme ×1,1 | 0 |
| Soirée disco | Charme ×1,1 | 15 |

Solo d’enfer atteint sa base maximale de 250 à 655 de charme. Soirée disco atteint 700 à 682 de charme. La puissance magique n’intervient plus dans ces deux calculs.

## Sorts

Un sort appris reste disponible quand tu changes de vocation. Chaque vocation enseigne ses sorts à son propre niveau. La principale et la secondaire utilisent les mêmes seuils. Si le niveau requis a déjà été dépassé sur une ancienne partie, équipe la vocation en secondaire pour récupérer les sorts manquants.

### Les dix sorts ajoutés

| Sort | Vocation et niveau | Cible | PM | Valeur utilisée |
| --- | --- | --- | --- | --- |
| Éclair | Prêtre 8 | Un ennemi | 5 | Magie offensive |
| Superéclair | Prêtre 30 | Un groupe | 14 | Magie offensive |
| Mégaéclair | Prêtre 55 | Tous | 32 | Magie offensive |
| Vent émeraude | Prêtre 68 | Tous | 40 | La plus haute des deux magies + ½ de l’autre |
| Crame | Mage 10 | Un groupe | 6 | Magie offensive |
| Supercrame | Mage 34 | Tous | 16 | Magie offensive |
| Fournaise | Mage 66 | Tous | 38 | Magie offensive |
| Pluie de météorites | Sage 46 | Tous | 26 | Magie offensive + ½ soins magiques |
| Météore | Sage 72 | Tous | 44 | Magie offensive + ½ soins magiques |
| Ultratornade | Sommité 64 | Tous | 38 | Magie offensive + ½ soins magiques |

En anglais, Gigatornade et Ultratornade s’appellent toutes deux **Kaswooshle**. Le Troubadour apprend Gigatornade au niveau 54 et la Sommité au niveau 58 pour 36 PM. Seule la Sommité apprend Ultratornade au niveau 64 pour 38 PM. Le Ranger n’enseigne plus la famille Tornade.

### Tous les sorts par vocation

Chaque entrée indique le **niveau** suivi du sort et du coût de base en PM entre parenthèses. « Tous » signifie tous les PM restants. Toutes les vocations peuvent utiliser les sorts appris ailleurs.

| Vocation | Niveau et sort (PM) |
| --- | --- |
| Guerrier | Aucun sort par niveau |
| Paladin | **2** Protection (3) · **7** Premiers secours (2) · **10** Sortallège (3) · **20** Soins partiels (4) · **26** Mégaprotection (6) · **28** Barrière magique (6) · **33** Kamikaze (1) · **46** Conjuration (Tous) |
| Voleur | **4** Antipoison (2) · **9** Premiers secours (2) · **12** Évac’ (3) · **16** Accéléro (2) |
| Ranger | **3** Passage sûr (2) · **4** Antipoison (2) · **7** Évac’ (3) · **10** Premiers secours (2) · **12** Isolation (4) · **16** Stimulation (2) · **18** Cocorico (2) · **22** Soins partiels (4) · **24** Rappel (8) · **26** Superisolation (8) · **34** Soins avancés (8) |
| Artiste martial | Aucun sort par niveau |
| Gladiateur | Aucun sort par niveau |
| Mage | **1** Flamme (2) · **4** Superaccéléro (4) · **6** Glace (3) · **7** Altération (4) · **8** Évac’ (3) · **10** Crame (6) · **11** Bang (5) · **13** Passage sûr (2) · **16** Superglace (8) · **19** Confusion (5) · **21** Réflexion (4) · **25** Mégaltération (8) · **28** Superbang (10) · **30** Superflamme (6) · **33** Décuplo (8) · **34** Supercrame (16) · **40** Mégaglace (20) · **42** Ramollo (8) · **47** Mégabang (24) · **53** Mégaflamme (18) · **64** Gigaflamme (34) · **66** Fournaise (38) · **68** Gigaglace (36) |
| Armagicien | **2** Illusion (5) · **5** Altération (4) · **8** Torpeur (3) · **10** Décéléro (3) · **12** Superaccéléro (4) · **14** Antimagie (3) · **16** Mégaltération (8) · **20** Confusion (5) · **24** Superdécéléro (5) · **28** Mégatorpeur (8) · **31** Superconfusion (10) · **39** Décuplo (8) |
| Prêtre | **1** Premiers secours (2) · **3** Antipoison (2) · **6** Torpeur (3) · **8** Protection (3) · **8** Éclair (5) · **11** Cocorico (2) · **14** Isolation (4) · **16** Soins partiels (4) · **18** Rappel (8) · **20** Kill (5) · **22** Stimulation (2) · **30** Superéclair (14) · **31** Soins avancés (8) · **34** Superkill (10) · **38** Multisoin (16) · **43** Superisolation (8) · **47** Soins complets (24) · **55** Mégakill (20) · **55** Mégaéclair (32) · **65** Omnisoin (128) · **68** Vent émeraude (40) |
| Sage | **2** Premiers secours (2) · **2** Élec (3) · **5** Antipoison (2) · **5** Évac’ (3) · **8** Bang (5) · **13** Intervention divine (4) · **15** Superélec (7) · **16** Soins partiels (4) · **20** Rappel (8) · **24** Multisoin (16) · **27** Superbang (10) · **30** Mégaprotection (6) · **33** Soins avancés (8) · **38** Barrière magique (6) · **43** Mégaélec (20) · **45** Résurrection (15) · **46** Pluie de météorites (26) · **48** Mégabang (24) · **66** Gigabang (38) · **70** Gigaélec (34) · **72** Météore (44) · **78** Explosion magique (Tous) |
| Troubadour | **3** Premiers secours (2) · **8** Glace (3) · **10** Évac’ (3) · **12** Tornade (3) · **16** Superglace (8) · **21** Soins partiels (4) · **24** Rappel (8) · **30** Supertornade (8) · **36** Mégatornade (22) · **54** Gigatornade (36) |
| Sommité | **4** Premiers secours (2) · **11** Tornade (3) · **18** Réflexion (4) · **23** Soins partiels (4) · **36** Supertornade (8) · **45** Mégatornade (22) · **58** Gigatornade (36) · **64** Ultratornade (38) |

### Élec ou Éclair

Le Sage enseigne les ténèbres et le Prêtre la foudre. Les sept sorts utilisent uniquement la puissance magique offensive. Voici les dégâts de base **par ennemi** pour un Prêtre 99 / Sage 99 avec 345 en magie et 475 en soins, avant équipement, bonus d’arbre, résistances, tension et variation aléatoire.

| Sort | Vocation et niveau | Cible | PM | Dégâts |
| --- | --- | --- | --- | --- |
| Élec | Sage 2 | Un ennemi | 3 | 58 |
| Éclair | Prêtre 8 | Un ennemi | 5 | 85 |
| Superélec | Sage 15 | Un ennemi | 7 | 118 |
| Superéclair | Prêtre 30 | Un groupe | 14 | 159 |
| Mégaélec | Sage 43 | Un ennemi | 20 | 244 |
| Mégaéclair | Prêtre 55 | Tous | 32 | 273 |
| Gigaélec | Sage 70 | Un ennemi | 34 | 389 |

Face à deux ennemis de même résistance, Mégaéclair atteint environ 546 dégâts cumulés. Sur une seule cible, Gigaélec reste le plus puissant.

## Statistiques

Valeurs naturelles au **niveau 99** avant équipement, graines, bonus d’arbre et vocation secondaire. Pour obtenir les statistiques d’un duo au niveau 99, ajoute à chaque valeur de la principale le quart de la valeur de la secondaire, arrondi à l’entier inférieur.

### Water’s Edition

| Vocation | PV | PM | Force | Résistance | Agilité | Adresse | Charme | Magie | Soins |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Guerrier | 570 | 325 | 404 | 400 | 78 | 111 | 89 | 0 | 0 |
| Paladin | 600 | 410 | 354 | 360 | 73 | 9 | 116 | 270 | 164 |
| Voleur | 510 | 350 | 299 | 241 | 470 | 460 | 58 | 0 | 81 |
| Ranger | 510 | 374 | 340 | 241 | 264 | 520 | 61 | 0 | 200 |
| Artiste martial | 540 | 285 | 399 | 245 | 500 | 255 | 120 | 0 | 0 |
| Gladiateur | 540 | 310 | 500 | 322 | 124 | 256 | 90 | 0 | 0 |
| Mage | 390 | 579 | 176 | 162 | 401 | 304 | 155 | 440 | 0 |
| Armagicien | 540 | 400 | 385 | 243 | 173 | 110 | 185 | 320 | 0 |
| Prêtre | 420 | 540 | 285 | 204 | 312 | 206 | 146 | 270 | 400 |
| Sage | 480 | 700 | 243 | 202 | 218 | 57 | 235 | 300 | 300 |
| Troubadour | 480 | 450 | 360 | 237 | 400 | 350 | 300 | 230 | 195 |
| Sommité | 510 | 478 | 320 | 205 | 361 | 259 | 420 | 270 | 318 |

### Jeu européen d’origine

| Vocation | PV | PM | Force | Résistance | Agilité | Adresse | Charme | Magie | Soins |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Guerrier | 570 | 86 | 404 | 400 | 78 | 111 | 89 | 0 | 0 |
| Paladin | 600 | 175 | 354 | 360 | 73 | 9 | 116 | 0 | 164 |
| Voleur | 510 | 132 | 299 | 241 | 410 | 402 | 58 | 0 | 81 |
| Ranger | 510 | 229 | 305 | 241 | 264 | 500 | 61 | 0 | 200 |
| Artiste martial | 540 | 38 | 399 | 245 | 500 | 255 | 120 | 0 | 0 |
| Gladiateur | 540 | 41 | 500 | 322 | 124 | 256 | 90 | 0 | 0 |
| Mage | 390 | 364 | 96 | 162 | 401 | 304 | 155 | 400 | 0 |
| Armagicien | 540 | 226 | 351 | 243 | 173 | 110 | 185 | 282 | 0 |
| Prêtre | 420 | 315 | 201 | 204 | 312 | 206 | 146 | 0 | 400 |
| Sage | 480 | 500 | 202 | 202 | 218 | 57 | 235 | 237 | 208 |
| Troubadour | 480 | 179 | 246 | 237 | 359 | 304 | 245 | 161 | 195 |
| Sommité | 510 | 220 | 148 | 205 | 361 | 259 | 300 | 77 | 318 |

[Retour aux duos](#duos) · [Historique](CHANGELOG.md#français)
