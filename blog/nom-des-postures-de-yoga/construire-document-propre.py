# -*- coding: utf-8 -*-
u"""Le document des 121 fiches, AU PROPRE.

Demande de Cedric le 22 decembre 2026 au soir : « Mets ce document au propre en
mettant une autre couleur sur ce que tu vas modifier maintenant. » Le rouge et le
bleu des versions precedentes disparaissent : le texte en vigueur est en noir.
Seules les modifications de ce soir sont en VERT. Ses consignes CLAUDE restent
en dore, elles ne sont pas traitees.
"""
import io, os, re, sys, json
from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.join(ICI, '..', '..')
DOSSIER = u'C:/Users/cedri/OneDrive/Bureau/121 fiches de postures/'
SOURCE_ANNOT = DOSSIER + (u'textes des 121 fiches de postures - 22 decembre '
                          u'(vos notes bleues et les miennes en rouge).docx')
SORTIE = DOSSIER + u'textes des 121 fiches de postures - au propre (22 decembre au soir).docx'

VERT = RGBColor(0x1F, 0x7A, 0x3D)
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

# --- les 11 postures dont la ligne de source change ce soir ---------------
SRC_CHANGEE = {
 'aile': u'before-s', 'aile-variante': u'before-s',
 'demi-lune': u'classique', 'eleve': u'classique', 'fente-en-rotation': u'classique',
 'foetus': u'classique', 'foetus-sangle': u'classique', 'guetteur': u'classique',
 'palmier': u'classique', 'pigeon-royal': u'classique',
 'pigeon-royal-variante': u'classique', 'table': u'classique',
}
# --- les 2 textes dont la phrase sur la numerotation est retiree ----------
TXT_CHANGE = set()   # 22 dec au soir : Cedric a demande de REMETTRE
                     # la phrase sur la numerotation des exercices

# --- ses consignes, relevees dans le document annote ----------------------
MARQUE = re.compile(u'claude', re.I)
CONSIGNES = {}
try:
    da = Document(SOURCE_ANNOT)
    pa = da.paragraphs
    slug = None
    for i, par in enumerate(pa):
        t = par.text.strip()
        if par.style.name == 'Heading 2':
            slug = None
        elif slug is None and re.match(r'^[a-z0-9-]+$', t):
            slug = t
        elif slug and MARQUE.search(t) and not t.startswith(u'22 d\u00e9cembre'):
            CONSIGNES.setdefault(slug, []).append(
                re.sub(u'^votre consigne\\s*:\\s*', u'', t))
except Exception as e:
    print(u'consignes non relues : %s' % e)

doc = Document()
st = doc.styles['Normal']
st.font.name = 'Calibri'
st.font.size = Pt(11)


def ligne(titre, valeur, titre_vert=False, valeur_verte=False, italique=False):
    par = doc.add_paragraph()
    par.paragraph_format.space_after = Pt(2)
    r = par.add_run(titre + u' : ')
    r.bold = True
    r.font.size = Pt(9.5)
    if titre_vert:
        r.font.color.rgb = VERT
    r2 = par.add_run(valeur)
    r2.italic = italique
    r2.font.size = Pt(10.5)
    if valeur_verte:
        r2.font.color.rgb = VERT
    return par


def petit(texte, couleur=GRIS, taille=8.5, vert=False):
    par = doc.add_paragraph()
    par.paragraph_format.space_after = Pt(2)
    r = par.add_run(texte)
    r.font.size = Pt(taille)
    r.font.color.rgb = VERT if vert else couleur
    return par


doc.add_heading(u'Les 121 fiches de postures', level=0)
p = doc.add_paragraph()
r = p.add_run(
    u'Document au propre du 22 d\u00e9cembre au soir. Le rouge et le bleu des versions '
    u'pr\u00e9c\u00e9dentes ont disparu : ce qui est en NOIR est le texte en vigueur, celui que '
    u'porte le site aujourd\u2019hui, apr\u00e8s votre relecture du 21 et les 7 arbitrages. ')
r.font.size = Pt(10)
r2 = p.add_run(
    u'Ce qui est en VERT est ce que j\u2019ai modifi\u00e9 ce soir, et rien d\u2019autre : le libell\u00e9 '
    u'\u00ab Ouvrage de mon \u00e9cole \u00bb qui remplace \u00ab Nom dans mon \u00e9cole \u00bb sur les 121 fiches '
    u'et sur le site, la ligne de source de 12 postures, et 2 textes o\u00f9 la phrase sur '
    u'la num\u00e9rotation des exercices de Nil Hahoutoff est retir\u00e9e. ')
