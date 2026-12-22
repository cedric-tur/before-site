# -*- coding: utf-8 -*-
u"""Sort le Word des 121 fiches avec MES ajouts en bleu, pour revalidation.

Demande de Cedric le 21 decembre 2026 :
  « Tout ce que tu vas modifier / ajouter, ecris le en bleu pour que je puisse
    ensuite, REvalider. »

Le texte de reference est le sien, celui qu'il a corrige le 21 decembre au
matin, repris dans cedric-structure.json. Tout mot que je ne reprends pas de
lui sort en bleu : nom sanskrit, titre, texte, ligne de source.

N'ECRASE JAMAIS son document : il ecrit dans un fichier a lui.

    python -I construire-relecture-bleu.py
"""
import io, re, json, os, sys, difflib, unicodedata
from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.join(ICI, '..', '..')
SCRATCH = u'C:/Users/cedri/AppData/Local/Temp/claude/fa739e47ae76869f/fe258d4c-9e06-4d7a-abe9-8f8c229ed027/scratchpad/'
SORTIE = (u'C:/Users/cedri/OneDrive/Bureau/121 fiches de postures/'
          u'textes des 121 fiches de postures - a revalider 22 decembre (rouge).docx')

BLEU = RGBColor(0xC0, 0x00, 0x00)   # rouge, demande de Cedric le 22 decembre
GRIS = RGBColor(0x80, 0x80, 0x80)
DORE = RGBColor(0xB0, 0x7A, 0x1E)

h = io.open(os.path.join(RACINE, 'index.html'), encoding='utf-8').read()
P = json.loads(re.search(r'window\.POSTURES\s*=\s*(\[.*?\]);', h, re.S).group(1))
K = json.loads(re.search(r'window\.SANSKRIT\s*=\s*(\{.*?\});', h, re.S).group(1))

CED = json.load(io.open(SCRATCH + u'cedric-structure.json', encoding='utf-8'))
RAP = json.load(io.open(SCRATCH + u'rapport-bleu.json', encoding='utf-8'))
ECRITS = set(x[0] for x in RAP['texte_claude'])

AVANT = json.loads(re.search(
    r'window\.POSTURES\s*=\s*(\[.*?\]);',
    io.open(SCRATCH + u'index-avant-21dec-20261221-1700.html', encoding='utf-8').read(),
    re.S).group(1))
NOM_AVANT = {p['s']: p['n'] for p in AVANT}

SRC = {
    'manuel': u'Sources : les 2 recueils de postures de la Fédération nationale '
              u'des enseignants de yoga.',
    'classique': u'Nom d’usage international, absent des 2 recueils français.',
    'hahoutoff': u'Exercice de la lignée Nil Hahoutoff (1900-1982).',
    'before-s': u'Nom français posé par Before-S.',
}

MARQUE = re.compile(
    u'(\\(?\\s*claude\\s*[:;\u2013-].*?\\)|CLAUDE[^.]*|REFAIRE[^.]*|TEXTE \u00e0 refaire)', re.I)


def texte_cedric(slug):
    e = CED.get(slug)
    if not e:
        return u''
    out = []
    for l in e['texte']:
        r = MARQUE.sub(u'', l)
        r = re.sub(u'\\s{2,}', u' ', r).strip()
        r = re.sub(u'^[.,;:]\\s*', u'', r)
        if r:
            out.append(r)
    return u' '.join(out)


def consignes(slug):
    e = CED.get(slug)
    if not e:
        return []
    out = []
    for l in e['texte']:
        for m in MARQUE.finditer(l):
            out.append(m.group(0).strip())
    return out


def pur(s):
    s = unicodedata.normalize('NFD', s).encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-z0-9]', '', s.lower())


def ecrire_diff(par, avant, apres, taille=11):
    u"""Pose apres dans le paragraphe, en bleu pour ce qui n'est pas de Cedric."""
    ma = re.findall(u'\\S+\\s*', avant)
    mb = re.findall(u'\\S+\\s*', apres)
    sm = difflib.SequenceMatcher(None, [pur(x) for x in ma], [pur(x) for x in mb])
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if j1 == j2:
            continue
        bout = u''.join(mb[j1:j2])
        r = par.add_run(bout)
        r.font.size = Pt(taille)
        if tag != 'equal':
            r.font.color.rgb = BLEU
    return par


