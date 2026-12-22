# -*- coding: utf-8 -*-
"""Pose les noms des postures a 2 endroits depuis une seule source.

SOURCES
  noms-sanskrit-par-posture.json   le nom sanskrit international et son histoire
    familles  1 entree par famille de posture, soit le champ "b" de window.POSTURES
    postures  surcharge d'une posture precise, par son slug ; les champs absents
              sont herites de sa famille
  efy-par-posture.json             le nom que les 2 recueils de la Federation
    nationale des enseignants de yoga donne, posture par posture

SORTIES
  1. /index.html            la table window.SANSKRIT, indexee par SLUG, lue par
                           la fiche d'une posture
  2. /noms-des-postures/    la page publique, 1 carte par famille

Pour corriger un nom : corriger le JSON, puis relancer ce script.
Ne jamais corriger les 2 sorties a la main, elles divergeraient.

    python -I construire-les-noms.py
"""
import io, json, os, re, sys, unicodedata, html as H
sys.stdout.reconfigure(encoding='utf-8')

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.abspath(os.path.join(ICI, '..', '..'))
SITE = os.path.join(RACINE, 'index.html')
PAGE = os.path.join(RACINE, 'noms-des-postures', 'index.html')
SRC_SK = json.load(io.open(os.path.join(ICI, 'noms-sanskrit-par-posture.json'), encoding='utf-8'))
T = SRC_SK['familles']
SURCHARGE = SRC_SK['postures']
EFY = json.load(io.open(os.path.join(ICI, 'efy-par-posture.json'), encoding='utf-8'))['postures']

s = io.open(SITE, encoding='utf-8').read()
P = json.loads(re.search(r'window\.POSTURES = (\[.*?\]);', s, re.S).group(1))

fam = sorted({p['b'] for p in P})
manque = [f for f in fam if f not in T]
trop = [k for k in T if k not in fam]
if manque or trop:
    raise SystemExit('ecart avec le site. manque : %s | en trop : %s' % (manque, trop))
slugs = {p['s'] for p in P}
inconnus = sorted(set(SURCHARGE) - slugs) + sorted(set(EFY) - slugs)
if inconnus:
    raise SystemExit('slug inconnu du site : %s' % inconnus)
sans_efy = sorted(slugs - set(EFY))
if sans_efy:
    raise SystemExit('postures sans ligne EFY : %s' % sans_efy)

def typo(t):
    """Colle le guillemet a son texte par une espace insecable, sinon il part
    seul a la ligne suivante."""
    if not isinstance(t, str):
        return t
    return t.replace('\u00ab ', '\u00ab\u00a0').replace(' \u00bb', '\u00a0\u00bb')


# ---------- 1. la table dans index.html, 1 entree par POSTURE ----------
# Chaque posture part du texte de sa famille, recoit sa surcharge s'il y en a
# une, puis le nom de l ouvrage. Les champs vides ne sont pas ecrits, pour que la
# table reste lisible et legere.
PAR_SLUG = {}
for p in P:
    e = dict(T[p['b']])
    e.update(SURCHARGE.get(p['s'], {}))
    ef = EFY[p['s']]
    efy = {k: ef[k] for k in ('sk', 'fr', 'ref') if ef.get(k)}
    if efy:
        e['efy'] = efy
    PAR_SLUG[p['s']] = {k: typo(v) for k, v in e.items() if v != ''}

neuve = 'window.SANSKRIT = ' + json.dumps(PAR_SLUG, ensure_ascii=False, separators=(',', ':')) + ';'
s2, n = re.subn(r'window\.SANSKRIT = \{.*?\};', lambda m: neuve, s, count=1, flags=re.S)
if n != 1:
    raise SystemExit('window.SANSKRIT introuvable dans index.html')
io.open(SITE, 'w', encoding='utf-8').write(s2)

# ---------- 2. la page publique ----------
def sansacc(t):
    return unicodedata.normalize('NFD', t).encode('ascii', 'ignore').decode()

par_fam = {}
for p in P:
    par_fam.setdefault(p['b'], []).append(p)