r2.font.size = Pt(10)
r2.font.color.rgb = VERT
r3 = p.add_run(
    u'Vos consignes \u00ab CLAUDE : \u00bb sont report\u00e9es en dor\u00e9 sous la fiche qui les porte. '
    u'Aucune n\u2019est trait\u00e9e. L\u2019annexe de fin redit les 7 arbitrages, liste les '
    u'modifications de ce soir et ce qui attend encore votre r\u00e9ponse.')
r3.font.size = Pt(10)

familles = {}
for x in P:
    familles.setdefault(x['b'], []).append(x)

n_post = n_src = n_txt = 0
for fam in sorted(familles, key=lambda s: s.lower()):
    lot = familles[fam]
    doc.add_heading(u'%s  (%d posture%s)' % (fam, len(lot),
                                             u's' if len(lot) > 1 else u''), level=1)
    for x in lot:
        n_post += 1
        k = K.get(x['s'], {})
        hd = doc.add_heading(u'', level=2)
        hd.add_run(x['n'])
        if x.get('c'):
            r = hd.add_run(u'   [masqu\u00e9e du r\u00e9pertoire]')
            r.font.size = Pt(9)
        petit(x['s'])

        sk = (k.get('sk') or u'').strip()
        tr = (k.get('tr') or u'').strip()
        ligne(u'Nom sanskrit', (sk + (u', ' + tr if tr else u'')) if sk
              else u'aucun nom international', italique=bool(sk))

        efy = k.get('efy') or {}
        bout = u', '.join([y for y in ((efy.get('sk') or u'').strip(),
                                       (efy.get('fr') or u'').strip(),
                                       (efy.get('ref') or u'').strip()) if y])
        if bout:
            ligne(u'Ouvrage de mon \u00e9cole', bout, titre_vert=True)
        if efy.get('note'):
            ligne(u'Note de l\u2019ouvrage', efy['note'])

        for c in CONSIGNES.get(x['s'], []):
            petit(u'votre consigne : ' + c, couleur=DORE)

        corps = doc.add_paragraph()
        corps.paragraph_format.space_before = Pt(6)
        corps.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        r = corps.add_run(k.get('o', u''))
        if x['s'] in TXT_CHANGE:
            r.font.color.rgb = VERT
            n_txt += 1

        s = doc.add_paragraph()
        s.paragraph_format.space_after = Pt(14)
        r = s.add_run(SRC.get(k.get('src', ''), u''))
        r.font.size = Pt(8.5)
        if x['s'] in SRC_CHANGEE:
            r.font.color.rgb = VERT
            n_src += 1
            av = doc.add_paragraph()
            av.paragraph_format.space_after = Pt(14)
            r2 = av.add_run(u'ce soir : cette posture est bien dans l\u2019ouvrage, avec sa '
                            u'r\u00e9f\u00e9rence. Sa ligne disait « %s »'
                            % SRC[SRC_CHANGEE[x['s']]])
            r2.font.size = Pt(8)
            r2.font.color.rgb = VERT
        else:
            r.font.color.rgb = GRIS

print(u'%d postures | %d lignes de source en vert | %d textes en vert | %d consignes reportees'
      % (n_post, n_src, n_txt, sum(len(v) for v in CONSIGNES.values())))

# ===================== annexe ============================================
doc.add_page_break()
hd = doc.add_heading(u'', level=1)
r = hd.add_run(u'Ce que j\u2019ai modifi\u00e9 ce soir')
r.font.color.rgb = VERT