def ligne(titre, valeur, bleu=False, italique=False):
    par = doc.add_paragraph()
    par.paragraph_format.space_after = Pt(2)
    r = par.add_run(titre + u' : ')
    r.bold = True
    r.font.size = Pt(9.5)
    r2 = par.add_run(valeur)
    r2.italic = italique
    r2.font.size = Pt(10.5)
    if bleu:
        r.font.color.rgb = BLEU
        r2.font.color.rgb = BLEU
    return par


def petit(texte, couleur=GRIS, taille=8.5):
    par = doc.add_paragraph()
    par.paragraph_format.space_after = Pt(2)
    r = par.add_run(texte)
    r.font.size = Pt(taille)
    r.font.color.rgb = couleur
    return par


familles = {}
for p in P:
    familles.setdefault(p['b'], []).append(p)

doc = Document()
st = doc.styles['Normal']
st.font.name = 'Calibri'
st.font.size = Pt(11)

doc.add_heading(u'Les 121 fiches de postures, à revalider', level=0)
p = doc.add_paragraph(
    u'Tout ce qui est en rouge vient de moi et attend votre accord. Ce qui est en '
    u'noir est votre texte, mot pour mot. Le rouge couvre 3 choses : votre '
    u'relecture du 21 décembre appliquée (les 41 textes que vous m’avez demandé '
    u'd’écrire, les corrections de frappe, les noms sanskrit remis en forme '
    u'française, les 4 renommages), les 7 arbitrages que vous avez tranchés dans '
    u'la nuit du 21 au 22 décembre, et le nom de l’ouvrage là où il a changé. '
    u'L’annexe à la fin redit les 7 arbitrages et ce que vous avez décidé pour '
    u'chacun. Les consignes « CLAUDE : » que vous avez laissées dans vos fiches '
    u'sont reportées en doré, elles ne sont pas encore traitées.')
p.runs[0].italic = True

# --- les 7 arbitrages de la nuit du 21 au 22 decembre ---------------------
# Ils ne sont pas dans RAP, qui date du 21 a 17 h, donc les lignes qu'ils
# touchent sont marquees a la main. Source : _arbitrages-21-decembre.md
ARB_ECOLE = {        # ligne "Nom dans mon ecole" changee par un arbitrage
    'trepied': u'avant : supta baddha konâsana, Angle couché les jambes liées, RFY 10/18',
    'demi-lune-assis': u'avant : le champ français portait les références et la case '
                       u'référence était vide',
}
ARB_SK = {           # ligne "Nom sanskrit" changee par un arbitrage
    'grand-ecart': u'avant : supta trivikramâsana, nom d’usage international',
}

n_post = 0
sk_bleu = 0
titre_bleu = 0

