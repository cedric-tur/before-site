# -*- coding: utf-8 -*-
"""Construit efy-par-posture.json a partir du tableau arbitre avec Cedric.

Source : 'blog 4 - tableau des noms.docx', table 0, colonne 'Sanskrit (EFY)'.
Chaque cellule tient 3 paragraphes : le nom sanskrit du manuel, son nom
francais entre guillemets, puis la reference RFY, le numero de photo de la
planche et parfois une note.

Le tableau porte 109 postures sur les 121 du site. Les 15 variantes qu'il ne
nomme pas separement heritent de la posture de base, et la cle 'herite' le dit.
Rien n'est devine ici : ce qui n'est pas dans le tableau reste vide.
"""
import io, re, json, csv, unicodedata, docx

W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'

def brut(p):
    out = []
    for r in p._p.iter(W + 'r'):
        for e in r:
            n = e.tag.split('}')[1]
            if n == 'br':
                out.append(' ')
            elif n == 't':
                out.append(e.text or '')
    return ' '.join(''.join(out).split())

def norm(s):
    s = s.replace('\u2019', "'")
    s = unicodedata.normalize('NFD', s).encode('ascii', 'ignore').decode()
    s = s.lower().replace('-', ' ').replace("'", ' ')
    s = re.sub(r'[()]', ' ', s)
    return ' '.join(s.split())

# ---- 1. le tableau arbitre
doc = {}
for r in docx.Document('blog 4 - tableau des noms.docx').tables[0].rows[1:]:
    c = r.cells
    nom = brut(c[0].paragraphs[0])
    par = [brut(p) for p in c[2].paragraphs]
    par = [p for p in par if p]
    sk = par[0] if len(par) > 0 else ''
    fr = par[1] if len(par) > 1 else ''
    fin = par[2] if len(par) > 2 else ''
    fr = fr.strip('\u00ab\u00bb ').strip()
    if sk.lower().startswith('aucun'):
        sk = ''
    # la fin se lit 'RFY ... . photo ... . note'
    bouts = [b.strip() for b in fin.split('\u00b7')]
    ref, photo, notes = '', '', []
    for b in bouts:
        if not b:
            continue
        if b.lower().startswith('photo'):
            photo = b
        elif b.startswith('RFY') or b.startswith('F.B.') or re.match(r'^[A-Z]\.[A-Z]\.', b):
            ref = b if not ref else ref + ' ; ' + b
        else:
            notes.append(b)
    doc[norm(nom)] = {'nom_docx': nom, 'sk': sk, 'fr': fr, 'ref': ref,
                      'photo': photo, 'note': ' ; '.join(notes)}

# le tableau et le site n'ecrivent pas toujours le nom pareil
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

# ---- 2. les postures du site
P = json.loads(re.sub(r',"i":"[^"]*"', '',
      io.open('../../genere/postures.js', encoding='utf-8').read().split('=', 1)[1].strip().rstrip(';')))

# pour l'heritage : la posture de la famille que le tableau arbitre connait,
# la plus courte d'abord. Ce n'est plus toujours la 1re du site : un
# renommage peut donner a la posture de reference un nom que le tableau,
# anterieur, ignore.
base = {}
for p in sorted(P, key=lambda x: len(x['n'])):
    k = ALIAS.get(norm(p['n']), norm(p['n']))
    if k in doc:
        base.setdefault(p['b'], p['s'])

sortie, herites, absents = {}, [], []
for p in P:
    k = norm(p['n'])
    k = ALIAS.get(k, k)
    e = doc.get(k)
    venant = None
    if e is None:
        # variante que le tableau ne nomme pas : on prend la posture de repli
        kb = None
        for q in P:
            if q['b'] == p['b'] and q['s'] == base.get(p['b']):
                kb = ALIAS.get(norm(q['n']), norm(q['n']))
        e = doc.get(kb)
        if e is not None:
            venant = base[p['b']]
            herites.append((p['s'], venant))
        else:
            absents.append(p['s'])
            continue
    # le site ecrit l'apostrophe courbe partout, le docx melange les 2
    ligne = {k: e[k].replace("'", '\u2019') for k in ('sk', 'fr', 'ref')}
    if e['photo']:
        ligne['photo'] = e['photo']
    if e['note']:
        # 'recueil' est banni des textes depuis le 17 decembre : trop proche
        # de 'cercueil'. Les notes viennent du docx, qui emploie encore le mot.
        note = e['note'].replace("'", '\u2019')
        note = re.sub(r'\brecueils\b', 'ouvrages', note)
        note = re.sub(r'\brecueil\b', 'ouvrage', note)
        note = re.sub(r'\bRecueil\b', 'Manuel', note)
        ligne['note'] = note
    if venant:
        ligne['herite'] = venant
    sortie[p['s']] = ligne


