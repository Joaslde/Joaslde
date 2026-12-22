"""Génère tous les visuels fixes du profil : python scripts/generer.py

Les textes et la liste des projets se modifient ici. Les statistiques sont à part (stats.py).
"""
from svgkit import CARTE, FOND, ROUGE, TEXTE, Svg, couper, largeur

GRIS = 'fill-opacity=".62"'


# ---------- Bannière ----------
def banniere(mobile):
    w, h = (480, 640) if mobile else (900, 430)
    s = Svg(w, h, "Joas LAADE, développeur Full-Stack à Cotonou")
    s.panneau()
    s.css.append(
        "@keyframes pulse{50%{opacity:.45}}.pulse{animation:pulse 5s ease-in-out infinite}"
        "@keyframes trace{0%{stroke-dashoffset:6000}45%,100%{stroke-dashoffset:0}}"
        ".trace{stroke-dasharray:6000;animation:trace 9s ease-out both}"
        "@keyframes scan{from{transform:translateY(-60px)}to{transform:translateY(700px)}}"
        ".scan{animation:scan 7s linear infinite}"
        "@keyframes ga{0%,86%,100%{transform:none;opacity:0;clip-path:inset(0 0 70% 0)}"
        "87%{transform:translate(-7px,2px);opacity:1;clip-path:inset(12% 0 58% 0)}"
        "89%{transform:translate(6px,-2px);opacity:1;clip-path:inset(55% 0 18% 0)}"
        "91%{transform:translate(-4px,0);opacity:1;clip-path:inset(34% 0 40% 0)}93%{opacity:0}}"
        ".ga{opacity:0;animation:ga 5s steps(1) infinite}.gb{animation-delay:.12s}"
        "@keyframes defile{to{transform:translateX(var(--d))}}.defile{animation:defile 38s linear infinite}"
        "@keyframes flotte{50%{transform:translateY(-7px)}}.flotte{animation:flotte 6s ease-in-out infinite}"
        "@keyframes monte{0%{transform:translateY(0);opacity:0}20%{opacity:.9}100%{transform:translateY(-150px);opacity:0}}"
        ".p{animation:monte 7s linear infinite;opacity:0}")
    s.add('<g clip-path="url(#cadre)">')
    cx, cy = (240, 430) if mobile else (690, 190)
    s.add(f'<ellipse class="pulse" cx="{cx}" cy="{cy}" rx="330" ry="240" fill="url(#halo)"/>')
    # logo géant en filigrane, qui se dessine
    s.add(s.logo(*((60, 70, 250) if mobile else (330, 40, 300)),
                 f'fill="none" class="trace" stroke="{ROUGE}" stroke-opacity=".2" stroke-width="3"'))
    for i in range(14):
        px = (i * 137 + 40) % w
        s.add(f'<rect class="p" style="animation-delay:-{i * 1.7 % 7:.1f}s;animation-duration:{6 + i % 4}s" '
              f'x="{px}" y="{h - 40 - (i * 53) % 190}" width="{2 + i % 2}" height="{2 + i % 2}" fill="{ROUGE}"/>')

    x = 34 if mobile else 48
    y0 = 62 if mobile else 92
    s.add(f'<rect x="{x}" y="{y0 - 6}" width="30" height="2.5" fill="{ROUGE}"/>',
          s.texte("DÉVELOPPEUR FULL-STACK", x + 42, y0, 17, "texte-gras", ROUGE, espace=2.6))
    # nom avec glitch
    t = 86 if mobile else 80
    yn = y0 + (92 if mobile else 88)
    s.add(s.texte("JOAS", x - 3, yn, t, "titre"))
    for cl, coul in (("ga", ROUGE), ("ga gb", TEXTE)):
        s.add(f'<g class="{cl}">{s.texte("JOAS", x - 3, yn, t, "titre", coul)}</g>')
    ech = t * .001
    s.add(s.texte("LAADE", x - 3, yn + t * .92, t, "titre", "none", extra=f'stroke="{ROUGE}" stroke-width="{2 / ech:.0f}"'))

    # métiers tapés au clavier
    ym = yn + t * .92 + 46
    phrases = ["Applications web métier", "Apps mobiles", "Agents IA & automatisation", "Tunnels de vente", "Design UI/UX"]
    n, duree = len(phrases), 16
    s.add(s.texte(">", x, ym, 20, "code", ROUGE))
    for i, p in enumerate(phrases):
        l = largeur(p, 20, "code") + 4
        car, d0, pas = len(p), 100 / n * i, 100 / n
        nom = f"m{i}"
        fin = d0 + pas
        # steps() par segment : la frappe avance caractère par caractère
        s.css.append(
            f"@keyframes {nom}{{0%{{transform:translateX(-{l + 40:.0f}px);animation-timing-function:step-end}}"
            f"{d0 + .01:.2f}%{{transform:translateX(-{l:.0f}px);animation-timing-function:steps({car})}}"
            f"{d0 + pas * .42:.2f}%{{transform:none}}{d0 + pas * .84:.2f}%{{transform:none;animation-timing-function:steps({car})}}"
            f"{fin - .03:.2f}%{{transform:translateX(-{l:.0f}px);animation-timing-function:step-end}}"
            f"{fin - .02:.2f}%,100%{{transform:translateX(-{l + 40:.0f}px)}}}}"
            f".{nom}{{animation:{nom} {duree}s infinite}}")
        s.defs.append(f'<clipPath id="c{nom}"><rect x="{x + 20}" y="{ym - 24}" width="{l + 14:.0f}" height="34"/></clipPath>'
                      f'<clipPath id="d{nom}"><rect class="{nom}" x="{x + 20}" y="{ym - 24}" width="{l:.0f}" height="34"/></clipPath>')
        cache = "" if i == 0 else ' class="autre"'
        s.add(f'<g clip-path="url(#c{nom})"{cache}><g clip-path="url(#d{nom})">{s.texte(p, x + 22, ym, 20, "code")}</g>'
              f'<rect class="{nom}" x="{x + 20 + l:.0f}" y="{ym - 17}" width="10" height="22" fill="{ROUGE}"/></g>')
    s.css.append("@media(prefers-reduced-motion:reduce){.autre{display:none}}")

    if not mobile:
        s.add(s.texte("Je construis des produits qui marchent,", x, ym + 48, 20, extra=GRIS),
              s.texte("pas des démos.", x, ym + 72, 20, "texte-gras"))

    # ordinateur en perspective, captures en fondu
    lx, ly, lw = (62, 372, 350) if mobile else (478, 100, 356)
    lh = lw * 9 / 16
    s.add('<g class="flotte">',
          f'<g transform="matrix(1 {-.05 if mobile else -.085} {.02 if mobile else .035} 1 {lx} {ly})">',
          f'<rect x="-9" y="-9" width="{lw + 18}" height="{lh + 20:.0f}" rx="11" fill="{CARTE}" stroke="{TEXTE}" stroke-opacity=".25"/>',
          f'<circle cx="{lw / 2}" cy="-4.5" r="1.6" fill="{ROUGE}"/>')
    s.defs.append(f'<clipPath id="ecran"><rect width="{lw}" height="{lh:.1f}" rx="3"/></clipPath>'
                  f'<linearGradient id="reflet" x2="1" y2="1"><stop stop-color="{TEXTE}" stop-opacity=".2"/>'
                  f'<stop offset=".42" stop-color="{TEXTE}" stop-opacity="0"/></linearGradient>'
                  f'<linearGradient id="base" y2="1" x2="0"><stop stop-color="#3a3a3a"/><stop offset="1" stop-color="{CARTE}"/></linearGradient>')
    s.css.append("@keyframes ecran{0%,22%{opacity:1}27%,95%{opacity:0}100%{opacity:1}}.e{animation:ecran 16s infinite}")
    s.add('<g clip-path="url(#ecran)">')
    caps = ["glow", "cflb-2027", "moundir", "cflb-vote"]
    for i, c in enumerate(caps):
        op = 1 if i == 0 else 0
        s.add(s.capture(c, 0, 0, lw, f"{lh:.1f}", f'class="e" opacity="{op}" style="animation-delay:{i * 4 - 16}s"'))
    s.add(f'<rect width="{lw}" height="{lh:.1f}" fill="url(#reflet)"/></g>',
          f'<path d="M-34 {lh + 11:.0f}H{lw + 34}L{lw + 22} {lh + 25:.0f}Q{lw + 18} {lh + 28:.0f} {lw + 8} {lh + 28:.0f}H-8Q-18 {lh + 28:.0f} -22 {lh + 25:.0f}Z" fill="url(#base)" stroke="{TEXTE}" stroke-opacity=".18"/>',
          f'<path d="M{lw / 2 - 34} {lh + 11:.0f}h68l-6 6h-56z" fill="{FOND}"/></g></g>')

    s.add(f'<rect class="scan" width="{w}" height="50" fill="{ROUGE}" fill-opacity=".035"/>')
    # bandeau défilant
    by = h - 40
    s.add(f'<rect y="{by}" width="{w}" height="40" fill="{ROUGE}"/>')
    mots, bx, bande = ["SITES WEB", "APPS MÉTIER", "APPS MOBILES", "AGENTS IA", "AUTOMATISATION N8N", "TUNNELS DE VENTE", "SAAS", "UI/UX DESIGN"], 0, []
    for m in mots:
        bande.append(s.texte(m, bx, by + 26, 15, "titre-moyen", FOND, espace=1))
        bx += largeur(m, 15, "titre-moyen", 1) + 22
        bande.append(f'<path d="M{bx} {by + 14}l6 6l-6 6l-6 -6z" fill="{FOND}"/>')
        bx += 22
    s.add(f'<g class="defile" style="--d:-{bx:.1f}px">{"".join(bande)}<g transform="translate({bx:.1f} 0)">{"".join(bande)}</g></g>')
    s.add("</g>")
    if not mobile:
        for d in (f"M20 44V20H44", f"M{w - 44} 20H{w - 20}V44"):
            s.add(f'<path d="{d}" fill="none" stroke="{ROUGE}" stroke-width="2"/>')
    s.lisere()
    s.sauver("banniere-mobile" if mobile else "banniere")


