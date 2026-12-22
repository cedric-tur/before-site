# Arbitrages du 21 décembre 2026, les 7 points de l'annexe

Journal tenu pendant la revalidation. Cédric tranche point par point, j'applique dans les
fichiers source et **je ne régénère pas le document Word** : il a d'autres modifications en
cours et ne veut pas relire 2 fois. Un seul document de relecture sera produit à la fin.

Fichiers touchés : `noms-sanskrit-par-posture.json`, `efy-par-posture.json`,
`recueil-efy.tsv`, `hahoutoff/resumes-par-posture.md`.
Sauvegardes horodatées dans le scratchpad de la session.

**Reste à faire quand il aura fini** : relancer `construire-les-noms.py` SEUL,
vérifier la syntaxe JavaScript d'`index.html`, puis produire le document de relecture
avec `construire-relecture-bleu.py`.

**NE PAS LANCER `construire-efy.py`.** Il reconstruit `efy-par-posture.json` depuis
`blog 4 - tableau des noms.docx` et effacerait les 2 corrections du 21 décembre,
le Trépied et la demi Lune assis, qui ont été posées à la main dans le JSON.
Le tableau Word, lui, n'a pas été modifié.

---

## 1. Trépied : validé

Le nom de l'ouvrage passe de `supta baddha konâsana`, « Angle couché, les jambes liées »,
RFY 10/18, à **`janu parshvatan konâsana`**, « posture agenouillée de l'angle en étirement
latéral », RFY 14/3.

Pourquoi : les lignes 57 et 58 du relevé portent **le même numéro de photo**, 195934. Les
2 noms sont imprimés sur la même page et la mauvaise entrée avait été retenue. La ligne 58
porte la mention « confirmé sur la planche le 16 déc », et c'est le nom que le texte de la
fiche explique déjà, « janu le genou, parsva le côté, kona l'angle ».

La phrase coupée « Before-S a posé le nom » est retirée, Cédric l'ayant déjà supprimée de
son côté : le paragraphe dit déjà que Before-S a posé ce nom.

## 2. Les 2 Triangles : validé

L'échange reste en place. Triangle porte `parivritta trikonâsana`, le triangle en rotation,
Triangle incliné porte `utthita trikonâsana`, le triangle étendu.

Pourquoi : les 2 en-têtes du document disaient l'inverse des 2 textes. Le texte du Triangle
dit « a pour objectif la rotation du buste », celui du Triangle incliné dit « inclinaison
latérale et un bras levé ».

Ajout validé : « utthita veut dire étendu. » en ouverture du texte du Triangle incliné, pour
que les 2 fiches s'ouvrent de la même façon.

Correction de référence : ligne 115 du relevé, `RFY 8/2?` devient **`RFY 8/23`**, chiffre lu
par Cédric sur la planche. Ma remarque sur cette ligne était fausse et je l'ai retirée : la
planche 201605 est une page de **fentes**, ses entrées ne décrivent donc pas le Triangle. La
référence du Triangle reste RFY 8/19, planche `triangle.jpg`.

Découverte utile pour l'article : l'ouvrage numérote les variantes du Triangle de 8/19 à
8/25, et sa « quatrième variante du Triangle » (8/24) est la **Fente triangle** de Before-S,
sa 8/25 la **Fente sur côté**. Une école y lit un triangle, l'autre une fente.

## 3. Grand écart : validé, mon erreur corrigée

Le Grand écart reprend **`supta upavishta konâsana`**, « l'angle assis, couché », et sa
ligne de source repasse de « nom d'usage international » à l'ouvrage (RFY 10/17). Le Hamac
(sangle) garde `supta trivikramâsana`. Le Grand écart (sangle) hérite de sa famille.

Pourquoi j'avais tort : j'avais mis `trivikramâsana` sur les 2, en déduisant la posture
d'une planche, ce qui est interdit. Le nommage de Cédric est cohérent de lui-même :
Grand écart `supta upavishta konâsana`, Grand écart incliné `parivritta upavishta konâsana`,
Hamac `supta trivikramâsana`. Les 2 premiers partagent la racine `upavishta kona`, le
troisième en change. Sa propre phrase le disait : « Hanuman au sol, Trivikrama sur le dos. »