CE_SOIR = [
 (u'Le libell\u00e9',
  u'\u00ab Nom dans mon \u00e9cole \u00bb devient \u00ab Ouvrage de mon \u00e9cole \u00bb, votre demande, pour que '
  u'le mot ouvrage soit compris. Chang\u00e9 \u00e0 3 endroits : les 85 fiches de la page '
  u'/noms-des-postures/, le tableau qui s\u2019ouvre sur chaque fiche du site, et la phrase '
  u'de la page qui citait ce libell\u00e9. Le script qui fabrique ces pages porte le nouveau '
  u'libell\u00e9, il ne reviendra pas \u00e0 l\u2019ancien.'),
 (u'La ligne de source de 12 postures',
  u'Vous m\u2019avez demand\u00e9 de v\u00e9rifier les sources une par une. 12 postures affichaient '
  u'\u00ab Nom d\u2019usage international, absent des 2 recueils fran\u00e7ais \u00bb ou \u00ab Nom fran\u00e7ais '
  u'pos\u00e9 par Before-S \u00bb alors que l\u2019ouvrage les nomme, avec leur r\u00e9f\u00e9rence RFY. '
  u'La ligne \u00e9tait donc fausse. Elles portent maintenant \u00ab Sources : les 2 recueils de '
  u'postures \u00bb : l\u2019Aile et sa variante (RFY 4/10), la demi Lune (14/6), l\u2019\u00c9l\u00e8ve '
  u'(18/48), la Fente en rotation (8/32 et 18/23), le Foetus et le Foetus sangle '
  u'(10/121), le Guetteur (12/30 et 16/12), le Palmier (4/34b et 12/15), le Pigeon '
  u'royal et sa variante (6/34), la Table (16/31). Contr\u00f4le refait dans les 2 sens : '
  u'plus aucune posture ne se dit absente de l\u2019ouvrage en portant une r\u00e9f\u00e9rence, et '
  u'aucune ne cite l\u2019ouvrage sans y avoir d\u2019entr\u00e9e. Le compte de la page suit, '
  u'73 des 90 entr\u00e9es portent un nom relev\u00e9 dans ces recueils.'),
 (u'La num\u00e9rotation des exercices de Nil Hahoutoff, remise',
  u'J\u2019avais retir\u00e9 \u00ab qui num\u00e9rote ses exercices sans les nommer \u00bb de Mains jointes, du '
  u'Tourniquet et de l\u2019introduction de la page des noms, en croyant appliquer votre '
  u'interdiction du 19 d\u00e9cembre. C\u2019\u00e9tait une erreur et vous me l\u2019avez dit : vous '
  u'demandez au contraire de citer ses exercices et d\u2019en faire des r\u00e9sum\u00e9s. Les '
  u'3 phrases sont remises \u00e0 l\u2019identique. Elles sont donc en noir, comme avant.'),
]
for titre, texte in CE_SOIR:
    par = doc.add_paragraph()
    par.paragraph_format.space_after = Pt(8)
    r = par.add_run(titre + u'. ')
    r.bold = True
    r.font.color.rgb = VERT
    r2 = par.add_run(texte)
    r2.font.size = Pt(10.5)
    r2.font.color.rgb = VERT

doc.add_heading(u'Les 7 points, et ce que vous avez tranch\u00e9', level=1)
doc.add_paragraph(
    u'Pour m\u00e9moire. Ces 7 points sont appliqu\u00e9s dans les fiches ci-dessus, en noir.')
ARBITRAGES = [
 (u'1. Tr\u00e9pied',
  u'Le nom de l\u2019ouvrage passe de supta baddha kon\u00e2sana, « Angle couch\u00e9, les jambes '
  u'li\u00e9es », RFY 10/18, \u00e0 janu parshvatan kon\u00e2sana, RFY 14/3. Les lignes 57 et 58 du '
  u'relev\u00e9 portent le m\u00eame num\u00e9ro de photo, 195934 : les 2 noms sont imprim\u00e9s sur la '
  u'm\u00eame page et la mauvaise entr\u00e9e avait \u00e9t\u00e9 retenue.'),
 (u'2. Les 2 Triangles',
  u'Triangle porte parivritta trikon\u00e2sana, Triangle inclin\u00e9 porte utthita '
  u'trikon\u00e2sana. Vos 2 en-t\u00eates disaient l\u2019inverse de vos 2 textes. Ajout valid\u00e9 : '
  u'« utthita veut dire \u00e9tendu. » La r\u00e9f\u00e9rence illisible devient RFY 8/23, chiffre '
  u'que vous avez lu sur la planche.'),
 (u'3. Grand \u00e9cart',
  u'Le Grand \u00e9cart reprend supta upavishta kon\u00e2sana, RFY 10/17. Le Hamac garde supta '
  u'trivikram\u00e2sana. J\u2019avais mis trivikram\u00e2sana sur les 2 en d\u00e9duisant la posture '
  u'd\u2019une planche, ce que vous avez interdit.'),
 (u'4. Expire et Inspire',
  u'L\u2019\u00c9veil est l\u2019Inspire, l\u2019exercice 1. Interdiction nouvelle que vous avez pos\u00e9e : '
  u'ne jamais \u00e9crire que l\u2019\u00e9veil musculaire Before-S vient du titre « l\u2019\u00c9veil » de '
  u'Nil Hahoutoff. Retir\u00e9 \u00e0 3 endroits.'),
 (u'5. Croissant de lune',
  u'Rien ne change. « On garde tout de la banane, ici c\u2019est coh\u00e9rent mais pas autre '
  u'part. » V\u00e9rification faite : le mot n\u2019appara\u00eet nulle part ailleurs.'),
 (u'6. demi Lune assis',
  u'L\u2019entr\u00e9e est rang\u00e9e : ardha paryank\u00e2sana en flexion lat\u00e9rale, RFY 14/31, sans nom '
  u'fran\u00e7ais parce que l\u2019ouvrage n\u2019en donne pas. La phrase que j\u2019avais d\u00e9duite d\u2019une '
  u'planche est retir\u00e9e.'),
 (u'7. Papillon et \u00c9toile',
  u'L\u2019ouvrage donne t\u00e2r\u00e2sana, « l\u2019\u00c9toile », au Papillon, RFY 10/13. Votre phrase sur '
  u'bhadr\u00e2sana n\u2019est pas remise, vous l\u2019avez refus\u00e9e.'),
]
for titre, texte in ARBITRAGES:
    par = doc.add_paragraph()
    par.paragraph_format.space_after = Pt(6)
    r = par.add_run(titre + u'. ')
    r.bold = True
    r2 = par.add_run(texte)
    r2.font.size = Pt(10)