# ---------- Titres de section (thème sombre et clair de GitHub) ----------
def titre(nom, sur, principal):
    for theme, coul in (("sombre", TEXTE), ("clair", FOND)):
        s = Svg(480, 84, principal)
        s.css.append("@keyframes l{0%,100%{transform:scaleX(.35)}50%{transform:scaleX(1)}}.l{transform-origin:240px 0;animation:l 4s ease-in-out infinite}")
        s.add(s.texte(sur, 240, 22, 15, "texte-gras", ROUGE, "m", 3),
              s.texte(principal, 240, 58, 29, "titre", coul, "m", .5),
              f'<rect class="l" x="195" y="73" width="90" height="3" fill="{ROUGE}"/>')
        s.sauver(f"titre-{nom}-{theme}")


# ---------- À propos : fenêtre de code + fiche ----------
def apropos(mobile):
    w, h = (480, 760) if mobile else (900, 400)
    s = Svg(w, h, "À propos de Joas")
    s.panneau()
    s.css.append("@keyframes b{50%{opacity:0}}.b{animation:b 1.1s steps(1) infinite}"
                 "@keyframes lig{0%{transform:translateY(0)}100%{transform:translateY(var(--h))}}"
                 "@keyframes d{0%{stroke-dashoffset:3600;fill-opacity:0}40%{stroke-dashoffset:0;fill-opacity:0}55%,88%{stroke-dashoffset:0;fill-opacity:1}100%{stroke-dashoffset:0;fill-opacity:1}}"
                 ".d{stroke-dasharray:3600;animation:d 5s ease-out both}")
    fx, fy, fw, fh = (18, 18, 444, 424) if mobile else (22, 22, 540, 356)
    s.add(f'<rect x="{fx}" y="{fy}" width="{fw}" height="{fh}" rx="12" fill="{CARTE}" stroke="{TEXTE}" stroke-opacity=".08"/>',
          f'<path d="M{fx} {fy + 36}h{fw}" stroke="{TEXTE}" stroke-opacity=".08"/>')
    for i, c in enumerate((ROUGE, TEXTE, TEXTE)):
        s.add(f'<circle cx="{fx + 20 + i * 18}" cy="{fy + 18}" r="5" fill="{c}" fill-opacity="{1 if i == 0 else .22}"/>')
    s.add(s.texte("joas.ts", fx + fw / 2, fy + 23, 13, "code", ancre="m", extra='fill-opacity=".5"'))
    K, C, G = ROUGE, TEXTE, "gris"
    if mobile:
        lignes = [[("const ", K), ("joas", C), (" = {", G)],
                  [("  métier: ", G), ('"Développeur Full-Stack"', C), (",", G)],
                  [("  base: ", G), ('"Cotonou, Bénin"', C), (",", G)],
                  [("  formation: ", G), ('"Licence 3 SIL, ESM"', C), (",", G)],
                  [("  construit: [", G)],
                  [('    "Apps web métier"', C), (",", G)],
                  [('    "Apps mobiles"', C), (",", G)],
                  [('    "Agents IA"', C), (",", G)],
                  [('    "Tunnels de vente"', C), (",", G)],
                  [("  ],", G)],
                  [("  apprend: ", G), ('"PHP / Laravel"', C), (",", G)],
                  [("  infra: ", G), ('"Supabase, à fond"', C), (",", G)],
                  [("  démos: ", G), ("false", K), (",", G)],
                  [("};", G)]]
    else:
        lignes = [[("const ", K), ("joas", C), (" = {", G)],
                  [("  métier: ", G), ('"Développeur Full-Stack freelance"', C), (",", G)],
                  [("  base: ", G), ('"Cotonou, Bénin"', C), (",", G)],
                  [("  construit: [", G)],
                  [('    "Apps web métier"', C), (", ", G), ('"Apps mobiles"', C), (",", G)],
                  [('    "Agents IA"', C), (", ", G), ('"Tunnels de vente"', C), (",", G)],
                  [("  ],", G)],
                  [("  apprend: ", G), ('"PHP / Laravel"', C), (",", G)],
                  [("  infra: ", G), ('"Supabase : DB, Auth, Edge, RLS"', C), (",", G)],
                  [("  démos: ", G), ("false", K), (",", G)],
                  [("  produits: ", G), ("true", K), (",", G)],
                  [("};", G)]]
    pas, tc = (26, 16.5) if mobile else (24.5, 16)
    y = fy + (64 if mobile else 63)
    s.add(f'<rect x="{fx + 1}" y="{y - 18}" width="{fw - 2}" height="{pas}" fill="{ROUGE}" fill-opacity=".09" '
          f'style="--h:{pas * (len(lignes) - 1)}px;animation:lig 14s steps({len(lignes) - 1},jump-none) infinite alternate"/>')
    for i, l in enumerate(lignes):
        s.add(s.texte(str(i + 1), fx + 34, y, 13, "code", ancre="d", extra='fill-opacity=".28"'))
        x = fx + 48
        for t, c in l:
            ex = 'fill-opacity=".6"' if c == G else ""
            s.add(s.texte(t, x, y, tc, "code", TEXTE if c == G else c, extra=ex))
            x += largeur(t, tc, "code")
        y += pas
    s.add(f'<rect class="b" x="{x + 4:.0f}" y="{y - pas - 14}" width="9" height="18" fill="{ROUGE}"/>')

    # fiche avec logo
    gx, gy, gw = (18, 460, 444) if mobile else (580, 22, 298)
    gh = h - gy - (18 if mobile else 22)
    s.add(f'<rect x="{gx}" y="{gy}" width="{gw}" height="{gh}" rx="12" fill="{CARTE}" stroke="{TEXTE}" stroke-opacity=".08"/>',
          f'<ellipse cx="{gx + gw / 2}" cy="{gy + 66}" rx="140" ry="62" fill="url(#halo)"/>',
          s.logo(gx + gw / 2 - 67, gy + 26, 80, f'class="d" fill="{ROUGE}" stroke="{ROUGE}" stroke-width="7"'))
    infos = [("FORMATION", "Licence 3 SIL, ESM Bénin"), ("PARCOURS", "ASIN Bénin, puis freelance"),
             ("EN FREELANCE DEPUIS", "2025"), ("OUVERT À", "Missions, CDD et CDI")]
    pi = 34 if mobile else 53
    yi = gy + (140 if mobile else 145)
    for a, b in infos:
        s.add(f'<path d="M{gx + 22} {yi - 4}v{16 if mobile else 38}" stroke="{ROUGE}" stroke-width="2.5"/>')
        if mobile:
            s.add(s.texte(a, gx + 34, yi + 9, 15, "texte-gras", ROUGE, espace=.8),
                  s.texte(b, gx + gw - 22, yi + 9, 18, "texte-gras", ancre="d"))
        else:
            s.add(s.texte(a, gx + 34, yi + 8, 13, "texte-gras", ROUGE, espace=1.4),
                  s.texte(b, gx + 34, yi + 30, 20, "texte-gras"))
        yi += pi
    s.lisere()
    s.sauver("apropos-mobile" if mobile else "apropos")


