"""Génère le panneau d'activité à partir des données publiques de GitHub.

Lancé chaque semaine par .github/workflows/stats.yml (variable GITHUB_TOKEN facultative).
En cas de réponse inattendue, le script s'arrête sans toucher aux images existantes.
"""
import datetime as dt
import json
import os
import re
import urllib.request
from collections import Counter

from svgkit import CARTE, ROUGE, TEXTE, Svg

LOGIN = "Joaslde"
MOIS = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."]


def lire(url):
    entetes = {"User-Agent": "profil-readme"}
    if url.startswith("https://api.github.com/") and os.environ.get("GITHUB_TOKEN"):
        entetes["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    with urllib.request.urlopen(urllib.request.Request(url, headers=entetes), timeout=30) as r:
        return r.read().decode("utf-8")


def calendrier():
    """Liste triée de (date, nombre, niveau 0 à 4) sur les 12 derniers mois."""
    page = lire(f"https://github.com/users/{LOGIN}/contributions")
    nombres = {}
    for cible, texte in re.findall(r'<tool-tip[^>]*\bfor="([^"]+)"[^>]*>([^<]*)', page):
        n = re.match(r"([\d,]+) contribution", texte)
        nombres[cible] = int(n.group(1).replace(",", "")) if n else 0
    jours = []
    for td in re.findall(r"<td[^>]*data-date=[^>]*>", page):
        a = dict(re.findall(r'([\w-]+)="([^"]*)"', td))
        jours.append((dt.date.fromisoformat(a["data-date"]), nombres[a["id"]], int(a["data-level"])))
    jours.sort()
    if len(jours) < 360 or not any(n for _, n, _ in jours):
        raise SystemExit("Calendrier GitHub illisible : images conservées telles quelles.")
    return jours


def depots():
    liste = json.loads(lire(f"https://api.github.com/users/{LOGIN}/repos?per_page=100"))
    langages = Counter()
    for d in liste:
        if not d["fork"]:
            langages.update(json.loads(lire(d["languages_url"])))
    return len(liste), langages


def lisse(pts):
    d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        m = (x1 + x2) / 2
        d += f"C{m:.1f} {y1:.1f} {m:.1f} {y2:.1f} {x2:.1f} {y2:.1f}"
    return d


def dessiner(mobile, jours, nb_depots, langages):
    w, h = (480, 850) if mobile else (900, 560)
    m = 18 if mobile else 22
    s = Svg(w, h, "Mon activité GitHub")
    s.panneau()
    s.css.append("@keyframes o{0%,12%,100%{opacity:0}5%{opacity:.55}}.o{opacity:0;animation:o 7s infinite}"
                 "@keyframes t{0%{stroke-dashoffset:2600}30%,100%{stroke-dashoffset:0}}.t{stroke-dasharray:2600;animation:t 10s ease-out both}"
                 "@keyframes q{0%{transform:scaleX(0)}100%{transform:none}}.q{transform-box:fill-box;transform-origin:left;animation:q 1.6s ease-out both}")

    def carte(x, y, cw, ch, t=None):
        s.add(f'<rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="12" fill="{CARTE}" stroke="{TEXTE}" stroke-opacity=".08"/>')
        if t:
            s.add(f'<rect x="{x + 18}" y="{y + 18}" width="4" height="14" fill="{ROUGE}"/>',
                  s.texte(t, x + 30, y + 31, 14, "titre-moyen", espace=.5))

    total = sum(n for _, n, _ in jours)
    actifs = sum(1 for _, n, _ in jours if n)
    serie = record = 0
    for _, n, _ in jours:
        serie = serie + 1 if n else 0
        record = max(record, serie)
    chiffres = [(total, "contributions en 12 mois"), (actifs, "jours actifs"), (record, "jours d'affilée, record"), (nb_depots, "dépôts publics")]
    cols, gap = (2 if mobile else 4), 12
    kw = (w - 2 * m - gap * (cols - 1)) / cols
    for i, (n, t) in enumerate(chiffres):
        x, y = m + i % cols * (kw + gap), m + i // cols * 100
        carte(x, y, kw, 88)
        s.add(s.texte(f"{n:,}".replace(",", " "), x + 18, y + 46, 32, "titre", ROUGE if i == 0 else TEXTE),
              s.texte(t, x + 18, y + 71, 17, extra='fill-opacity=".72"'))
    y = m + (200 if mobile else 100)

    # calendrier : 26 semaines sur mobile, 12 mois sinon
    debut = jours[0][0]
    semaines = {}
    for d, n, niv in jours:
        semaines.setdefault((d - debut).days // 7, []).append((d, n, niv))
    cles = sorted(semaines)
    vues = cles[-26:] if mobile else cles
    ch = 184
    carte(m, y, w - 2 * m, ch, "6 DERNIERS MOIS" if mobile else "12 DERNIERS MOIS")
    pas = (w - 2 * m - 36) / len(vues)
    c = pas - 3
    y0 = y + 68
    premiers = [semaines[k][0][0].month for k in vues]
    # le premier mois est souvent réduit à une ou deux semaines : pas d'étiquette dans ce cas
    dernier, xlab = (premiers[0] if premiers.count(premiers[0]) < 3 or premiers[2] != premiers[0] else None), -99
    for k, sem in enumerate(vues):
        x = m + 18 + k * pas
        mo = semaines[sem][0][0].month
        if mo != dernier and x - xlab > 34 and x < w - m - 40:
            s.add(s.texte(MOIS[mo - 1], x, y + 60, 14, extra='fill-opacity=".6"'))
            xlab = x
        dernier = mo
        for d, n, niv in semaines[sem]:
            j = (d.weekday() + 1) % 7
            coul, op = (TEXTE, .07) if niv == 0 else (ROUGE, (.3, .5, .75, 1)[niv - 1])
            s.add(f'<rect x="{x:.1f}" y="{y0 + j * 15}" width="{c:.1f}" height="12" rx="2.500" fill="{coul}" fill-opacity="{op}"/>')
        s.add(f'<rect class="o" style="animation-delay:{k * 4 / len(vues):.2f}s" x="{x:.1f}" y="{y0}" width="{c:.1f}" height="102" rx="2.500" fill="{TEXTE}" fill-opacity=".3"/>')
    y += ch + 12

    # courbe mensuelle
    parmois = Counter()
    for d, n, _ in jours:
        parmois[(d.year, d.month)] += n
    mois = sorted(parmois)[-12:]
    cw = w - 2 * m if mobile else 500
    ch = 210 if mobile else h - y - m
    carte(m, y, cw, ch, "CONTRIBUTIONS PAR MOIS")
    maxi = max(parmois[k] for k in mois) or 1
    gx, gl, gb, gh = m + 32, cw - 64, y + ch - 38, ch - 108
    pts = [(gx + gl * i / (len(mois) - 1), gb - gh * parmois[k] / maxi) for i, k in enumerate(mois)]
    s.defs.append(f'<linearGradient id="aire" x2="0" y2="1"><stop stop-color="{ROUGE}" stop-opacity=".45"/><stop offset="1" stop-color="{ROUGE}" stop-opacity="0"/></linearGradient>')
    s.add(f'<path d="M{gx} {gb}h{gl}" stroke="{TEXTE}" stroke-opacity=".15"/>',
          f'<path d="{lisse(pts)}L{pts[-1][0]:.1f} {gb}L{gx} {gb}Z" fill="url(#aire)"/>',
          f'<path class="t" d="{lisse(pts)}" fill="none" stroke="{ROUGE}" stroke-width="2.500" stroke-linecap="round"/>')
    haut = max(range(len(mois)), key=lambda i: parmois[mois[i]])
    for i, (px, py) in enumerate(pts):
        if i % 2 == (len(mois) - 1) % 2:
            s.add(s.texte(MOIS[mois[i][1] - 1], px, gb + 21, 14, ancre="m", extra='fill-opacity=".6"'))
        if i in (haut, len(mois) - 1):
            s.add(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="4" fill="{CARTE}" stroke="{ROUGE}" stroke-width="2.500"/>',
                  s.texte(str(parmois[mois[i]]), px, py - 11, 17, "texte-gras", ancre="m"))

    # langages
    if mobile:
        x, y, cw = m, y + ch + 12, w - 2 * m
    else:
        x, cw = m + cw + 12, w - 2 * m - cw - 12
    ch = h - y - m
    carte(x, y, cw, ch, "LANGAGES, DÉPÔTS PUBLICS")
    tot = sum(langages.values())
    tops = langages.most_common(5)
    pl = (ch - 56) / 5
    for i, (nom, o) in enumerate(tops):
        ly = y + 62 + i * pl
        part = o / tot
        s.add(s.texte(nom, x + 18, ly, 17, "texte-gras"), s.texte(f"{part * 100:.0f} %", x + cw - 18, ly, 17, ancre="d", extra='fill-opacity=".72"'),
              f'<rect x="{x + 18}" y="{ly + 6:.1f}" width="{cw - 36}" height="5" rx="2.500" fill="{TEXTE}" fill-opacity=".08"/>',
              f'<rect class="q" x="{x + 18}" y="{ly + 6:.1f}" width="{(cw - 36) * o / tops[0][1]:.1f}" height="5" rx="2.500" fill="{ROUGE}"/>')
    s.lisere()
    s.sauver("stats-mobile" if mobile else "stats")
    return chiffres


if __name__ == "__main__":
    donnees = calendrier(), *depots()
    for mob in (False, True):
        chiffres = dessiner(mob, *donnees)
    print(chiffres, donnees[2].most_common(5))
