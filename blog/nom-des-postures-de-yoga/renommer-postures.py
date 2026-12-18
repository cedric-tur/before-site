# -*- coding: utf-8 -*-
"""Renomme des postures du repertoire : nom affiche, slug et fichier photo.

Decision de Cedric, 17 decembre 2026. La mention 'niveau confirme' sort du
repertoire : elle installe une hierarchie entre les pratiquants alors que la
methode se dit accessible, et elle annonce une marche que le classement par
difficulte dement, les 14 variantes portant exactement le niveau de leur
posture de base. Elles deviennent '(variante)', qui dit la seule chose vraie :
la posture existe sous plusieurs formes.

Au passage :
 - Arbre (novice) et Arbre echangeaient leurs slugs, un lien ?posture=arbre
   ouvrait la version novice. Repare.
 - le Bateau du repertoire est en fait une variante, et c'est le Bateau (Midi)
   qui est le Bateau. Les 2 echangent nom, slug et photo.
 - (Lune) sort, il ne parle qu'a Cedric. (Soleil) reste, il est devinable.
 - 1re passe : les 14 'niveau confirme' en '(variante)', Arbre et Bateau
   remis a l'endroit, Deesse (Lune) en (variante), Etoile (Lune) en Etoile.
 - 2e passe : les slugs demi-roue-soleil et demi-roue-en-rotation-2.
 - 3e passe, la table ci-dessous : le Cygne.

Les slugs se remplacent par un motif qui refuse un tiret ou un caractere de mot
de part et d'autre, sinon 'bateau' mangerait 'bateau-midi'. Les 2 sens d'un
echange sont appliques en une seule passe, pour la meme raison.

    python -I renommer-postures.py
"""
import io, os, re, sys
sys.stdout.reconfigure(encoding='utf-8')

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.abspath(os.path.join(ICI, '..', '..'))

# ancien slug -> (nouveau slug, ancien nom affiche, nouveau nom affiche)
R = [
 # 17 decembre 2026, 4e passe : Cedric precise le Cygne. L'ancien 'confirme 2'
 # n'est pas le Cygne de reference mais le demi-pigeon, et c'est l'ancien
 # 'confirme 1' qui prend le nom simple. Le Cygne d'origine reste l'endormi,
 # renomme a la passe precedente.
 ('cygne', 'cygne-demi-pigeon', 'Cygne', 'Cygne (demi-pigeon)'),
 ('cygne-variante', 'cygne', 'Cygne (variante)', 'Cygne'),
]

SLUGS = {a: b for a, b, _, _ in R}
NOMS = {c: d for _, _, c, d in R if c != d}

FICHIERS = [
 'index.html', 'genere/postures.js', 'genere/efficiences.tsv', 'genere/thematiques.md',
 'photo-posture/_liste.tsv',
 'blog/nom-des-postures-de-yoga/noms-sanskrit-par-posture.json',
 'blog/nom-des-postures-de-yoga/efy-par-posture.json',
 'blog/nom-des-postures-de-yoga/index.html',
]

def alt(cles):
    return '|'.join(sorted((re.escape(k) for k in cles), key=len, reverse=True))


def remplace(t):
    """Une seule passe, pour que les 2 sens d'un echange ne se marchent pas dessus.

    PIEGE, paye cher le 17 decembre : 'arbre' et 'bateau' sont a la fois un
    slug, un nom de FAMILLE et un mot francais courant. Un motif qui se
    contente de frontieres de mot transforme 'nava veut dire bateau' en 'nava
    veut dire bateau-variante' et renomme les familles au passage. Chaque
    remplacement exige donc son contexte :
      - un slug entre guillemets, jamais derriere "b": qui porte la famille
      - un slug derriere ?posture= ou dans /photo-posture/<slug>.webp
      - un nom affiche entre guillemets
      - dans un TSV, la colonne attendue et elle seule
    """
    n = 0
    # le slug entre guillemets, hors champ "b" qui porte la famille
    t, k = re.subn(r'(?<!"b":)"(' + alt(SLUGS) + r')"',
                   lambda m: '"' + SLUGS[m.group(1)] + '"', t)
    n += k
    # le slug dans un lien et dans un chemin de photo
    t, k = re.subn(r'(?<=posture=)(' + alt(SLUGS) + r')(?![\w-])',
                   lambda m: SLUGS[m.group(1)], t)
    n += k
    t, k = re.subn(r'(?<=/photo-posture/)(' + alt(SLUGS) + r')(?=\.webp)',
                   lambda m: SLUGS[m.group(1)], t)
    n += k
    # le nom affiche, toujours entre guillemets dans les tables du site
    if NOMS:
        # (?<!"b":) encore : la FAMILLE porte souvent le nom de sa posture de
        # base, et sans cette garde elle suit le renommage.
        t, k = re.subn(r'(?<!"b":)"(' + alt(NOMS) + r')"',
                       lambda m: '"' + NOMS[m.group(1)] + '"', t)
        n += k
    return t, n


def remplace_tsv(t, col_slug, col_noms):
    """Un TSV n'a pas de guillemets : on vise les colonnes, une par une."""
    out, n = [], 0
    for ligne in t.split('\n'):
        c = ligne.split('\t')
        if len(c) > col_slug and c[col_slug] in SLUGS:
            c[col_slug] = SLUGS[c[col_slug]]
            n += 1
        for i in col_noms:
            if len(c) > i and c[i] in NOMS:
                c[i] = NOMS[c[i]]
                n += 1
        out.append('\t'.join(c))
    return '\n'.join(out), n

total = 0
for f in FICHIERS:
    chemin = os.path.join(RACINE, f)
    t = io.open(chemin, encoding='utf-8').read()
    if f.endswith('.tsv'):
        # _liste.tsv : nom, slug, famille, ... , titre | efficiences.tsv : slug, nom, ...
        t2, n = remplace_tsv(t, 1, (0, 7)) if 'liste' in f else remplace_tsv(t, 0, (1,))
    else:
        t2, n = remplace(t)
    if n:
        io.open(chemin, 'w', encoding='utf-8').write(t2)
    print('%-60s %4d' % (f, n))
    total += n

# les photos, par un nom provisoire pour que les echanges croises ne s'ecrasent pas
PH = os.path.join(RACINE, 'photo-posture')
bouges = []
for a, b, _, _ in R:
    src = os.path.join(PH, a + '.webp')
    if os.path.exists(src):
        tmp = os.path.join(PH, '_tmp_' + a + '.webp')
        os.rename(src, tmp)
        bouges.append((tmp, os.path.join(PH, b + '.webp')))
for tmp, dst in bouges:
    if os.path.exists(dst):
        raise SystemExit('la photo %s existe deja, rien de plus n\'est deplace' % dst)
    os.rename(tmp, dst)

print('\n%d remplacements, %d photos renommees' % (total, len(bouges)))
print('Relancer ensuite construire-les-noms.py puis construire-controle.py')