# ---------- Services ----------
SERVICES = [
    ("FULL-STACK", "Applications web complexes, multi-rôles et sécurisées.", "M8 6L2 12l6 6M16 6l6 6-6 6M14 3l-4 18"),
    ("AUTOMATISATION IA", "Workflows n8n et agents IA qui font tourner ton business.", "M12 2v4M5 8h14v11H5zM9 12v2M15 12v2M2 12v4M22 12v4"),
    ("TUNNELS DE VENTE", "Je transforme du trafic en clients, pas juste des visiteurs.", "M2 4h20l-8 9v7l-4 2v-9z"),
    ("APPS MOBILES", "Du concept au store.", "M7 2h10v20H7zM11 18h2"),
    ("UI/UX", "Un bon produit moche, ça ne se vend pas.", "M3 21l4-1L20 7l-3-3L4 17zM14 7l3 3"),
    ("DE A À Z", "De l'idée au déploiement, un seul interlocuteur.", "M12 2c5 3 6 8 4 14H8C6 10 7 5 12 2zM8 13l-4 5h4M16 13l4 5h-4M12 8v2"),
]


def services(mobile):
    cols, cw, ch, gap, m = (1, 444, 92, 12, 18) if mobile else (3, 274, 166, 17, 22)
    rangs = len(SERVICES) // cols
    w = 480 if mobile else 900
    h = m * 2 + rangs * ch + (rangs - 1) * gap
    s = Svg(w, h, "Ce que je fais")
    s.panneau()
    s.css.append("@keyframes a{0%,16%{opacity:1}24%,94%{opacity:0}100%{opacity:1}}.a{opacity:0;animation:a 12s infinite}")
    for i, (t, d, ic) in enumerate(SERVICES):
        x, y = m + i % cols * (cw + gap), m + i // cols * (ch + gap)
        s.add(f'<rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="12" fill="{CARTE}" stroke="{TEXTE}" stroke-opacity=".08"/>',
              f'<g class="a" style="animation-delay:{i * 2 - 12}s"><rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="12" '
              f'fill="{ROUGE}" fill-opacity=".07" stroke="{ROUGE}" stroke-width="1.5"/></g>')
        trait = f'fill="none" stroke="{ROUGE}" stroke-width="1.7" stroke-linejoin="round" stroke-linecap="round" d="{ic}"'
        if mobile:
            s.add(f'<path transform="translate({x + 20} {y + 28}) scale(1.5)" {trait}/>',
                  s.texte(t, x + 76, y + 32, 17, "titre-moyen"))
            ty, tx, mw = y + 56, x + 76, cw - 92
        else:
            s.add(f'<path transform="translate({x + 20} {y + 20}) scale(1.35)" {trait}/>',
                  s.texte(f"0{i + 1}", x + cw - 20, y + 38, 15, "titre-moyen", ancre="d", extra='fill-opacity=".22"'),
                  s.texte(t, x + 20, y + 84, 17, "titre-moyen"))
            ty, tx, mw = y + 112, x + 20, cw - 36
        for l in couper(d, 19, mw):
            s.add(s.texte(l, tx, ty, 19, extra='fill-opacity=".72"'))
            ty += 22
    s.lisere()
    s.sauver("services-mobile" if mobile else "services")


