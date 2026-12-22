# -*- coding: utf-8 -*-
"""Sort un Word lisible des 121 textes de fiches, pour relecture.

Lit ce que le site affiche vraiment (window.SANSKRIT et window.POSTURES
dans index.html), pas les JSON de travail : ce que Cedric relit est donc
exactement ce que le visiteur verra. Regroupe par famille.

PRESENTATION, demandee par Cedric le 18 decembre 2026 :
  - le nom sanskrit et sa traduction tiennent sur une seule ligne ;
  - quand l'ouvrage de la FNEY donne le MEME nom sanskrit, on ne le repete
    pas : on ne garde que sa traduction francaise si elle differe ;
  - quand le tableau arbitre sur internet donne un autre nom que la fiche,
    on le signale en dore, avec sa remarque, parce que c'est la que Cedric
    doit trancher. Une annexe les rassemble a la fin.

    python -I construire-lecture.py
"""
import io, re, json, os, unicodedata
from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.join(ICI, '..', '..')
SORTIE = u'C:/Users/cedri/OneDrive/Bureau/121 fiches de postures/textes des 121 fiches de postures.docx'

DORE = RGBColor(0xB0, 0x7A, 0x1E)
GRIS = RGBColor(0x80, 0x80, 0x80)

h = io.open(os.path.join(RACINE, 'index.html'), encoding='utf-8').read()
P = json.loads(re.search(r'window\.POSTURES\s*=\s*(\[.*?\]);', h, re.S).group(1))
K = json.loads(re.search(r'window\.SANSKRIT\s*=\s*(\{.*?\});', h, re.S).group(1))

# var SOURCE n'est pas du JSON : les libelles sont concatenes et portent un
# lien HTML. On garde ici la phrase seule, sans le lien, qui n'a pas de sens
# dans un document Word.
SRC = {
    'manuel': u'Sources : les 2 recueils de postures de la Fédération nationale '
              u'des enseignants de yoga.',
    'classique': u'Nom d’usage international, absent des 2 recueils français.',
    'hahoutoff': u'Exercice numéroté de la lignée Nil Hahoutoff (1900-1982).',
    'before-s': u'Nom français posé par Before-S.',
}

# le tableau arbitre une a une sur internet, colonnes 16 a 18
TAB = {}
lig = [l.rstrip(u'\n').split(u'\t')
       for l in io.open(os.path.join(ICI, '_controle-121-postures.tsv'),
                        encoding='utf-8-sig')]
for r in lig[1:]:
    if not r or not r[0]:
        continue
    r = r + [u''] * (20 - len(r))
    TAB[r[0]] = {'sk': r[15].strip(), 'en': r[16].strip(), 'rq': r[17].strip()}


def pur(s):
    s = unicodedata.normalize('NFD', s).encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-z]', '', s.lower())


def translit(s):
    """Ramene les translitterations concurrentes a une seule forme : le meme
    nom sanskrit s'ecrit svanasana ou shvanasana, vrikshasana ou vrksasana."""
    s = pur(s)
    for a, b in (('sh', 's'), ('ch', 'c'), ('kh', 'k'), ('gh', 'g'),
                 ('ph', 'p'), ('bh', 'b'), ('dh', 'd'), ('th', 't'),
                 ('ri', 'r'), ('ee', 'i'), ('oo', 'u'), ('aa', 'a'),
                 ('w', 'v'), ('ksa', 'ksha')):
        s = s.replace(a, b)
    return s


def meme_nom(a, b):
    """Vrai si les 2 ecritures designent le meme nom sanskrit. Un champ peut
    porter 2 noms separes par une barre : il suffit qu'un membre corresponde."""
    if not a or not b:
        return False
    ma = [translit(x) for x in re.split(r'[/,]', a) if pur(x)]
    mb = [translit(x) for x in re.split(r'[/,]', b) if pur(x)]
    return any(x == y for x in ma for y in mb)


def plus_precis(fiche, tab):
    """Vrai quand la fiche dit deja tout ce que le tableau dit, en plus precis :
    le tableau donne malasana la ou la fiche donne ardha malasana. Ce n'est
    pas un arbitrage. L'inverse en est un, lui : le tableau apporte un mot
    que la fiche n'a pas."""
    f, t = translit(fiche), translit(tab)
    return bool(f) and bool(t) and t in f and t != f


