# -*- coding: utf-8 -*-
u"""Ajoute mes annotations en ROUGE dans le document que Cedric a annote en bleu.

Son document n'est jamais reecrit : on ouvre sa copie, on insere des paragraphes
rouges a cote de ce qui a change, et on enregistre sous un nouveau nom. Aucun de
ses paragraphes n'est touche, ni son texte, ni ses consignes CLAUDE.
Demande de Cedric le 22 decembre 2026 : « modifie le document word que j'ai
modifie hier (avec des notes en bleu) et cree une nouvelle version avec des
annotations en rouge qui viennent s'ajouter ».
"""
import io, os, re, sys, json, unicodedata
from docx import Document
from docx.shared import Pt, RGBColor

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.join(ICI, '..', '..')
BUREAU = u'C:/Users/cedri/OneDrive/Bureau/121 fiches de postures/'
ENTREE = BUREAU + u'textes des 121 fiches de postures - a revalider 21 decembre.docx'
SORTIE = BUREAU + (u'textes des 121 fiches de postures - 22 decembre '
                   u'(vos notes bleues et les miennes en rouge).docx')

ROUGE = RGBColor(0xC0, 0x00, 0x00)

h = io.open(os.path.join(RACINE, 'index.html'), encoding='utf-8').read()
K = json.loads(re.search(r'window\.SANSKRIT\s*=\s*(\{.*?\});', h, re.S).group(1))

doc = Document(ENTREE)
pars = doc.paragraphs

SRC_DEB = (u'Sources :', u'Nom d\u2019usage international', u'Exercice de la lign\u00e9e',
           u'Nom fran\u00e7ais pos\u00e9 par Before-S')
META = (u'Nom sanskrit :', u'Nom dans mon \u00e9cole :', u'Note de l\u2019ouvrage :',
        u'votre consigne :', u'avant :')


def pur(s):
    s = unicodedata.normalize('NFD', s).encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-z0-9]', '', s.lower())


def rouge(apres, texte, taille=10, gras_debut=u''):
    u"""Insere un paragraphe rouge juste apres le paragraphe donne."""
    neuf = doc.add_paragraph()
    neuf.paragraph_format.space_after = Pt(3)
    neuf.paragraph_format.left_indent = Pt(18)
    if gras_debut:
        r0 = neuf.add_run(gras_debut)
        r0.bold = True
        r0.font.size = Pt(taille)
        r0.font.color.rgb = ROUGE
    r = neuf.add_run(texte)
    r.font.size = Pt(taille)
    r.font.color.rgb = ROUGE
    apres._p.addnext(neuf._p)
    return neuf


# ---- carte des 121 fiches -------------------------------------------------
fiches = []
i = 0
while i < len(pars):
    if pars[i].style.name == 'Heading 2':
        j, slug = i + 1, None
        i_sk = i_efy = None
        corps, i_corps = [], []
        while j < len(pars) and pars[j].style.name == 'Normal':
            t = pars[j].text.strip()
            if slug is None and re.match(r'^[a-z0-9-]+$', t):
                slug = t
            elif t.startswith(u'Nom sanskrit :'):
                i_sk = j
            elif t.startswith(u'Nom dans mon \u00e9cole :'):
                i_efy = j
            elif t.startswith(META) or t.startswith(SRC_DEB) or not t:
                pass
            else:
                corps.append(t)
                i_corps.append(j)
            j += 1
        fiches.append(dict(slug=slug, titre=i, sk=i_sk, efy=i_efy,
                           corps=i_corps, txt=u' '.join(corps), fin=j - 1))
        i = j
    else:
        i += 1