for fam in sorted(familles, key=lambda s: s.lower()):
    lot = familles[fam]
    doc.add_heading(u'%s  (%d posture%s)' % (fam, len(lot),
                                             u's' if len(lot) > 1 else u''), level=1)
    for p in lot:
        n_post += 1
        k = K.get(p['s'], {})
        ancien_nom = NOM_AVANT.get(p['s'], p['n'])
        hd = doc.add_heading(u'', level=2)
        if ancien_nom != p['n']:
            titre_bleu += 1
            r = hd.add_run(p['n'])
            r.font.color.rgb = BLEU
            r2 = hd.add_run(u'   (avant : %s)' % ancien_nom)
            r2.font.size = Pt(9)
            r2.font.color.rgb = BLEU
        else:
            hd.add_run(p['n'])
        if p.get('c'):
            r = hd.add_run(u'   [masquée du répertoire]')
            r.font.size = Pt(9)

        sp = doc.add_paragraph()
        sp.paragraph_format.space_after = Pt(4)
        r = sp.add_run(p['s'])
        r.font.size = Pt(8.5)
        r.font.color.rgb = GRIS

        sk = (k.get('sk') or u'').strip()
        tr = (k.get('tr') or u'').strip()
        efy = k.get('efy') or {}
        esk = (efy.get('sk') or u'').strip()
        efr = (efy.get('fr') or u'').strip()
        ref = (efy.get('ref') or u'').strip()

        chg = [x for x in RAP['sanskrit'] if x[0] in (p['s'], p['b'])]
        arb_s = ARB_SK.get(p['s'])
        if arb_s and not chg:
            chg = [(p['s'], arb_s.replace(u'avant : ', u''))]
        if sk:
            ligne(u'Nom sanskrit', sk + (u', ' + tr if tr else u''),
                  bleu=bool(chg), italique=True)
        else:
            ligne(u'Nom sanskrit', u'aucun nom international', bleu=bool(chg))
        if chg:
            sk_bleu += 1
            petit(u'avant : %s' % (chg[0][1] or u'aucun'), couleur=BLEU)

        arb_e = ARB_ECOLE.get(p['s'])
        if esk or efr:
            ligne(u'Nom dans mon école',
                  u', '.join([x for x in (esk, efr, ref) if x]),
                  bleu=bool(arb_e))
        if arb_e:
            petit(arb_e, couleur=BLEU)
        if efy.get('note'):
            ligne(u'Note de l’ouvrage', efy['note'])

        dem = consignes(p['s'])
        if dem:
            petit(u'votre consigne : ' + u' / '.join(dem), couleur=DORE)

        corps = doc.add_paragraph()
        corps.paragraph_format.space_before = Pt(6)
        corps.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        if p['s'] in ECRITS:
            # fiche entierement reecrite a sa demande : tout le texte est de moi
            r = corps.add_run(k.get('o', u''))
            r.font.color.rgb = BLEU
        else:
            ecrire_diff(corps, texte_cedric(p['s']), k.get('o', u''))

        chs = [x for x in RAP['src'] if x[0] == p['b']]
        s = doc.add_paragraph()
        s.paragraph_format.space_after = Pt(14)
        r = s.add_run(SRC.get(k.get('src', ''), u''))
        r.font.size = Pt(8.5)
        r.font.color.rgb = BLEU if chs else GRIS

# --- annexe ---------------------------------------------------------------
doc.add_page_break()
doc.add_heading(u'Annexe : les 7 points, et ce que vous avez tranché', level=1)
doc.add_paragraph(
    u'Ces 7 points venaient chacun d’une contradiction entre 2 de nos fichiers ou '
    u'entre une photo et un nom. Vous les avez tous tranchés dans la nuit du 21 au '
    u'22 décembre. Ce qui suit redit votre décision, pour que vous puissiez la '
    u'vérifier sur la fiche correspondante.')