# ---------- Stack ----------
STACK = [
    ("FRONTEND", [("vuedotjs", "Vue.js"), ("react", "React"), ("typescript", "TypeScript"), ("html5", "HTML5"),
                  ("css3", "CSS3"), ("tailwindcss", "Tailwind"), ("ionic", "Ionic"), ("threedotjs", "Three.js")]),
    ("BACKEND & INFRA", [("nodedotjs", "Node.js"), ("express", "Express"), ("php", "PHP"), ("python", "Python"),
                         ("supabase", "Supabase"), ("postgresql", "PostgreSQL"), ("mysql", "MySQL"), ("docker", "Docker")]),
    ("OUTILS, CI/CD & IA", [("git", "Git"), ("githubactions", "Actions"), ("gitlab", "GitLab CI"), ("vercel", "Vercel"),
                            ("figma", "Figma"), ("n8n", "n8n"), ("openai", "OpenAI"), ("whatsapp", "WhatsApp")]),
]


def stack(mobile):
    cols, tw, th, gap, m = (4, 102, 92, 12, 18) if mobile else (8, 96, 92, 12.5, 22)
    w = 480 if mobile else 900
    rangs = 8 // cols
    bloc = 36 + rangs * (th + gap)
    h = m * 2 + len(STACK) * bloc + (len(STACK) - 1) * 12 - int(gap)
    s = Svg(w, int(h), "Ma stack technique")
    s.panneau()
    s.css.append("@keyframes o{0%,14%,100%{opacity:0}5%{opacity:1}}.o{opacity:0;animation:o 8s infinite}")
    y = m
    for r, (nom, outils) in enumerate(STACK):
        s.add(f'<rect x="{m}" y="{y + 7}" width="4" height="15" fill="{ROUGE}"/>', s.texte(nom, m + 13, y + 20, 15, "titre-moyen", espace=.8))
        ln = m + 28 + largeur(nom, 15, "titre-moyen", .8)
        s.add(f'<path d="M{ln:.0f} {y + 15}H{w - m}" stroke="{TEXTE}" stroke-opacity=".1"/>')
        for i, (ic, lib) in enumerate(outils):
            x, ty = m + i % cols * (tw + gap), y + 36 + i // cols * (th + gap)
            s.add(f'<rect x="{x}" y="{ty}" width="{tw}" height="{th}" rx="10" fill="{CARTE}" stroke="{TEXTE}" stroke-opacity=".08"/>',
                  s.icone(ic, x + tw / 2 - 17, ty + 15, 34),
                  f'<g class="o" style="animation-delay:{i * .32 + r * .5:.2f}s"><rect x="{x}" y="{ty}" width="{tw}" height="{th}" rx="10" '
                  f'fill="none" stroke="{ROUGE}" stroke-width="1.5"/>{s.icone(ic, x + tw / 2 - 17, ty + 15, 34, ROUGE)}</g>',
                  s.texte(lib, x + tw / 2, ty + 74, 17, "texte-gras", ancre="m", extra='fill-opacity=".85"'))
        y += bloc + 12
    s.lisere()
    s.sauver("stack-mobile" if mobile else "stack")