n_sk = n_efy = n_txt = 0
for f in fiches:
    k = K.get(f['slug'], {})

    # --- nom sanskrit
    sk = (k.get('sk') or u'').strip()
    tr = (k.get('tr') or u'').strip()
    att = (sk + (u', ' + tr if tr else u'')) if sk else u'aucun nom international'
    if f['sk'] is not None:
        vu = pars[f['sk']].text.strip()[len(u'Nom sanskrit :'):].strip()
        if vu != att:
            rouge(pars[f['sk']], att, gras_debut=u'22 d\u00e9cembre, nom sanskrit : ')
            n_sk += 1

    # --- nom dans l'ouvrage
    efy = k.get('efy') or {}
    att2 = u', '.join([x for x in ((efy.get('sk') or u'').strip(),
                                   (efy.get('fr') or u'').strip(),
                                   (efy.get('ref') or u'').strip()) if x])
    if att2:
        anc = pars[f['efy']] if f['efy'] is not None else pars[f['titre']]
        vu2 = (anc.text.strip()[len(u'Nom dans mon \u00e9cole :'):].strip()
               if f['efy'] is not None else u'')
        if vu2 != att2:
            rouge(anc, att2, gras_debut=u'22 d\u00e9cembre, nom de l\u2019ouvrage : ')
            n_efy += 1

    # --- corps du texte
    actuel = (k.get('o') or u'').strip()
    if actuel and pur(f['txt']) != pur(actuel) and f['corps']:
        rouge(pars[f['corps'][-1]], actuel,
              gras_debut=u'22 d\u00e9cembre, texte propos\u00e9 : ')
        n_txt += 1

print(u'inseres : %d noms sanskrit, %d noms d\u2019ouvrage, %d textes' % (n_sk, n_efy, n_txt))

# ---- en-tete : le code couleur -------------------------------------------
rouge(pars[1],
      u'Ce document est le v\u00f4tre, celui que vous avez annot\u00e9 le 21 d\u00e9cembre. '
      u'Rien n\u2019en a \u00e9t\u00e9 retir\u00e9 : vos notes, vos consignes « CLAUDE : » en dor\u00e9 et '
      u'le bleu de ma relecture du 21 sont intacts. Ce qui est AJOUT\u00c9 EN ROUGE est '
      u'ce qui a chang\u00e9 depuis, le 21 au soir et le 22 : les 7 arbitrages que vous '
      u'avez tranch\u00e9s, et les corrections qui en d\u00e9coulent. Une ligne rouge ne '
      u'remplace rien tant que vous ne l\u2019avez pas valid\u00e9e. L\u2019annexe en fin de '
      u'document redit les 7 arbitrages et ce que vous avez d\u00e9cid\u00e9.',
      taille=10)

# ---- annexe des 7 arbitrages ---------------------------------------------
doc.add_page_break()
hd = doc.add_heading(u'', level=1)
r = hd.add_run(u'Ajout du 22 d\u00e9cembre : les 7 points, et ce que vous avez tranch\u00e9')
r.font.color.rgb = ROUGE

