"""Petite boîte à outils SVG du profil GitHub.

Le texte est converti en tracés vectoriels : GitHub bloque les polices externes
dans les images, ainsi Orbitron et Rajdhani s'affichent pareil partout.
"""
import base64
import re
from pathlib import Path
from xml.sax.saxutils import escape

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

ICI = Path(__file__).parent
ASSETS = ICI.parent / "assets"

# Charte du portfolio (docs/design-philosophy.md) : aucune autre couleur.
ROUGE = "#ff3c3c"
FOND = "#0a0a0a"
CARTE = "#1a1a1a"
TEXTE = "#f5f5f5"

_polices = {}


def police(nom):
    if nom not in _polices:
        f = TTFont(ICI / "polices" / f"{nom}.ttf")
        _polices[nom] = (f.getGlyphSet(), f.getBestCmap(), f["hmtx"], f["head"].unitsPerEm)
    return _polices[nom]


def largeur(texte, taille, nom="texte", espace=0):
    _, cmap, hmtx, upm = police(nom)
    return sum(hmtx[cmap[ord(c)]][0] * taille / upm + espace for c in texte) - espace


def couper(texte, taille, maxi, nom="texte"):
    lignes, courante = [], ""
    for mot in texte.split():
        essai = f"{courante} {mot}".strip()
        if courante and largeur(essai, taille, nom) > maxi:
            lignes.append(courante)
            courante = mot
        else:
            courante = essai
    return lignes + [courante]


class Svg:
    def __init__(self, w, h, titre):
        self.w, self.h, self.titre = w, h, titre
        self.corps, self.defs, self.css, self.glyphes = [], [], [], {}

    def add(self, *morceaux):
        self.corps.extend(morceaux)

    def texte(self, t, x, y, taille, nom="texte", fill=TEXTE, ancre="g", espace=0, extra=""):
        """Renvoie un groupe de glyphes. ancre : g (gauche), m (milieu), d (droite)."""
        jeu, cmap, hmtx, upm = police(nom)
        l = largeur(t, taille, nom, espace)
        x -= {"g": 0, "m": l / 2, "d": l}[ancre]
        s, cx, uses = taille / upm, 0, []
        for c in t:
            g = cmap[ord(c)]
            cle = (nom, g)
            if cle not in self.glyphes:
                pen = SVGPathPen(jeu, ntos=lambda v: str(round(v)))
                jeu[g].draw(pen)
                ident = f"g{len(self.glyphes)}"
                self.glyphes[cle] = ident if pen.getCommands() else None
                if pen.getCommands():
                    self.defs.append(f'<path id="{ident}" d="{pen.getCommands()}"/>')
            if self.glyphes[cle]:
                uses.append(f'<use href="#{self.glyphes[cle]}" x="{round(cx)}"/>')
            cx += hmtx[g][0] + espace / s
        return (f'<g transform="translate({x:.1f} {y:.1f}) scale({s:.4f} {-s:.4f})" '
                f'fill="{fill}" {extra}>{"".join(uses)}</g>')

    def icone(self, nom, x, y, taille, fill=TEXTE):
        brut = (ICI / "icones" / f"{nom}.svg").read_text(encoding="utf-8")
        d = re.search(r'<path d="([^"]+)"', brut).group(1)
        return f'<path transform="translate({x:.1f} {y:.1f}) scale({taille / 24:.4f})" fill="{fill}" d="{d}"/>'

    def capture(self, nom, x, y, w, h, extra=""):
        b = base64.b64encode((ICI / "captures" / f"{nom}.jpg").read_bytes()).decode()
        return (f'<image x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid slice" '
                f'href="data:image/jpeg;base64,{b}" {extra}/>')

    def film(self, nom, format, x, y, w, h, extra=""):
        b = base64.b64encode((ICI / "captures" / f"{nom}.{format}").read_bytes()).decode()
        return f'<image x="{x}" y="{y}" width="{w}" height="{h:.1f}" href="data:image/{format};base64,{b}" {extra}/>'

    def panneau(self, r=16, grille=True):
        """Fond commun : noir, grille fine, halo rouge, liseré."""
        w, h = self.w, self.h
        self.defs.append(
            f'<clipPath id="cadre"><rect width="{w}" height="{h}" rx="{r}"/></clipPath>'
            f'<pattern id="grille" width="30" height="30" patternUnits="userSpaceOnUse">'
            f'<path d="M30 0H0V30" fill="none" stroke="{TEXTE}" stroke-opacity=".045"/></pattern>'
            f'<radialGradient id="halo"><stop stop-color="{ROUGE}" stop-opacity=".3"/>'
            f'<stop offset="1" stop-color="{ROUGE}" stop-opacity="0"/></radialGradient>')
        self.add(f'<rect width="{w}" height="{h}" rx="{r}" fill="{FOND}"/>')
        if grille:
            self.add(f'<rect width="{w}" height="{h}" rx="{r}" fill="url(#grille)"/>')

    def lisere(self, r=16):
        self.add(f'<rect x=".75" y=".75" width="{self.w - 1.5}" height="{self.h - 1.5}" rx="{r - .75}" '
                 f'fill="none" stroke="{TEXTE}" stroke-opacity=".12" stroke-width="1.5"/>')

    def logo(self, x, y, h, extra=f'fill="{ROUGE}"'):
        """Logo JO, retracé depuis JO.png (boîte d'origine : 940 x 561)."""
        s = h / 561
        return (f'<path transform="translate({x:.1f} {y:.1f}) scale({s:.4f})" fill-rule="evenodd" {extra} '
                'd="M0 440H288L302 425L299 66L411 0V477L328 550H102Z'
                'M567 3H856L940 88V477L851 561H564L476 477V88Z'
                'M608 114L583 138L584 432L607 454H814L834 434V131L821 114Z"/>')

    def sauver(self, nom):
        css = "".join(self.css)
        doc = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
               f'viewBox="0 0 {self.w} {self.h}" role="img"><title>{escape(self.titre)}</title>'
               f'<style>{css}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>'
               f'<defs>{"".join(self.defs)}</defs>{"".join(self.corps)}</svg>')
        ASSETS.mkdir(exist_ok=True)
        (ASSETS / f"{nom}.svg").write_text(doc, encoding="utf-8", newline="\n")
        print(f"{nom}.svg  {len(doc) // 1024} Ko")