# ---------- Projets ----------
PROJETS = [
    ("moundir", "moundir", "MOUNDIR ACADEMY", "Gestion complète d'un club de tennis et padel : quatre rôles, réservations, paiements, wallets.", ["Vue 3", "Supabase", "PostgreSQL"]),
    ("cflb-2027", "cflb-2027", "CFLB 2027", "Site de candidature avec hero 3D, robot interactif et espace d'administration.", ["React", "TypeScript", "Three.js"]),
    ("glow-empire", "glow", "GLOW EMPIRE", "Personal branding immersif : diamant 3D, storytelling au scroll, vente de livres.", ["Vue.js", "Tailwind", "Supabase"]),
    ("abide", "abide", "ABIDE", "App mobile de croissance spirituelle : guide IA, Bible hors ligne, prière.", ["Ionic", "Supabase", "OpenAI"]),
    ("cflb-vote", "cflb-vote", "CFLB VOTE", "Vote payant et billetterie pour la Conférence des Femmes Leaders du Bénin.", ["Vue.js", "Supabase", "Kkiapay"]),
    ("cutora", None, "CUTORA STUDIO", "Skill qui monte les vidéos dans le style de chacun, et progresse à chaque retour.", ["Python", "ffmpeg", "HyperFrames"]),
]


def projet(i, nom, cap, t, d, tags):
    w, h, m = 440, 408, 14
    iw, ih = w - 2 * m, 214
    s = Svg(w, h, t)
    s.panneau()
    s.defs.append(f'<clipPath id="v"><path d="M{m} {m + 26}h{iw}v{ih}h-{iw}z"/></clipPath>'
                  f'<linearGradient id="r" x2="1" y2="0"><stop stop-color="{TEXTE}" stop-opacity="0"/><stop offset=".5" stop-color="{TEXTE}" stop-opacity=".2"/><stop offset="1" stop-color="{TEXTE}" stop-opacity="0"/></linearGradient>')
    s.css.append("@keyframes z{50%{transform:scale(1.05)}}.z{transform-origin:220px 150px;animation:z 14s ease-in-out infinite}"
                 "@keyframes r{0%,70%{transform:translateX(-260px) skewX(-18deg)}100%{transform:translateX(640px) skewX(-18deg)}}"
                 f".r{{animation:r 9s ease-in-out {i * .7:.1f}s infinite both}}")
    s.add(f'<rect x="{m}" y="{m}" width="{iw}" height="{ih + 26}" rx="9" fill="{CARTE}"/>')
    for k, c in enumerate((ROUGE, TEXTE, TEXTE)):
        s.add(f'<circle cx="{m + 16 + k * 14}" cy="{m + 13}" r="4" fill="{c}" fill-opacity="{1 if k == 0 else .22}"/>')
    s.add(f'<rect x="{m + 66}" y="{m + 6}" width="{iw - 80}" height="14" rx="7" fill="{FOND}" fill-opacity=".6"/>', '<g clip-path="url(#v)">')
    if cap:
        s.add(f'<g class="z">{s.capture(cap, m, m + 26, iw, 232)}</g>')
    else:
        s.add(timeline(s, m, m + 26, iw, ih))
    s.add(f'<rect class="r" x="0" y="{m}" width="120" height="{ih + 40}" fill="url(#r)"/></g>',
          f'<path d="M{m} {m + 26 + ih}h{iw}" stroke="{ROUGE}" stroke-width="2"/>')
    y = m + 26 + ih + 36
    s.add(s.texte(t, m + 4, y, 21, "titre"), s.texte(f"0{i + 1}", w - m - 4, y, 17, "titre-moyen", ROUGE, "d"))
    y += 27
    lignes = couper(d, 18.5, iw - 8)
    assert len(lignes) <= 2, (t, lignes)
    for l in lignes:
        s.add(s.texte(l, m + 4, y, 18.5, extra='fill-opacity=".72"'))
        y += 21
    x, y = m + 4, h - 38
    for tag in tags:
        l = largeur(tag, 16, "texte-gras")
        s.add(f'<rect x="{x:.1f}" y="{y}" width="{l + 20:.1f}" height="25" rx="12.5" fill="{ROUGE}" fill-opacity=".12" stroke="{ROUGE}" stroke-opacity=".5"/>',
              s.texte(tag, x + 10, y + 17.5, 16, "texte-gras"))
        x += l + 28
    s.lisere()
    s.sauver(f"projet-{nom}")