hd = doc.add_heading(u'', level=1)
r = hd.add_run(u'Ce qui attend encore votre r\u00e9ponse')
r.font.color.rgb = VERT
ATTENTE = [
 (u'demi Lune',
  u'Votre consigne « reprend la photo en bas \u00e0 gauche ekapada ardha candr\u00e2sana 14/8 '
  u'c\u2019est celle l\u00e0 que je pratique » n\u2019est pas appliqu\u00e9e. La ligne porte ardha '
  u'candr\u00e2sana, RFY 14/6. Je ne change pas une r\u00e9f\u00e9rence de planche sans l\u2019avoir '
  u'v\u00e9rifi\u00e9e moi-m\u00eame, et je ne l\u2019ai pas encore fait.'),
 (u'Bateau (variante)',
  u'Vous avez \u00e9crit « bateau est dans le recueil EFY, refaire le texte ». Le texte est '
  u'refait. Reste \u00e0 trancher si nav\u00e2sana, que l\u2019ouvrage r\u00e9serve \u00e0 la forme aux genoux '
  u'pli\u00e9s, doit appara\u00eetre ici.'),
 (u'Pilier (sangle)',
  u'2 choses. stambha vritti d\u00e9signe une mani\u00e8re de tenir, pas une posture, et je n\u2019ai '
  u'pas de source qui le rattache \u00e0 cette forme. Et le nom de sa famille est '
  u'« pilier NEW » dans le fichier source, ce qui est s\u00fbrement un reste de travail.'),
 (u'Rocher',
  u'« Y. M. » est tr\u00e8s probablement Ys\u00e9 Masquelier, sans preuve \u00e9crite. Confirmez ou '
  u'je retire les initiales.'),
 (u'demi Lotus',
  u'Cette fiche n\u2019a pas de photo sur le site. Volontaire ou oubli ?'),
 (u'19 postures sans r\u00e9f\u00e9rence RFY',
  u'L\u2019ouvrage les nomme mais aucun num\u00e9ro n\u2019a \u00e9t\u00e9 relev\u00e9 : Bateau variante, B\u00e2ton, '
  u'Barque, Chandelle, D\u00e9esse variante, demi Pince, Diamant, \u00c9querre, \u00c9toile, Enfant '
  u'et Enfant front au sol, Grand \u00e9cart inclin\u00e9, Loquet, Pyramide, Poisson, Pont et '
  u'Pont variante, Repos, Tigre. Leur ligne de source est juste, il manque juste le '
  u'num\u00e9ro de page. \u00c0 relever sur les planches quand vous les aurez sous la main.'),
 (u'Le Ch\u00e2meau et le H\u00e9ros sur le site',
  u'Ils d\u00e9signent toujours la mauvaise image sur before-s.com, celle d\u2019avant le '
  u'renommage « niveau confirm\u00e9 » vers « variante ». Le Pigeon royal est corrig\u00e9.'),
]
for titre, texte in ATTENTE:
    par = doc.add_paragraph()
    par.paragraph_format.space_after = Pt(8)
    r = par.add_run(titre + u'. ')
    r.bold = True
    r.font.color.rgb = VERT
    r2 = par.add_run(texte)
    r2.font.size = Pt(10.5)
    r2.font.color.rgb = VERT

if os.path.exists(SORTIE):
    print(u'ATTENTION : la sortie existe deja, rien n\u2019a ete ecrit.')
    sys.exit(1)
doc.save(SORTIE)
print(SORTIE)