ARBITRAGES = [
 (u'1. Tr\u00e9pied',
  u'Le nom de l\u2019ouvrage passe de supta baddha kon\u00e2sana, « Angle couch\u00e9, les jambes '
  u'li\u00e9es », RFY 10/18, \u00e0 janu parshvatan kon\u00e2sana, « posture agenouill\u00e9e de l\u2019angle '
  u'en \u00e9tirement lat\u00e9ral », RFY 14/3. Les lignes 57 et 58 du relev\u00e9 portent le m\u00eame '
  u'num\u00e9ro de photo, 195934 : les 2 noms sont imprim\u00e9s sur la m\u00eame page et la mauvaise '
  u'entr\u00e9e avait \u00e9t\u00e9 retenue. C\u2019est le nom que votre texte explique d\u00e9j\u00e0, « janu le '
  u'genou, parsva le c\u00f4t\u00e9, kona l\u2019angle ». La phrase sur le nom pos\u00e9 par Before-S est '
  u'retir\u00e9e, vous l\u2019aviez d\u00e9j\u00e0 supprim\u00e9e de votre c\u00f4t\u00e9.'),
 (u'2. Les 2 Triangles',
  u'L\u2019\u00e9change reste en place : Triangle porte parivritta trikon\u00e2sana, le triangle en '
  u'rotation, et Triangle inclin\u00e9 porte utthita trikon\u00e2sana, le triangle \u00e9tendu. Vos '
  u'2 en-t\u00eates disaient l\u2019inverse de vos 2 textes. Ajout que vous avez valid\u00e9 : '
  u'« utthita veut dire \u00e9tendu. » en ouverture du Triangle inclin\u00e9. La r\u00e9f\u00e9rence '
  u'illisible de la ligne 115 du relev\u00e9 devient RFY 8/23, chiffre que vous avez lu '
  u'sur la planche. Ma remarque sur cette ligne \u00e9tait fausse et je l\u2019ai retir\u00e9e : '
  u'cette planche est une page de fentes. La r\u00e9f\u00e9rence du Triangle reste RFY 8/19.'),
 (u'3. Grand \u00e9cart',
  u'Le Grand \u00e9cart reprend supta upavishta kon\u00e2sana, « l\u2019angle assis, couch\u00e9 », et sa '
  u'ligne de source repasse \u00e0 l\u2019ouvrage, RFY 10/17. Le Hamac (sangle) garde supta '
  u'trivikram\u00e2sana. J\u2019avais mis trivikram\u00e2sana sur les 2 en d\u00e9duisant la posture d\u2019une '
  u'planche, ce que vous avez interdit : votre nommage \u00e9tait coh\u00e9rent de lui-m\u00eame, '
  u'Grand \u00e9cart et Grand \u00e9cart inclin\u00e9 partagent la racine upavishta kona, le Hamac en '
  u'change. Le Hamac perd son ouverture devenue fausse. Troisi\u00e8me \u00e9cart trouv\u00e9 en '
  u'chemin : l\u2019en-t\u00eate du Hamac portait « l\u2019angle couch\u00e9 », qui est le nom du Grand '
  u'\u00e9cart.'),
 (u'4. Expire et Inspire',
  u'L\u2019\u00c9veil est bien l\u2019Inspire, l\u2019exercice 1. La fiche Expire n\u2019est pas touch\u00e9e. Vous '
  u'avez pos\u00e9 une interdiction nouvelle : ne jamais \u00e9crire que l\u2019\u00e9veil musculaire '
  u'Before-S vient du titre « l\u2019\u00c9veil » de Nil Hahoutoff. Citer le titre est permis, '
  u'en faire l\u2019origine du nom de la m\u00e9thode ne l\u2019est pas. Retir\u00e9 \u00e0 3 endroits : la '
  u'derni\u00e8re phrase du texte Inspire, le titre de section de mes r\u00e9sum\u00e9s Hahoutoff, '
  u'et ma m\u00e9moire, qui l\u2019affirmait depuis le 16 d\u00e9cembre. L\u2019article du blog \u00e9tait '
  u'propre.'),
 (u'5. Croissant de lune, le mot « banane »',
  u'Rien ne change. Vous avez tranch\u00e9 : « on garde tout de la banane, ici c\u2019est '
  u'coh\u00e9rent mais pas autre part. » La fiche garde banan\u00e2sana et « la posture de la '
  u'banane » parce que le texte explique pr\u00e9cis\u00e9ment pourquoi ce nom est bancal. '
  u'Ailleurs le mot reste proscrit. V\u00e9rification faite : il n\u2019appara\u00eet nulle part '
  u'ailleurs dans ce qui est publi\u00e9.'),
 (u'6. demi Lune assis',
  u'L\u2019entr\u00e9e de l\u2019ouvrage est rang\u00e9e : sanskrit ardha paryank\u00e2sana en flexion '
  u'lat\u00e9rale, r\u00e9f\u00e9rence RFY 14/31, nom fran\u00e7ais vide parce que l\u2019ouvrage n\u2019en donne '
  u'pas. Mon texte soudait 2 entr\u00e9es de 2 pages diff\u00e9rentes en un nom qui n\u2019existe '
  u'nulle part. Les 2 sont maintenant dites s\u00e9par\u00e9ment. J\u2019ai aussi retir\u00e9 une phrase '
  u'que j\u2019avais d\u00e9duite d\u2019une planche, « le buste se penche franchement sur le c\u00f4t\u00e9 '
  u'et les 2 ischions restent pos\u00e9s » : aucune source ne la porte. Si une description '
  u'du corps doit figurer ici, elle devra venir de vous.'),
 (u'7. Papillon et \u00c9toile',
  u'Le croisement est confirm\u00e9 : l\u2019ouvrage donne t\u00e2r\u00e2sana, « l\u2019\u00c9toile », au Papillon, '
  u'RFY 10/13, et « l\u2019As de c\u0153ur » \u00e0 sa forme pench\u00e9e. Le nom \u00c9toile de la posture '
  u'debout est celui de Before-S. Je proposais de remettre votre phrase sur '
  u'bhadr\u00e2sana, vous avez refus\u00e9 : « il y a d\u00e9j\u00e0 beaucoup trop d\u2019informations pour '
  u'cette posture, sinon on s\u2019y perd. » Elle n\u2019est pas remise. La phrase « 4 images '
  u'pour une seule posture » est gard\u00e9e, vous l\u2019avez confirm\u00e9e.'),
]
for titre, texte in ARBITRAGES:
    par = doc.add_paragraph()
    par.paragraph_format.space_after = Pt(8)
    r = par.add_run(titre + u'. ')
    r.bold = True
    r.font.color.rgb = ROUGE
    r2 = par.add_run(texte)
    r2.font.size = Pt(10.5)
    r2.font.color.rgb = ROUGE