def timeline(s, x, y, w, h):
    """Illustration d'un banc de montage pour Cutora Studio (pas de capture d'écran)."""
    s.css.append("@keyframes tl{from{transform:none}to{transform:translateX(300px)}}.tl{animation:tl 8s linear infinite}"
                 "@keyframes on{50%{transform:scaleY(.45)}}.on{transform-box:fill-box;transform-origin:center;animation:on 1.6s ease-in-out infinite}")
    o = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{FOND}"/>',
         f'<ellipse cx="{x + w / 2}" cy="{y + 50}" rx="190" ry="90" fill="url(#halo)"/>',
         f'<rect x="{x + 126}" y="{y + 14}" width="160" height="90" rx="6" fill="{CARTE}" stroke="{TEXTE}" stroke-opacity=".2"/>',
         f'<path d="M{x + 194} {y + 42}l28 17l-28 17z" fill="{ROUGE}"/>']
    pistes = [[(0, 70), (76, 110), (192, 60), (258, 86)], [(30, 90), (150, 70), (230, 100)]]
    for r, p in enumerate(pistes):
        for k, (px, pw) in enumerate(p):
            on = (k + r) % 2 == 0
            o.append(f'<rect x="{x + 34 + px}" y="{y + 120 + r * 26}" width="{pw}" height="20" rx="4" fill="{ROUGE if on else TEXTE}" fill-opacity="{.75 if on else .2}"/>')
    for k in range(58):
        a = 5 + (k * 37 % 17)
        o.append(f'<rect class="on" style="animation-delay:-{k * .13 % 1.6:.2f}s" x="{x + 34 + k * 6}" y="{y + 188 - a / 2}" width="3" height="{a}" fill="{TEXTE}" fill-opacity=".55"/>')
    o.append(f'<g class="tl"><path d="M{x + 50} {y + 116}v88" stroke="{TEXTE}" stroke-width="2"/><path d="M{x + 44} {y + 110}h12v6l-6 6l-6 -6z" fill="{TEXTE}"/></g>')
    return "".join(o)


