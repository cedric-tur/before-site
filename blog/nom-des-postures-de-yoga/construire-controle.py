# -*- coding: utf-8 -*-
"""Tableau de controle des 121 postures, pour la relecture de Cedric.

Ce que la fiche affiche aujourd'hui vient de la table par FAMILLE : 2 postures
d'une meme famille y partagent le meme texte, meme quand l ouvrage les nomme
autrement. Le tableau sort donc, pour chaque posture :
  - ce qui s'affiche aujourd'hui,
  - ce que je propose d'afficher, une ligne par posture,
  - la colonne nom EFY, qui n'existait nulle part dans la fiche.

Les noms sanskrit valides le 17 decembre ne sont PAS remplaces par ceux du
tableau arbitre : ils ne bougent que la ou le tableau donne a la variante un
nom different de celui de la posture de base de sa famille.

Sortie : _controle-121-postures.tsv, ouvrable dans Excel.
"""
import io, re, json, csv, unicodedata, docx

W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'

def brut(p):
    o = []
    for r in p._p.iter(W + 'r'):
        for e in r:
            n = e.tag.split('}')[1]
            if n == 'br':
                o.append(' ')
            elif n == 't':
                o.append(e.text or '')
    return ' '.join(''.join(o).split())

def cel(c):
    return ' '.join(x for x in (brut(p) for p in c.paragraphs) if x)

def norm(s):
    s = s.replace('\u2019', "'")
    s = unicodedata.normalize('NFD', s).encode('ascii', 'ignore').decode()
    s = s.lower().replace('-', ' ').replace("'", ' ')
    return ' '.join(re.sub(r'[()]', ' ', s).split())

# nom du site -> nom du tableau arbitre, qui est anterieur aux renommages
ALIAS = {
 'demi lune assis': 'demi lune assise',
 'equerre': 'equerre debout',
 # renommages du 17 decembre 2026
 'arbre variante': 'arbre novice',
 'bateau variante': 'bateau',
 'bateau': 'bateau midi',
 'deesse variante': 'deesse lune',
 'etoile': 'etoile lune',
 'cygne endormi': 'cygne',
 'cygne demi pigeon': 'cygne',
}

doc = {}
for r in docx.Document('blog 4 - tableau des noms.docx').tables[0].rows[1:]:
    c = r.cells
    doc[norm(brut(c[0].paragraphs[0]))] = {
        'sk': cel(c[1]).strip(), 'tr': cel(c[3]).strip(),
        'en': cel(c[4]).strip(), 'rq': cel(c[5]).strip()}

efy = json.load(io.open('efy-par-posture.json', encoding='utf-8'))['postures']
SRC = json.load(io.open('noms-sanskrit-par-posture.json', encoding='utf-8'))
fam = SRC['familles']
SURCHARGE = SRC['postures']
P = json.loads(re.sub(r',"i":"[^"]*"', '',
      io.open('../../genere/postures.js', encoding='utf-8').read().split('=', 1)[1].strip().rstrip(';')))

groupes, base = {}, {}
for p in P:
    groupes.setdefault(p['b'], []).append(p)
for f, g in groupes.items():
    base[f] = g[0]

def dl(p):
    return doc.get(ALIAS.get(norm(p['n']), norm(p['n'])))

cols = ['slug', 'nom affiche', 'famille', 'postures dans la famille',
        'sanskrit affiche avant', 'traduction affichee avant',
        'sanskrit propose', 'traduction proposee',
        'nom de l ouvrage, sanskrit', 'nom de l ouvrage, francais', 'reference RFY', 'planche',
        'ce qui change', 'nom EFY herite de', 'note EFY',
        'sanskrit international du tableau', 'nom anglais',
        'remarque du tableau', 'texte de la fiche', 'mon commentaire']

out = io.open('_controle-121-postures.tsv', 'w', encoding='utf-8-sig', newline='')
w = csv.writer(out, delimiter='\t', lineterminator='\r\n')
w.writerow(cols)

n_dist, n_efy = 0, 0
for p in P:
    f = p['b']
    anc = fam[f]
    b = base[f]
    d, db = dl(p) or {}, dl(b) or {}
    e, eb = efy.get(p['s'], {}), efy.get(b['s'], {})

    sur = SURCHARGE.get(p['s'], {})
    sk_new = sur.get('sk', anc.get('sk', ''))
    tr_new = sur.get('tr', anc.get('tr', ''))
    o_new = sur.get('o', anc.get('o', ''))
    change = []
    if 'sk' in sur or 'tr' in sur:
        change.append('nom sanskrit propre a la variante')
    if 'o' in sur:
        change.append('texte propre a la variante')
    if p['s'] != b['s'] and (norm(e.get('sk', '')) != norm(eb.get('sk', ''))
                             or norm(e.get('fr', '')) != norm(eb.get('fr', ''))):
        change.append('nom de l ouvrage propre a la variante')
    if change:
        n_dist += 1
    if e.get('sk') or e.get('fr'):
        n_efy += 1

    w.writerow([
        p['s'], p['n'], f, len(groupes[f]),
        anc.get('sk', ''), anc.get('tr', ''),
        sk_new, tr_new,
        e.get('sk', ''), e.get('fr', ''), e.get('ref', ''), e.get('photo', ''),
        ' + '.join(change) if change else 'colonne de l ouvrage ajoutee',
        e.get('herite', ''), e.get('note', ''),
        d.get('sk', ''), d.get('en', ''), d.get('rq', ''),
        o_new, '',
    ])
out.close()
print(len(P), 'lignes')
print(n_dist, 'postures qui cessent de partager le texte de leur famille')
print(n_efy, 'postures qui recoivent un nom EFY,', len(P) - n_efy, 'sans')
