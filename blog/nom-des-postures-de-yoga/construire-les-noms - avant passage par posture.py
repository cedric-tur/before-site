# -*- coding: utf-8 -*-
"""Pose les noms sanskrit a 2 endroits depuis une seule source.

SOURCE UNIQUE : noms-sanskrit-par-posture.json, dans ce dossier.
  cle   = la FAMILLE de la posture, soit le champ "b" de window.POSTURES
  sk    = nom sanskrit, vide s'il n'en existe aucun d'atteste
  tr    = ce que le nom veut dire, mot a mot
  o     = origine et histoire
  src   = recueil | classique | hahoutoff | before-s

SORTIES
  1. /index.html            la table window.SANSKRIT, lue par la fiche d'une posture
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
T = json.load(io.open(os.path.join(ICI, 'noms-sanskrit-par-posture.json'), encoding='utf-8'))

s = io.open(SITE, encoding='utf-8').read()
P = json.loads(re.search(r'window\.POSTURES = (\[.*?\]);', s, re.S).group(1))

fam = sorted({p['b'] for p in P})
manque = [f for f in fam if f not in T]
trop = [k for k in T if k not in fam]
if manque or trop:
    raise SystemExit('ecart avec le site. manque : %s | en trop : %s' % (manque, trop))

# ---------- 1. la table dans index.html ----------
neuve = 'window.SANSKRIT = ' + json.dumps(T, ensure_ascii=False, separators=(',', ':')) + ';'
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
    entrees.append(dict(nom=base['n'], img=base['i'],
                        vars=[x['n'] for x in lot if x['n'] != base['n']], **T[b]))
entrees.sort(key=lambda e: sansacc(e['nom']).lower())

SRC = {
 'recueil': 'Nom relev\u00e9 dans les recueils de la F\u00e9d\u00e9ration nationale des enseignants de yoga.',
 'classique': 'Nom d\u2019usage international, absent des recueils fran\u00e7ais.',
 'hahoutoff': 'Exercice num\u00e9rot\u00e9 de la lign\u00e9e Nil Hahoutoff (1900-1982).',
 'before-s': 'Nom pos\u00e9 par Before-S, faute de nom attest\u00e9.',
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
         '          <h3>%s</h3>' % H.escape(e['nom']),
         '          <p class="sk%s">%s</p>' % ('' if e['sk'] else ' vide',
             H.escape(e['sk']) if e['sk'] else 'Aucun nom sanskrit')]
    if e['tr']:
        h.append('          <p class="tr">%s</p>' % H.escape(e['tr']))
    h.append('          <p class="o">%s</p>' % H.escape(e['o']))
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

avec = sum(1 for e in entrees if e['sk'])
sans = len(entrees) - avec

p = io.open(PAGE, encoding='utf-8').read()
deb = p.index('    <nav class="lettres"')
fin = p.index('  <aside class="cta">')
p = p[:deb] + corps + '\n\n' + p[fin:]
p = re.sub(r'<li><b>\d+</b> postures</li>', '<li><b>%d</b> postures</li>' % len(entrees), p)
p = re.sub(r'<li><b>\d+</b> avec un nom sanskrit</li>', '<li><b>%d</b> avec un nom sanskrit</li>' % avec, p)
p = re.sub(r'<li><b>\d+</b> sans aucun nom</li>', '<li><b>%d</b> sans aucun nom</li>' % sans, p)
remplacant = '<p>%d postures sur %d n\u2019ont aucun nom sanskrit.' % (sans, len(entrees))
p = re.sub('<p>\\d+ postures sur \\d+ n\u2019ont aucun nom sanskrit\\.',
           lambda m: remplacant, p, count=1)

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
      "description": ((e['sk'] + ', ' + e['tr']) if e['sk'] and e['tr']
                      else (e['sk'] or 'aucun nom sanskrit connu')),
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