# ---------- Boutons et pied ----------
def bouton(nom, ic, t, plein):
    l = largeur(t, 14, "titre-moyen", .6)
    w = int(l + 66)
    s = Svg(w, 46, t)
    s.css.append("@keyframes g{0%,60%{transform:translateX(-80px) skewX(-20deg)}100%{transform:translateX(320px) skewX(-20deg)}}.g{animation:g 5s ease-in-out infinite both}")
    f = 'M10 1H{0}V35L{1} 45H1V10Z'.format(w - 1, w - 11)
    s.defs.append(f'<clipPath id="k"><path d="{f}"/></clipPath>')
    s.add(f'<path d="{f}" fill="{ROUGE if plein else FOND}" stroke="{ROUGE}" stroke-width="1.6"/>',
          f'<g clip-path="url(#k)"><rect class="g" width="34" height="46" fill="{TEXTE}" fill-opacity=".22"/></g>')
    c = FOND if plein else TEXTE
    if ic == "globe":
        s.add(f'<g transform="translate(19 14)" fill="none" stroke="{ROUGE}" stroke-width="1.7"><circle cx="9" cy="9" r="8.2"/><path d="M.8 9h16.4M9 .8c5 5 5 11.400 0 16.400c-5 -5 -5 -11.400 0 -16.400"/></g>')
    else:
        s.add(s.icone(ic, 19, 14, 18, FOND if plein else ROUGE))
    s.add(s.texte(t, 47, 28, 14, "titre-moyen", c, espace=.6))
    s.sauver(f"bouton-{nom}")


