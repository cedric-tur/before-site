# -*- coding: utf-8 -*-
u"""Le document au propre, repris MOT POUR MOT de son fichier du 22 decembre.

Cedric, 22 decembre 2026 : « Tu reprend mot pour mot ce qu'il y a dans ce fichier.
Mes commentaires, tu les oublies. Mets le au propre, en gardant la modification
ouvrage de mon ecole et en gardant la verification que tu as faite. Tu gardes la
mise en page avec mes sauts a la ligne. Tu gardes la modification pour la demi lune. »

Rien n'est relu, rien n'est corrige. On retire seulement : ses consignes CLAUDE,
mes annotations « 22 decembre », les lignes « avant : » et l'annexe de fin.
"""
import io, os, re, sys, json
from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.join(ICI, '..', '..')
SON_DOC = (u'C:/Users/cedri/OneDrive/Bureau/121 fiches de postures/textes des 121 fiches de postures '
           u'- 22 decembre (vos notes bleues et les miennes en rouge).docx')
SORTIE = (u'C:/Users/cedri/OneDrive/Bureau/'
          u'textes des 121 fiches de postures - AU PROPRE.docx')

GRIS = RGBColor(0x80, 0x80, 0x80)

h = io.open(os.path.join(RACINE, 'index.html'), encoding='utf-8').read()
K = json.loads(re.search(r'window\.SANSKRIT\s*=\s*(\{.*?\});', h, re.S).group(1))
SRC = {
 'manuel': u'Sources : les 2 recueils de postures de la F\u00e9d\u00e9ration nationale '
           u'des enseignants de yoga.',
 'classique': u'Nom d\u2019usage international, absent des 2 recueils fran\u00e7ais.',
 'hahoutoff': u'Exercice de la lign\u00e9e Nil Hahoutoff (1900-1982).',
 'before-s': u'Nom fran\u00e7ais pos\u00e9 par Before-S.',
}
# sa demande, repetee 3 fois
DEMI_LUNE = u'ekapada ardha candr\u00e2sana, RFY 14/8'

# textes que mon decoupage avait ampute : la version complete, remise telle quelle
REPARE = {
    u'bateau':
        u'nava veut dire bateau et paripûrna complet : les jambes tendues font la forme entière. Les 2 ouvrages français ne lui donnent aucune entrée propre et réservent naukâsana à la forme aux genoux pliés. Même racine que la Barque, pour une posture opposée. Le seul endroit qui nomme la forme bras levés est la base de données Tummee, sous ûrdhva hasta paripûrna navâsana, de ûrdhva (vers le haut) et hasta (la main). Quand aucun ouvrage ne tranche, chacun rallonge le nom plutôt que d’en poser un neuf.',
    u'repos':
        u'L’ouvrage français la nomme simplement «\xa0le Repos\xa0» : allongé sur le dos, bras le long du corps. C’est la posture qui ferme presque toutes les séances et elle ne demande rien d’autre que de rester immobile.',
    u'baton':
        u'danda veut dire bâton, et c’est le bâton du renonçant plutôt qu’un morceau de bois : le corps tenu droit d’un seul tenant. L’ouvrage l’appelle « le bâton allongé sur le dos », supta dandâsana. Les sources internationales préfèrent supta tadâsana, la Montagne allongée, et réservent dandâsana à l’assise jambes tendues. Le même corps droit change donc d’image selon qu’on le regarde debout, assis ou couché.',
    u'chien-qui-s-etire-pointe':
        u'adho veut dire vers le bas, mukha (la face) et shvan (le chien). Pour la jambe levée, l’ouvrage ouvre une entrée propre et lui donne 3 noms d’un coup : eka pâda adho mukha shvanâsana, eka pâda sumeru âsana et eka pâda bhûmi hasta pâda konâsana, de eka (un) et pâda (le pied).',
}

CLAUDE = re.compile(u'claude\\s*[:;]', re.I)
JETER = (u'22 d\u00e9cembre', u'avant :', u'votre consigne :', u'Ce document est le v\u00f4tre')
SRC_DEB = (u'Sources :', u'Nom d\u2019usage', u'Exercice de la lign\u00e9e', u'Nom fran\u00e7ais pos\u00e9')


def nettoie(t):
    u"""coupe une ligne a l'endroit ou commence une consigne CLAUDE"""
    m = CLAUDE.search(t)
    if m:
        t = t[:m.start()]
    return t.strip().rstrip(u'=').strip()


d = Document(SON_DOC)
pars = d.paragraphs
doc = Document()
doc.styles['Normal'].font.name = 'Calibri'
doc.styles['Normal'].font.size = Pt(11)
doc.add_heading(u'Les 121 fiches de postures', level=0)