REGLES_OUVRAGE = [
    (u'Les manuels', u'Les ouvrages'), (u'les manuels', u'les ouvrages'),
    (u'des manuels', u'des ouvrages'), (u'ces manuels', u'ces ouvrages'),
    (u'Le manuel', u'L’ouvrage'), (u'le manuel', u'l’ouvrage'),
    (u'du manuel', u'de l’ouvrage'), (u'au manuel', u'à l’ouvrage'),
    (u'ce manuel', u'cet ouvrage'), (u'manuels', u'ouvrages'), (u'manuel', u'ouvrage'),
]


def ouvrager(t):
    """Les remarques du tableau datent d avant le 18 decembre 2026 et disent
    encore manuel : on les lit a l ecran avec le mot retenu."""
    for a, b in REGLES_OUVRAGE:
        t = re.sub(r'\b' + a + r'\b', b, t)
    return t


familles = {}
for p in P:
    familles.setdefault(p['b'], []).append(p)

doc = Document()
st = doc.styles['Normal']
st.font.name = 'Calibri'
st.font.size = Pt(11)

doc.add_heading(u'Les 121 fiches de postures', level=0)
p = doc.add_paragraph(
    u'Textes au 19 décembre 2026, famille par famille. Le nom sanskrit et sa '
    u'traduction tiennent sur une ligne. Le nom de l’ouvrage n’apparaît que s’il '
    u'apporte quelque chose de plus. Ce qui est en doré demande votre arbitrage : '
    u'le tableau que nous avions vérifié sur internet y donne un autre nom que la '
    u'fiche. L’annexe les rassemble à la fin.')
p.runs[0].italic = True


def ligne(titre, valeur, italique=False, couleur=None):
    par = doc.add_paragraph()
    par.paragraph_format.space_after = Pt(2)
    r = par.add_run(titre + u' : ')
    r.bold = True
    r.font.size = Pt(9.5)
    if couleur is not None:
        r.font.color.rgb = couleur
    r2 = par.add_run(valeur)
    r2.italic = italique
    r2.font.size = Pt(10.5)
    if couleur is not None:
        r2.font.color.rgb = couleur
    return par


def petit(texte, couleur=GRIS, taille=8.5):
    par = doc.add_paragraph()
    par.paragraph_format.space_after = Pt(2)
    r = par.add_run(texte)
    r.font.size = Pt(taille)
    r.font.color.rgb = couleur
    return par


n_post = 0
arbitrages = []