Textes repris : le Grand écart garde tout son Hanuman et gagne l'explication de
`upavishta kona`. Le Hamac perd son ouverture devenue fausse (« supta veut dire couché,
upavista assis et kona l'angle »), son double deux-points, et « On cible la même cible »
devient « On cible la même chose ».

3e écart trouvé en chemin : l'en-tête du Hamac portait « L'ouvrage traduit : l'angle
couché », qui est en fait le nom du **Grand écart**, posture voisine sur la même planche.
L'ouvrage appelle le Hamac `ardha pavanamuktâsana`, ce que la fiche affiche déjà.

## 4. Expire et Inspire : tranché, avec une interdiction nouvelle

Cédric confirme que l'Éveil est bien l'Inspire, son exercice 1. La fiche Expire n'est pas
touchée, elle lui convient.

**CONSIGNE PERMANENTE : ne jamais écrire que l'éveil musculaire Before-S vient du titre
« l'Éveil » de Nil Hahoutoff.** Citer le titre est permis, en faire l'origine du nom de la
méthode ne l'est pas.

Retiré à 3 endroits : la dernière phrase du texte Inspire, le titre de section 2 de
`hahoutoff/resumes-par-posture.md`, et la mémoire `before-s-livre-hahoutoff`, qui
l'affirmait depuis le 16 décembre. L'article du blog 4 était propre.

## 5. Croissant de lune, le mot « banane » : rien ne change

Décision de Cédric : « on garde tout de la banane, ici, c'est cohérent mais pas autre part ». La fiche garde `bananasana` et « la posture de la banane », parce que le texte explique précisément pourquoi ce nom est bancal : la banane se dit `kadalî` en sanskrit, `bananâsana` est une fabrication anglaise à terminaison sanskrit, et c'est pour cela que l'orthographe flotte entre 3 formes.

**Règle qui en découle, à tenir partout ailleurs.** Le mot reste proscrit en communication publique. Il n'est admis que sur cette fiche, et seulement parce qu'il y est expliqué. C'est le même test que la règle 3 sur le sanskrit : admis quand il apprend quelque chose, interdit quand il décore.

Vérification faite le 21 décembre : le mot n'apparaît nulle part ailleurs dans les fichiers publiés, hors la note de travail du relevé (« corps en banane », ligne 128) qui ne sort pas sur le site.

## 6. demi Lune assis : validé

L'entrée de l'ouvrage est rangée : le champ du nom français contenait les références, la
case référence était vide. Désormais sanskrit `ardha paryankâsana en flexion latérale`,
référence RFY 14/31, nom français **vide parce que l'ouvrage n'en donne pas**.

Mon texte soudait 2 entrées de 2 pages différentes en un nom qui n'existe nulle part,
« le déplacement latéral en demi-Lit, ardha paryankâsana ». Les 2 sont maintenant dites
séparément : un sanskrit sans français d'un côté, un français sans sanskrit de l'autre.

**Phrase retirée, déduite d'une planche** : « Le buste se penche franchement sur le côté et
les 2 ischions restent posés. » Aucune source ne la porte. Remplacée par ce que Hahoutoff
écrit de son exercice 25. Si une description du corps doit figurer, elle devra venir de
Cédric.

## 7. Papillon et Étoile : validé, et bhadrâsana ne revient pas

Le croisement est confirmé et dit dans les 2 textes : l'ouvrage donne `târâsana`, « l'Étoile », au **Papillon** (RFY 10/13), et « L'As de coeur » à sa forme penchée. Le nom Étoile de la posture debout est celui de Before-S, qui reçoit `utthita tadâsana` en nom international.

**Sa phrase sur `bhadrâsana` n'est PAS remise.** Je proposais de la restaurer, il refuse : « il y a déjà bcp trop d'informations pour cette posture, sinon on s'y perd ». La fiche porte déjà 4 noms, un 5e la noierait.

**À retenir au-delà de cette fiche** : sur une posture déjà riche en noms, ajouter un nom vrai peut coûter plus qu'il ne rapporte. Le critère n'est pas « est-ce exact » mais « le lecteur s'y retrouve-t-il ».
