# -*- coding: utf-8 -*-
u"""Les 121 fiches, sans aucun commentaire de ma part.

Cedric le 22 decembre 2026 : « reprends les textes que j'ai valide sur le dernier
document et retire tous tes commentaires. Ne refais rien de nouveau. »
Ni couleur d'annotation, ni annexe, ni mention « avant ». Ses consignes CLAUDE
restent, elles sont de lui.
"""
import io, os, re, sys, json
from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.join(ICI, '..', '..')
D = u'C:/Users/cedri/OneDrive/Bureau/121 fiches de postures/'
SORTIE = D + u'textes des 121 fiches de postures.docx'
ANNOTE = D + (u'_versions precedentes/textes des 121 fiches de postures '
              u'- a revalider 21 decembre.docx')

GRIS = RGBColor(0x80, 0x80, 0x80)
DORE = RGBColor(0xB0, 0x7A, 0x1E)

h = io.open(os.path.join(RACINE, 'index.html'), encoding='utf-8').read()
P = json.loads(re.search(r'window\.POSTURES\s*=\s*(\[.*?\]);', h, re.S).group(1))
K = json.loads(re.search(r'window\.SANSKRIT\s*=\s*(\{.*?\});', h, re.S).group(1))
SRC = {
 'manuel': u'Sources : les 2 recueils de postures de la F\u00e9d\u00e9ration nationale '
           u'des enseignants de yoga.',
 'classique': u'Nom d\u2019usage international, absent des 2 recueils fran\u00e7ais.',
 'hahoutoff': u'Exercice de la lign\u00e9e Nil Hahoutoff (1900-1982).',
 'before-s': u'Nom fran\u00e7ais pos\u00e9 par Before-S.',
}

MARQUE = re.compile(u'claude', re.I)
CONSIGNES = {}
da = Document(ANNOTE)
slug = None
for par in da.paragraphs:
    t = par.text.strip()
    if par.style.name == 'Heading 2':
        slug = None
    elif slug is None and re.match(r'^[a-z0-9-]+$', t):
        slug = t
    elif slug and MARQUE.search(t):
        CONSIGNES.setdefault(slug, []).append(
            re.sub(u'^votre consigne\\s*:\\s*', u'', t))

doc = Document()
doc.styles['Normal'].font.name = 'Calibri'
doc.styles['Normal'].font.size = Pt(11)
doc.add_heading(u'Les 121 fiches de postures', level=0)

def ligne(titre, valeur, italique=False):
    par = doc.add_paragraph()
    par.paragraph_format.space_after = Pt(2)
    r = par.add_run(titre + u' : '); r.bold = True; r.font.size = Pt(9.5)
    r2 = par.add_run(valeur); r2.italic = italique; r2.font.size = Pt(10.5)

familles = {}
for x in P:
    familles.setdefault(x['b'], []).append(x)

n = 0
for fam in sorted(familles, key=lambda s: s.lower()):
    lot = familles[fam]
    doc.add_heading(u'%s  (%d posture%s)' % (fam, len(lot),
                                             u's' if len(lot) > 1 else u''), level=1)
    for x in lot:
        n += 1
        k = K.get(x['s'], {})
        hd = doc.add_heading(u'', level=2)
        hd.add_run(x['n'])
        p0 = doc.add_paragraph(); p0.paragraph_format.space_after = Pt(2)
        r = p0.add_run(x['s']); r.font.size = Pt(8.5); r.font.color.rgb = GRIS

        sk = (k.get('sk') or u'').strip()
        tr = (k.get('tr') or u'').strip()
        ligne(u'Nom sanskrit', (sk + (u', ' + tr if tr else u'')) if sk
              else u'aucun nom international', italique=bool(sk))
        e = k.get('efy') or {}
        bout = u', '.join([y for y in ((e.get('sk') or u'').strip(),
                                       (e.get('fr') or u'').strip(),
                                       (e.get('ref') or u'').strip()) if y])
        if bout:
            ligne(u'Ouvrage de mon \u00e9cole', bout)
        if e.get('note'):
            ligne(u'Note de l\u2019ouvrage', e['note'])
        for c in CONSIGNES.get(x['s'], []):
            pc = doc.add_paragraph(); pc.paragraph_format.space_after = Pt(2)
            rc = pc.add_run(c); rc.font.size = Pt(8.5); rc.font.color.rgb = DORE

        corps = doc.add_paragraph()
        corps.paragraph_format.space_before = Pt(6)
        corps.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        corps.add_run(k.get('o', u''))

        s = doc.add_paragraph(); s.paragraph_format.space_after = Pt(14)
        r = s.add_run(SRC.get(k.get('src', ''), u''))
        r.font.size = Pt(8.5); r.font.color.rgb = GRIS

doc.save(SORTIE)
print(u'%d postures, %d de vos consignes conservees' % (n, sum(len(v) for v in CONSIGNES.values())))
print(SORTIE)