# ---- 3. les corrections que le tableau appelle, posture par posture
# Chacune est motivee. Elles sont appliquees apres la lecture du docx, pour que
# le fichier source reste la reference et que la retouche se voie.
CORRECTIONS = {
 # vakra makarasana est la Torsion en Crocodile DEBOUT : ce n'est pas cette
 # posture, qui se fait sur le dos. Arbitrage du 14 decembre, le nom reste forge.
 'aigle-en-torsion': {'sk': '', 'fr': '', 'ref': '',
                      'note': "pas d'entree propre. La planche la plus proche, vakra makarasana, "
                              "la Torsion en Crocodile RFY 8/43, se fait debout"},
 # les 3 Cygnes du repertoire, chacun sur sa planche
 'cygne-endormi': {'sk': 'hams\u00e2sana', 'fr': 'le Cygne, front au sol', 'ref': 'RFY 18/35',
                   'photo': 'photo 195440', 'herite': None},
 'cygne': {'sk': 'hams\u00e2sana', 'fr': 'le Cygne, front levé', 'ref': 'RFY 18/36',
           'photo': 'photo 195440', 'herite': None},
 'cygne-demi-pigeon': {'sk': 'ardha hams\u00e2sana', 'fr': 'le demi-Cygne, front levé',
                       'ref': 'RFY 18/38', 'photo': 'photo 195440', 'herite': None,
                       'note': "une jambe tendue en arriere ; l'ouvrage 2 donne ardha hams\u00e2sana"},
 # le manuel ne nomme pas les 2 temps de la respiration : ce ne sont pas des postures
 'expire': {'sk': '', 'fr': '', 'ref': '',
            'note': "mouvement respiratoire, pas une posture : l'ouvrage n'en attend aucune entree"},
 'inspire': {'sk': '', 'fr': '', 'ref': '',
             'note': "mouvement respiratoire, pas une posture : l'ouvrage n'en attend aucune entree"},
 # la planche 75 du tableau porte 2 noms : supta upavista konasana, l'angle
 # couche, et ardha pavanmuktasana, la demi-posture de la liberation des vents.
 # Cedric a tranche le 18 decembre 2026 pour le second : il n'y a qu'une photo
 # de Hamac, et c'est elle.
 'hamac-sangle': {'sk': 'ardha pavanamukt\u00e2sana',
                  'fr': 'la demi-posture de la lib\u00e9ration des vents',
                  'ref': '', 'photo': 'photo 222042',
                  'note': "la planche porte aussi supta upavista kon\u00e2sana, l'angle couche, "
                          "qui nomme une autre posture de la meme page"},
 # la note du tableau s'arrete au milieu d'un mot, elle est completee ici
 'loquet': {'note': "votre nom francais vient mot pour mot de celui de l'ouvrage"},
 # naukasana est la posture voisine du manuel, pas le nom du Tourniquet :
 # l'afficher comme son nom EFY serait faux. Arbitre par Cedric le 19 decembre 2026 :
 # c'est bien l'exercice 17 de Hahoutoff, seul le nom francais est de lui. Le tableau
 # 'blog 4 - tableau des noms.docx' dit encore 'posture forgee par Cedric', il a tort.
 'tourniquet': {'sk': '', 'fr': '', 'ref': '',
                'note': "aucune entree propre dans l'ouvrage. La planche la plus proche est "
                        "naukasana, le Bateau, photo 200432. Arbitre par Cedric le 19 decembre "
                        "2026 : c'est bien l'exercice 17 de Hahoutoff, seul le nom francais est de lui."},
 # la photo 222243, etiquetee "bateau (midi)" dans le tableau, est en fait le
 # Chien qui s'etire vu a l'envers : Cedric a renomme le fichier le 18 decembre
 # 2026. recueil-efy.tsv ligne 180 disait deja que 222243 porte le 2e nom
 # sanskrit du chien tete en bas. Le Bateau n'a donc aucune entree propre.
 'bateau': {'sk': '', 'fr': '', 'ref': '', 'photo': '',
            'note': "aucune entree propre. La photo 222243 du tableau etait le Chien "
                    "qui s'etire retourne, confusion corrigee le 18 decembre 2026"},
 # l'ouvrage donne un nom propre a la variante pointee, releve sur la planche 200315
 'chien-qui-s-etire-pointe': {'sk': 'eka pada adho mukha(shvan)asana', 'fr': "la meme, une jambe levee",
                              'ref': 'RFY 2/80 ; RFY 10/87 ; RFY 16/8 ; RFY 18/50',
                              'photo': 'photo 200315', 'herite': None,
                              'note': "entree distincte du Chien qui s'etire dans l'ouvrage"},
}
for slug, maj in CORRECTIONS.items():
    if slug not in sortie:
        raise SystemExit('correction sur un slug inconnu : ' + slug)
    for k, v in maj.items():
        if v is None:
            sortie[slug].pop(k, None)
        else:
            sortie[slug][k] = v

entete = [
 "Le nom que les 2 recueils de postures de la Federation nationale des enseignants de yoga",
 "donnent a chaque posture.",
 "Source : 'blog 4 - tableau des noms.docx', colonne Sanskrit (EFY), arbitree avec Cedric le 16 decembre 2026.",
 "sk = nom sanskrit de l'ouvrage, fr = son nom francais, ref = la reference RFY, photo = la planche photographiee.",
 "herite = cette variante n'a pas d'entree propre dans l'ouvrage, la ligne vient de la posture nommee.",
 "Une valeur vide veut dire que l'ouvrage ne donne rien, jamais que l'information manque ici."
]
json.dump({'_lisez_moi': entete, 'postures': sortie},
          io.open('efy-par-posture.json', 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)

print(len(sortie), 'postures sur', len(P))
vraiment = [s for s, _ in herites if 'herite' in sortie[s]]
print(len(vraiment), 'heritees :', ', '.join(vraiment))
print(len(absents), 'sans rien :', ', '.join(absents))
print(sum(1 for v in sortie.values() if not v['sk']), 'sans nom sanskrit')
print(sum(1 for v in sortie.values() if not v['fr']), 'sans nom francais')
