"""Base: fuentes incrustadas, medida de texto e íconos. La usa build.py."""
import base64, io, os, re, random
from xml.sax.saxutils import escape
from fontTools.ttLib import TTFont
from fontTools import subset

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "out", "assets")
os.makedirs(OUT, exist_ok=True)

FONT_FILES = {
    ("Sora", 600): "node_modules/@fontsource/sora/files/sora-latin-600-normal.woff2",
    ("Sora", 700): "node_modules/@fontsource/sora/files/sora-latin-700-normal.woff2",
    ("Outfit", 400): "node_modules/@fontsource/outfit/files/outfit-latin-400-normal.woff2",
    ("Outfit", 500): "node_modules/@fontsource/outfit/files/outfit-latin-500-normal.woff2",
    ("Outfit", 600): "node_modules/@fontsource/outfit/files/outfit-latin-600-normal.woff2",
}
FONT_FILES[("Mono", 400)] = "node_modules/@fontsource/jetbrains-mono/files/jetbrains-mono-latin-400-normal.woff2"
FONTS = {k: TTFont(os.path.join(ROOT, v)) for k, v in FONT_FILES.items()}

# Paleta
NEGRO, HONDO_BG = "#08060a", "#2a0b10"
CELESTE, CELESTE_CLARO, CELESTE_HONDO = "#ef4444", "#fca5a5", "#b91c1c"  # acento rojo
TINTA, PLOMO, NIEBLA = "#0d1117", "#4a5562", "#f3f6f9"
TEXTO_CLARO, TEXTO_SUAVE = "#eef3f7", "#b4c0cc"
CURVA = "cubic-bezier(.22,.8,.24,1)"


def width(text, fam, wt, size, ls=0.0):
    f = FONTS[(fam, wt)]
    cmap, hmtx, upm = f.getBestCmap(), f["hmtx"], f["head"].unitsPerEm
    tot = 0
    for ch in text:
        g = cmap.get(ord(ch)) or cmap.get(32)
        tot += hmtx[g][0]
    return tot / upm * size + ls * size * max(len(text) - 1, 0)


def wrap(text, fam, wt, size, maxw):
    lines, cur = [], ""
    for word in text.split():
        t = (cur + " " + word).strip()
        if width(t, fam, wt, size) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


class Doc:
    """Acumula SVG y registra qué caracteres usa cada fuente para incrustar solo eso."""

    def __init__(self, w, h, title):
        self.w, self.h, self.title = w, h, title
        self.defs, self.body, self.css = [], [], []
        self.chars = {}

    def t(self, x, y, text, fam="Outfit", wt=400, size=16, fill=TEXTO_CLARO,
          ls=0.0, anchor="start", cls="", extra=""):
        self.chars.setdefault((fam, wt), set()).update(text)
        c = f' class="{cls}"' if cls else ""
        a = f' text-anchor="{anchor}"' if anchor != "start" else ""
        l = f' letter-spacing="{ls}em"' if ls else ""
        self.body.append(
            f'<text x="{x:.1f}" y="{y:.1f}" font-family="{fam}" font-weight="{wt}" '
            f'font-size="{size}" fill="{fill}"{l}{a}{c} {extra}>{escape(text)}</text>')

    def raw(self, s):
        self.body.append(s)

    def render(self):
        faces = []
        for (fam, wt), chars in sorted(self.chars.items()):
            chars = set(chars) | set(" ")
            opts = subset.Options()
            opts.flavor = "woff2"
            opts.layout_features = ["kern", "liga"]
            sub = subset.Subsetter(opts)
            font = TTFont(os.path.join(ROOT, FONT_FILES[(fam, wt)]))
            sub.populate(text="".join(chars))
            sub.subset(font)
            buf = io.BytesIO()
            font.flavor = "woff2"
            font.save(buf)
            b64 = base64.b64encode(buf.getvalue()).decode()
            faces.append(
                f"@font-face{{font-family:'{fam}';font-weight:{wt};"
                f"src:url(data:font/woff2;base64,{b64}) format('woff2');}}")
        reduce = ("@media (prefers-reduced-motion: reduce){*{animation:none!important}"
                  ".no-rm{display:none}}")
        style = "\n".join(faces + self.css + [reduce])
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
                f'viewBox="0 0 {self.w} {self.h}" role="img" aria-label="{escape(self.title, {chr(34): "&quot;"})}">'
                f'<title>{escape(self.title)}</title>'
                f'<style>{style}</style><defs>{"".join(self.defs)}</defs>'
                f'{"".join(self.body)}</svg>')

    def save(self, name):
        path = os.path.join(OUT, name)
        with open(path, "w") as fh:
            fh.write(self.render())
        print(f"{name:24s} {os.path.getsize(path)/1024:6.1f} KB")


ICONS = {}
# Íconos genéricos dibujados a mano (24x24, relleno)
PROPIOS = {
    "_lupa": "M10 2a8 8 0 1 0 4.9 14.3l5.4 5.4 1.4-1.4-5.4-5.4A8 8 0 0 0 10 2zm0 2.4a5.6 5.6 0 1 1 0 11.2 5.6 5.6 0 0 1 0-11.2z",
    "_sube": "M3 14h4v7H3zM10 10h4v11h-4zM17 3h4v18h-4z",
    "_movil": "M8 1h8a2 2 0 0 1 2 2v18a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2V3a2 2 0 0 1 2-2zm.4 3v13.5h7.2V4zM10.500 19.300h3v1.600h-3z",
}


def icon(slug):
    if slug not in ICONS:
        if slug == "_aws":  # simple-icons ya no incluye AWS: nube genérica dibujada a mano
            ICONS[slug] = ("M6.5 19a4.5 4.5 0 0 1-.6-8.96A6 6 0 0 1 17.6 8.6 4.7 4.7 0 0 1 18 18"
                           ".98V19H6.5z")
        elif slug in PROPIOS:
            ICONS[slug] = PROPIOS[slug]
        else:
            src = open(os.path.join(ROOT, "node_modules/simple-icons/icons", slug + ".svg")).read()
            ICONS[slug] = re.search(r'd="([^"]+)"', src).group(1)
    return ICONS[slug]