# ---- ce qui reste en attente de vous -------------------------------------
hd = doc.add_heading(u'', level=1)
r = hd.add_run(u'Ajout du 22 d\u00e9cembre : ce qui attend encore votre r\u00e9ponse')
r.font.color.rgb = ROUGE

ATTENTE = [
 (u'demi Lune',
  u'Votre consigne « reprend la photo en bas \u00e0 gauche ekapada ardha candr\u00e2sana 14/8 '
  u'c\u2019est celle l\u00e0 que je pratique » n\u2019est PAS appliqu\u00e9e. La ligne porte encore '
  u'ardha candr\u00e2sana, RFY 14/6. Je ne change pas une r\u00e9f\u00e9rence de photo sans l\u2019avoir '
  u'v\u00e9rifi\u00e9e sur la planche, et je ne l\u2019ai pas encore fait.'),
 (u'Bateau (variante)',
  u'Vous avez \u00e9crit « bateau est dans le recueil EFY, refaire le texte ». Le texte '
  u'rouge propos\u00e9 est sur la fiche. Il reste \u00e0 trancher si navâsana, que l\u2019ouvrage '
  u'r\u00e9serve \u00e0 la forme aux genoux pli\u00e9s, doit appara\u00eetre ici.'),
 (u'Pilier (sangle)',
  u'Reste \u00e0 v\u00e9rifier stambha vritti : le mot d\u00e9signe une mani\u00e8re de tenir, pas une '
  u'posture, et je n\u2019ai pas de source qui le rattache \u00e0 cette forme.'),
 (u'Rocher',
  u'« Y. M. » est tr\u00e8s probablement Ys\u00e9 Masquelier, mais je n\u2019ai pas de preuve \u00e9crite. '
  u'Confirmez-le ou je retire les initiales.'),
 (u'demi Lotus',
  u'Cette fiche n\u2019a pas de photo sur le site. Volontaire ou oubli ?'),
 (u'Les 40 consignes « CLAUDE : »',
  u'Elles sont toutes relev\u00e9es, aucune n\u2019est trait\u00e9e dans ce document en dehors des '
  u'textes rouges ci-dessus. On les prend une par une quand vous aurez valid\u00e9 le '
  u'rouge.'),
]
for titre, texte in ATTENTE:
    par = doc.add_paragraph()
    par.paragraph_format.space_after = Pt(8)
    r = par.add_run(titre + u'. ')
    r.bold = True
    r.font.color.rgb = ROUGE
    r2 = par.add_run(texte)
    r2.font.size = Pt(10.5)
    r2.font.color.rgb = ROUGE

if os.path.exists(SORTIE):
    print(u'ATTENTION : la sortie existe deja, rien n\u2019a ete ecrit.')
    print(SORTIE)
    sys.exit(1)
doc.save(SORTIE)
print(SORTIE)