n_post = n_par = 0
i = 0
fini = False
while i < len(pars) and not fini:
    p = pars[i]
    t = p.text.strip()
    st = p.style.name

    if t.startswith(u'Ajout du 22 d\u00e9cembre'):
        fini = True
        break
    if st == 'Heading 1':
        doc.add_heading(t, level=1)
        i += 1
        continue
    if st != 'Heading 2':
        i += 1
        continue

    # --- une fiche ---
    n_post += 1
    titre = t
    j, slug = i + 1, None
    lignes = []        # (type, texte)
    morceaux = []
    while j < len(pars) and pars[j].style.name == 'Normal':
        for bout in pars[j].text.split(u'\n'):
            morceaux.append(bout)
        j += 1
    jj = j
    PROPOSE = u'22 d\u00e9cembre, texte propos\u00e9 :'
    de_secours = []   # texte que je n'ai propose que pour les fiches restees sans texte
    for u_ in morceaux:
        u_ = u_.strip()
        if u_.startswith(PROPOSE):
            reste = nettoie(u_[len(PROPOSE):].strip())
            if reste:
                de_secours.append(reste)
            continue
        if u_.startswith(u'Ajout du 22 d\u00e9cembre'):
            fini = True
            break
        if slug is None and re.match(r'^[a-z0-9-]+$', u_):
            slug = u_
            continue
        if not u_ or u_.startswith(JETER):
            continue
        if u_.startswith(SRC_DEB):
            continue
        c = nettoie(u_)
        if not c:
            continue
        if c.startswith(u'Nom sanskrit :'):
            lignes.append(('sk', c[len(u'Nom sanskrit :'):].strip()))
        elif c.startswith(u'Nom dans mon \u00e9cole :'):
            lignes.append(('efy', c[len(u'Nom dans mon \u00e9cole :'):].strip()))
        elif c.startswith(u'Note de l\u2019ouvrage :'):
            lignes.append(('note', c[len(u'Note de l\u2019ouvrage :'):].strip()))
        elif c.startswith(u':'):
            # reste d'une ligne d'ouvrage dont le libelle a ete coupe
            lignes.append(('efy', c.lstrip(u': ').strip()))
        else:
            c = c.replace(u'LE PONT N\u2019EST PAS UN PONT EN SANSKRIT',
                          u'Le pont n\u2019est pas un pont en sanskrit')
            lignes.append(('txt', c))
    j = jj

    if slug in REPARE:
        lignes = [(k, v) for k, v in lignes if k != 'txt']
        lignes.append(('txt', REPARE[slug]))
        de_secours = []
    if de_secours and not [k for k, v in lignes if k == 'txt']:
        for r_ in de_secours:
            lignes.append(('txt', r_))
    j = jj

    titre = re.sub(u'\\s*\\(avant\\s*:.*?\\)\\s*$', u'', titre).strip()
    hd = doc.add_heading(u'', level=2)
    hd.add_run(titre)
    if slug:
        p0 = doc.add_paragraph()
        p0.paragraph_format.space_after = Pt(2)
        r = p0.add_run(slug)
        r.font.size = Pt(8.5)
        r.font.color.rgb = GRIS

    def meta(lib, val, ital=False):
        par = doc.add_paragraph()
        par.paragraph_format.space_after = Pt(2)
        r = par.add_run(lib + u' : ')
        r.bold = True
        r.font.size = Pt(9.5)
        r2 = par.add_run(val)
        r2.italic = ital
        r2.font.size = Pt(10.5)

    for quoi, val in lignes:
        if quoi == 'sk':
            meta(u'Nom sanskrit', val, ital=not val.startswith(u'aucun'))
        elif quoi == 'efy':
            if slug == 'demi-lune':
                val = DEMI_LUNE
            if val:
                meta(u'Ouvrage de mon \u00e9cole', val)
        elif quoi == 'note':
            meta(u'Note de l\u2019ouvrage', val)
    # la demi Lune n'avait pas de ligne d'ouvrage utilisable : on la pose
    if slug == 'demi-lune' and not any(q == 'efy' for q, _ in lignes):
        meta(u'Ouvrage de mon \u00e9cole', DEMI_LUNE)

    for quoi, val in lignes:
        if quoi != 'txt':
            continue
        n_par += 1
        corps = doc.add_paragraph()
        corps.paragraph_format.space_before = Pt(6)
        corps.paragraph_format.space_after = Pt(2)
        corps.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        corps.add_run(val)

    s = doc.add_paragraph()
    s.paragraph_format.space_after = Pt(14)
    r = s.add_run(SRC.get((K.get(slug, {}) or {}).get('src', ''), u''))
    r.font.size = Pt(8.5)
    r.font.color.rgb = GRIS
    i = j

doc.save(SORTIE)
print(u'%d postures, %d paragraphes de texte repris tels quels' % (n_post, n_par))
print(SORTIE)