entrees = []
for b, lot in par_fam.items():
    base = min(lot, key=lambda x: len(x['n']))
    e = dict(T[b])
    e.update(SURCHARGE.get(base['s'], {}))
    entrees.append(dict(nom=base['n'], img=base['i'], slug=base['s'],
                        efy=EFY[base['s']],
                        vars=[x['n'] for x in lot if x['n'] != base['n']], **e))
entrees.sort(key=lambda e: sansacc(e['nom']).lower())

SRC = {
 'manuel': 'Sources : les 2 recueils de postures de la F\u00e9d\u00e9ration nationale '
           'des enseignants de yoga.',
 'classique': 'Nom d\u2019usage international, absent des 2 recueils fran\u00e7ais.',
 'hahoutoff': 'Exercice de la lign\u00e9e Nil Hahoutoff (1900-1982).',
 'before-s': 'Nom fran\u00e7ais pos\u00e9 par Before-S.',
}

vus = {}
for e in entrees:
    vus.setdefault(sansacc(e['nom'])[0].upper(), []).append(e)
LETTRES = sorted(vus)

def carte(e):
    cle = re.sub(r'[^a-z0-9]+', '-', sansacc(e['nom']).lower()).strip('-')
    h = ['      <article class="pos" id="p-%s">' % cle,
         '        <div class="pos__img"><img src="%s" alt="Posture de yoga %s" loading="lazy" '
         'decoding="async" width="112" height="112"></div>' % (e['img'], H.escape(e['nom'])),
         '        <div class="pos__corps">',
         '          <h3>%s</h3>' % H.escape(e['nom'])]
    # les 3 noms en regard : le sanskrit international, ce qu'il veut dire,
    # et celui que les 2 recueils de la federation impriment
    lig = ['          <dl class="noms">']
    lig.append('            <div><dt>Nom sanskrit</dt><dd%s>%s</dd></div>' % (
        '' if e['sk'] else ' class="vide"',
        '<i>%s</i>' % H.escape(e['sk']) if e['sk'] else 'aucun nom international'))
    if e['tr']:
        lig.append('            <div><dt>Traduction</dt><dd>%s</dd></div>' % H.escape(e['tr']))
    ef = e['efy']
    bout = '<i>%s</i>' % H.escape(ef['sk'], quote=False) if ef.get('sk') else ''
    if ef.get('fr'):
        bout += (', ' if bout else '') + H.escape(ef['fr'], quote=False)
    if ef.get('ref'):
        bout += ' <span class="ref">%s</span>' % H.escape(ef['ref'])
    if bout:
        lig.append('            <div><dt>Ouvrage de mon \u00e9cole</dt><dd>%s</dd></div>' % bout)
    lig.append('          </dl>')
    h += lig
    # Les sauts de ligne du document de Cedric font de vrais paragraphes.
    for bout in e['o'].split(u'\n'):
        bout = bout.strip()
        if bout:
            h.append('          <p class="o">%s</p>' % H.escape(typo(bout), quote=False))
    if e['vars']:
        h.append('          <ul class="vars">' + ''.join('<li>%s</li>' % H.escape(v) for v in e['vars']) + '</ul>')
    h += ['          <p class="src">%s</p>' % SRC[e['src']], '        </div>', '      </article>']
    return '\n'.join(h)

corps = ['    <nav class="lettres" aria-label="Aller \u00e0 une lettre">']
corps += ['      <a href="#l-%s">%s</a>' % (L, L) for L in LETTRES]
corps.append('    </nav>')
for L in LETTRES:
    corps += ['    <section class="groupe" id="l-%s">' % L, '      <h2>%s</h2>' % L,
              '      <div class="grille">'] + [carte(e) for e in vus[L]] + \
             ['      </div>', '    </section>']
corps = '\n'.join(corps)

# Un nom sanskrit peut venir de l'usage international ou des seuls recueils
# francais : les 2 comptent, et la fiche les montre sur 2 lignes distinctes.
avec = sum(1 for e in entrees if e['sk'] or e['efy'].get('sk'))
sans = len(entrees) - avec
sans_international = sum(1 for e in entrees if not e['sk'])
seulement_recueil = sans_international - sans