ARBITRAGES = [
 (u'1. Trépied',
  u'Le nom de l’ouvrage passe de supta baddha konâsana, « Angle couché, les jambes '
  u'liées », RFY 10/18, à janu parshvatan konâsana, « posture agenouillée de l’angle '
  u'en étirement latéral », RFY 14/3. Les lignes 57 et 58 du relevé portent le même '
  u'numéro de photo, 195934 : les 2 noms sont imprimés sur la même page et la '
  u'mauvaise entrée avait été retenue. C’est le nom que votre texte explique déjà, '
  u'« janu le genou, parsva le côté, kona l’angle ». La phrase coupée « Before-S a '
  u'posé le nom » est retirée, vous l’aviez déjà supprimée de votre côté.'),
 (u'2. Les 2 Triangles',
  u'L’échange reste en place : Triangle porte parivritta trikonâsana, le triangle en '
  u'rotation, et Triangle incliné porte utthita trikonâsana, le triangle étendu. Vos '
  u'2 en-têtes disaient l’inverse de vos 2 textes. Ajout que vous avez validé : '
  u'« utthita veut dire étendu. » en ouverture du Triangle incliné. La référence '
  u'illisible de la ligne 115 du relevé devient RFY 8/23, chiffre que vous avez lu '
  u'sur la planche. Ma remarque sur cette ligne était fausse et je l’ai retirée : '
  u'cette planche est une page de fentes. La référence du Triangle reste RFY 8/19.'),
 (u'3. Grand écart',
  u'Le Grand écart reprend supta upavishta konâsana, « l’angle assis, couché », et sa '
  u'ligne de source repasse à l’ouvrage, RFY 10/17. Le Hamac (sangle) garde supta '
  u'trivikramâsana. J’avais mis trivikramâsana sur les 2 en déduisant la posture d’une '
  u'planche, ce que vous avez interdit : votre nommage était cohérent de lui-même, '
  u'Grand écart et Grand écart incliné partagent la racine upavishta kona, le Hamac '
  u'en change. Le Hamac perd son ouverture devenue fausse et « on cible la même '
  u'cible » devient « la même chose ». Troisième écart trouvé en chemin : l’en-tête '
  u'du Hamac portait « l’angle couché », qui est le nom du Grand écart.'),
 (u'4. Expire et Inspire',
  u'L’Éveil est bien l’Inspire, l’exercice 1. La fiche Expire n’est pas touchée. Vous '
  u'avez posé une interdiction nouvelle : ne jamais écrire que l’éveil musculaire '
  u'Before-S vient du titre « l’Éveil » de Nil Hahoutoff. Citer le titre est permis, '
  u'en faire l’origine du nom de la méthode ne l’est pas. Retiré à 3 endroits : la '
  u'dernière phrase du texte Inspire, le titre de section de mes résumés Hahoutoff, '
  u'et ma mémoire, qui l’affirmait depuis le 16 décembre. L’article du blog était '
  u'propre.'),
 (u'5. Croissant de lune, le mot « banane »',
  u'Rien ne change. Vous avez tranché : « on garde tout de la banane, ici c’est '
  u'cohérent mais pas autre part. » La fiche garde bananâsana et « la posture de la '
  u'banane » parce que le texte explique précisément pourquoi ce nom est bancal. '
  u'Ailleurs le mot reste proscrit. Vérification faite : il n’apparaît nulle part '
  u'ailleurs dans ce qui est publié.'),
 (u'6. demi Lune assis',
  u'L’entrée de l’ouvrage est rangée : sanskrit ardha paryankâsana en flexion '
  u'latérale, référence RFY 14/31, nom français vide parce que l’ouvrage n’en donne '
  u'pas. Mon texte soudait 2 entrées de 2 pages différentes en un nom qui n’existe '
  u'nulle part. Les 2 sont maintenant dites séparément. J’ai aussi retiré une phrase '
  u'que j’avais déduite d’une planche, « le buste se penche franchement sur le côté '
  u'et les 2 ischions restent posés » : aucune source ne la porte. Si une '
  u'description du corps doit figurer ici, elle devra venir de vous.'),
 (u'7. Papillon et Étoile',
  u'Le croisement est confirmé : l’ouvrage donne târâsana, « l’Étoile », au '
  u'Papillon, RFY 10/13, et « l’As de cœur » à sa forme penchée. Le nom Étoile de la '
  u'posture debout est celui de Before-S. Je proposais de remettre votre phrase sur '
  u'bhadrâsana, vous avez refusé : « il y a déjà beaucoup trop d’informations pour '
  u'cette posture, sinon on s’y perd. » Elle n’est pas remise. La phrase « 4 images '
  u'pour une seule posture » est gardée, vous l’avez confirmée.'),
]
for titre, texte in ARBITRAGES:
    par = doc.add_paragraph()
    par.paragraph_format.space_after = Pt(8)
    r = par.add_run(titre + u'. ')
    r.bold = True
    r2 = par.add_run(texte)
    r2.font.size = Pt(10.5)

doc.add_heading(u'Les 4 renommages', level=1)
tb = doc.add_table(rows=1, cols=3)
tb.style = 'Light Grid Accent 1'
for i, lab in enumerate((u'Slug', u'Avant', u'Après')):
    c = tb.rows[0].cells[i].paragraphs[0].add_run(lab)
    c.bold = True
for s, a, b in RAP['renommage']:
    c = tb.add_row().cells
    c[0].text, c[1].text, c[2].text = s, a, b
for row in tb.rows:
    for c in row.cells:
        for par in c.paragraphs:
            for r in par.runs:
                r.font.size = Pt(9)

doc.add_heading(u'Les %d corrections de frappe' % len(RAP['forme']), level=1)
for slug, a, b in RAP['forme']:
    petit(u'%s : « %s » devient « %s »' % (slug, a, b), couleur=BLEU, taille=9.5)

if os.path.exists(SORTIE):
    print(u'ATTENTION : %s existe deja, il est remplace.' % os.path.basename(SORTIE))
doc.save(SORTIE)
print(u'%d postures, %d familles' % (n_post, len(familles)))
print(u'%d noms sanskrit en bleu, %d titres renommes' % (sk_bleu, titre_bleu))
print(SORTIE)