for fam in sorted(familles, key=lambda s: s.lower()):
    lot = familles[fam]
    doc.add_heading(u'%s  (%d posture%s)' % (fam, len(lot),
                                             u's' if len(lot) > 1 else u''), level=1)
    base = K.get(lot[0]['s'], {})
    for p in lot:
        n_post += 1
        k = K.get(p['s'], {})
        t = TAB.get(p['s'], {})
        titre = p['n']
        if p.get('c'):
            titre += u'   [masquée du répertoire]'
        doc.add_heading(titre, level=2)

        sp = doc.add_paragraph()
        sp.paragraph_format.space_after = Pt(4)
        r = sp.add_run(p['s'])
        r.font.size = Pt(8.5)
        r.font.color.rgb = GRIS
        if len(lot) > 1 and p is not lot[0] and k.get('o') != base.get('o'):
            r2 = sp.add_run(u'   texte propre, différent de sa famille')
            r2.font.size = Pt(8.5)
            r2.font.color.rgb = DORE

        sk = (k.get('sk') or u'').strip()
        tr = (k.get('tr') or u'').strip()
        efy = k.get('efy') or {}
        esk = (efy.get('sk') or u'').strip()
        efr = (efy.get('fr') or u'').strip()
        ref = (efy.get('ref') or u'').strip()

        # 1. le nom sanskrit et sa traduction, sur une seule ligne
        if sk:
            ligne(u'Nom sanskrit', sk + (u', ' + tr if tr else u''), italique=True)
        else:
            ligne(u'Nom sanskrit', u'aucun nom international')

        # 2. l’ouvrage, seulement s'il apporte autre chose
        if esk and not meme_nom(esk, sk):
            bout = [x for x in (esk, efr, ref) if x]
            ligne(u'Nom dans mon école', u', '.join(bout))
        elif esk:
            # meme nom sanskrit : on ne garde que la traduction si elle differe
            if efr and pur(efr) != pur(tr):
                ligne(u'L’ouvrage traduit', u', '.join([x for x in (efr, ref) if x]))
            elif ref:
                petit(u'Même nom dans l’ouvrage. ' + ref)
        elif efr:
            ligne(u'Nom dans mon école', u', '.join([x for x in (efr, ref) if x]))
        if efy.get('note'):
            ligne(u'Note de l’ouvrage', efy['note'])

        # 3. le tableau verifie sur internet, quand il dit autre chose
        tsk = t.get('sk', u'')
        if (tsk and pur(tsk) != u'aucun' and not meme_nom(tsk, sk)
                and not plus_precis(sk, tsk)):
            val = tsk + (u'  (' + t['en'] + u')' if t.get('en') and
                         pur(t['en']) != u'aucun' else u'')
            ligne(u'À trancher, le tableau dit', val, couleur=DORE)
            if t.get('rq'):
                petit(ouvrager(t['rq']))
            arbitrages.append((fam, p['n'], sk or u'aucun', tsk))

        corps = doc.add_paragraph(k.get('o', u''))
        corps.paragraph_format.space_before = Pt(6)
        corps.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        s = doc.add_paragraph(SRC.get(k.get('src', ''), u''))
        s.paragraph_format.space_after = Pt(14)
        if s.runs:
            s.runs[0].font.size = Pt(8.5)
            s.runs[0].font.color.rgb = GRIS

# annexe : la liste des arbitrages, pour trancher d'un seul coup
doc.add_page_break()
doc.add_heading(u'Annexe : les %d noms à trancher' % len(arbitrages), level=1)
doc.add_paragraph(
    u'La fiche et le tableau vérifié sur internet ne donnent pas le même nom '
    u'sanskrit. Il n’y a rien à corriger dans le texte tant que vous n’avez pas '
    u'choisi : dites-moi lequel garder et je reprends la fiche.')
tb = doc.add_table(rows=1, cols=3)
tb.style = 'Light Grid Accent 1'
for i, lab in enumerate((u'Posture', u'La fiche dit', u'Le tableau dit')):
    c = tb.rows[0].cells[i].paragraphs[0].add_run(lab)
    c.bold = True
for fam, nom, a, b in arbitrages:
    c = tb.add_row().cells
    c[0].text = nom
    c[1].text = a
    c[2].text = b
for row in tb.rows:
    for c in row.cells:
        for par in c.paragraphs:
            for r in par.runs:
                r.font.size = Pt(9)

# GARDE-FOU, pose le 18 decembre 2026 apres avoir ecrase les annotations de
# Cedric. Si le Word a ete touche depuis la derniere generation, on n'ecrase
# pas : on ecrit a cote et on le dit. L'empreinte de la derniere sortie est
# gardee dans _derniere-lecture.txt.
EMPREINTE = os.path.join(ICI, '_derniere-lecture.txt')
if os.path.exists(SORTIE):
    vu = os.path.getmtime(SORTIE)
    connu = None
    if os.path.exists(EMPREINTE):
        try:
            connu = float(io.open(EMPREINTE, encoding='utf-8').read().split()[0])
        except (ValueError, IndexError):
            connu = None
    if connu is None or abs(vu - connu) > 2:
        base, ext = os.path.splitext(SORTIE)
        SORTIE = base + u' (nouvelle version)' + ext
        print(u'ATTENTION : le Word a ete modifie depuis la derniere generation.')
        print(u'Il n\u2019est pas ecrase. La nouvelle version est ecrite a cote :')

doc.save(SORTIE)
io.open(EMPREINTE, 'w', encoding='utf-8').write(u'%.6f\n' % os.path.getmtime(SORTIE))
print(u'%d postures, %d familles' % (n_post, len(familles)))
print(u'%d noms a trancher' % len(arbitrages))
print(SORTIE)