p = io.open(PAGE, encoding='utf-8').read()
deb = p.index('    <nav class="lettres"')
fin = p.index('  <aside class="cta">')
p = p[:deb] + corps + '\n\n' + p[fin:]
p = re.sub(r'<li><b>\d+</b> postures</li>', '<li><b>%d</b> postures</li>' % len(entrees), p)
p = re.sub(r'<li><b>\d+</b> avec un nom sanskrit</li>', '<li><b>%d</b> avec un nom sanskrit</li>' % avec, p)
p = re.sub(r'<li><b>\d+</b> sans aucun nom</li>', '<li><b>%d</b> sans aucun nom</li>' % sans, p)
remplacant = ('<p>%d postures sur %d n\u2019ont aucun nom sanskrit, ni dans les 2 recueils '
              'ni ailleurs.' % (sans, len(entrees)))
p = re.sub('<p>\\d+ postures sur \\d+ n\u2019ont aucun nom sanskrit[^.]*\\.',
           lambda m: remplacant, p, count=1)
# la phrase qui suit porte le second chiffre, celles que seul l’ouvrage nomme
p = re.sub('<b>\\d+</b> que seul l’ouvrage nomme',
           '<b>%d</b> que seul l’ouvrage nomme' % seulement_recueil, p)
# le compte des entrees relevees dans les 2 recueils de la federation, present
# dans le commentaire d'en-tete et dans les 2 descriptions pour les moteurs.
# Il etait reste a 73 apres les corrections du 17 decembre, d'ou ces 3 reprises.
releve = sum(1 for e in entrees if e['src'] == 'manuel')
p = re.sub(r'\d+ des 90 entr\u00e9es portent un nom relev\u00e9 dans ces recueils\. Les \d+ autres',
           '%d des 90 entr\u00e9es portent un nom relev\u00e9 dans ces recueils. Les %d autres'
           % (releve, len(entrees) - releve), p)
p = re.sub(r'\d+ postures sur 90 portent un nom relev\u00e9',
           '%d postures sur 90 portent un nom relev\u00e9' % releve, p)

ld = json.dumps({
 "@context": "https://schema.org",
 "@graph": [
  {"@type": "DefinedTermSet", "@id": "https://before-s.com/noms-des-postures/#lexique",
   "name": "Les 90 postures de yoga, leur nom sanskrit et sa signification",
   "description": "Le nom sanskrit de %d postures de yoga, ce que chaque nom veut dire mot \u00e0 mot "
                  "et d\u2019o\u00f9 il vient." % len(entrees),
   "inLanguage": "fr-FR", "url": "https://before-s.com/noms-des-postures/",
   "creator": {"@id": "https://before-s.com/auteur/#person"},
   "hasDefinedTerm": [
     {"@type": "DefinedTerm", "name": e['nom'],
      # a defaut de nom international, celui des recueils francais, qui en donnent
      # un a 7 postures que l'usage courant ne nomme pas
      "description": ((e['sk'] + ', ' + e['tr']) if e['sk'] and e['tr']
                      else (e['sk'] or e['efy'].get('sk') or 'aucun nom sanskrit connu')),
      "inDefinedTermSet": "https://before-s.com/noms-des-postures/#lexique"} for e in entrees]},
  {"@type": "BreadcrumbList", "itemListElement": [
    {"@type": "ListItem", "position": 1, "name": "Accueil", "item": "https://before-s.com/"},
    {"@type": "ListItem", "position": 2, "name": "Les noms des postures",
     "item": "https://before-s.com/noms-des-postures/"}]},
 ]}, ensure_ascii=False, indent=1)
p = re.sub(r'(<script type="application/ld\+json">\n).*?(\n</script>)',
           lambda m: m.group(1) + ld + m.group(2), p, count=1, flags=re.S)
io.open(PAGE, 'w', encoding='utf-8').write(p)

print('%d familles | %d avec un nom sanskrit | %d sans' % (len(entrees), avec, sans))
print('index.html et noms-des-postures/index.html a jour')