def pied(mobile):
    w, h = (480, 250) if mobile else (900, 230)
    s = Svg(w, h, "Travaillons ensemble : discutons de ton projet sur WhatsApp")
    s.panneau()
    s.css.append("@keyframes h{50%{opacity:.4}}.h{animation:h 4s ease-in-out infinite}"
                 "@keyframes w{0%{transform:scale(1);opacity:.7}100%{transform:scale(1.12,1.5);opacity:0}}.w{transform-box:fill-box;transform-origin:center;animation:w 2.2s ease-out infinite}")
    s.add('<g clip-path="url(#cadre)">', f'<ellipse class="h" cx="{w / 2}" cy="{h}" rx="{w * .55}" ry="190" fill="url(#halo)"/>')
    if not mobile:
        for lx in (-60, 690):
            s.add(s.logo(lx, 40, 160, f'fill="none" stroke="{TEXTE}" stroke-opacity=".09" stroke-width="4"'))
    s.add("</g>", s.texte("UN PROJET EN TÊTE ?", w / 2, 50, 16, "texte-gras", ROUGE, "m", 3))
    if mobile:
        s.add(s.texte("TRAVAILLONS", w / 2, 92, 36, "titre", ancre="m"), s.texte("ENSEMBLE", w / 2, 132, 36, "titre", ancre="m"))
        by = 164
    else:
        s.add(s.texte("TRAVAILLONS ENSEMBLE", w / 2, 98, 38, "titre", ancre="m"),
              s.texte("Chaque grand projet commence par une conversation.", w / 2, 130, 20, ancre="m", extra='fill-opacity=".72"'))
        by = 154
    t = "DISCUTONS SUR WHATSAPP"
    l = largeur(t, 15, "titre-moyen", .6) + 74
    bx = (w - l) / 2
    s.add(f'<rect class="w" x="{bx:.1f}" y="{by}" width="{l:.1f}" height="48" rx="6" fill="none" stroke="{ROUGE}" stroke-width="2"/>',
          f'<rect x="{bx:.1f}" y="{by}" width="{l:.1f}" height="48" rx="6" fill="{ROUGE}"/>',
          s.icone("whatsapp", bx + 22, by + 14, 20, FOND), s.texte(t, bx + 53, by + 29.500, 15, "titre-moyen", FOND, espace=.6))
    s.lisere()
    s.sauver("contact-mobile" if mobile else "contact")


if __name__ == "__main__":
    for mob in (False, True):
        banniere(mob), apropos(mob), services(mob), stack(mob), pied(mob)
    titre("apropos", "DÉCOUVREZ", "À PROPOS DE MOI")
    titre("services", "CE QUE JE FAIS", "MES SERVICES")
    titre("stack", "MES OUTILS", "MA STACK")
    titre("projets", "MES RÉALISATIONS", "PROJETS PHARES")
    titre("stats", "EN DIRECT DE GITHUB", "MON ACTIVITÉ")
    for i, p in enumerate(PROJETS):
        projet(i, *p)
    bouton("whatsapp", "whatsapp", "WHATSAPP", True)
    bouton("portfolio", "globe", "PORTFOLIO", False)
    bouton("linkedin", "linkedin", "LINKEDIN", False)
    bouton("email", "gmail", "EMAIL", False)
