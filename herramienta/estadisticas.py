"""Dibuja assets/actividad.svg y assets/lenguajes.svg con datos reales de GitHub.

Lo ejecuta cada día .github/workflows/estadisticas.yml. Solo usa la librería estándar.
Variables: USUARIO, GITHUB_TOKEN y, opcional, PERFIL_TOKEN (para contar también tus repos privados).
"""
import datetime as dt
import json
import os
import urllib.request
from html import escape

AQUI = os.path.dirname(os.path.abspath(__file__))
SALIDA = os.path.join(AQUI, "..", "assets")
MESES = "ene feb mar abr may jun jul ago sep oct nov dic".split()
NIVELES = ["#1b1f27", "#1f4d33", "#2a7a49", "#34a65c", "#4ade80"]
CONSULTA = """query($u:String!){user(login:$u){
 contributionsCollection{totalCommitContributions totalPullRequestContributions
  contributionCalendar{totalContributions weeks{contributionDays{contributionCount date weekday}}}}
 repositories(first:100,ownerAffiliations:OWNER,isFork:false){totalCount nodes{
  languages(first:20,orderBy:{field:SIZE,direction:DESC}){edges{size node{name color}}}}}}}"""


def pedir(usuario, token):
    cuerpo = json.dumps({"query": CONSULTA, "variables": {"u": usuario}}).encode()
    req = urllib.request.Request("https://api.github.com/graphql", cuerpo,
                                 {"Authorization": f"Bearer {token}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        res = json.load(r)
    if res.get("errors") or not (res.get("data") or {}).get("user"):
        raise SystemExit(f"GitHub respondió con error: {res.get('errors')}")
    return res["data"]["user"]


def svg(w, h, titulo, cuerpo):
    f = json.load(open(os.path.join(AQUI, "fuentes.json")))
    caras = "".join(f"@font-face{{font-family:{k[:-3]};font-weight:{k[-3:]};"
                    f"src:url(data:font/woff2;base64,{v}) format('woff2')}}" for k, v in f.items())
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(titulo)}">
<title>{escape(titulo)}</title><style>{caras}
.t{{font-family:Sora;font-weight:700;fill:#f4f6f8;letter-spacing:-.03em}}.n{{font-family:Outfit;font-weight:500;fill:#f4f6f8}}.s{{font-family:Outfit;font-weight:400;fill:#c3cad3}}</style>
<defs><radialGradient id="l" cx=".12" cy="0" r=".9"><stop offset="0" stop-color="#39414f" stop-opacity=".75"/><stop offset="1" stop-color="#39414f" stop-opacity="0"/></radialGradient>
<linearGradient id="v" x1="0" y1="0" x2=".3" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".09"/><stop offset="1" stop-color="#fff" stop-opacity=".025"/></linearGradient>
<clipPath id="b"><rect x="40" y="96" width="{w-80}" height="16" rx="8"/></clipPath></defs>
<rect width="{w}" height="{h}" rx="28" fill="#0c0e12"/><rect width="{w}" height="{h}" rx="28" fill="url(#l)"/>
<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="28" fill="none" stroke="#fff" stroke-opacity=".1"/>
{cuerpo}</svg>'''


def miles(n):
    return f"{n:,}".replace(",", ".")


def actividad(u):
    c = u["contributionsCollection"]
    cal = c["contributionCalendar"]
    semanas = cal["weeks"][-53:]
    dias = [d for s in semanas for d in s["contributionDays"]]
    activos = sum(d["contributionCount"] > 0 for d in dias)
    tope = max([d["contributionCount"] for d in dias] + [1])
    p = ['<text class="t" x="40" y="70" font-size="32">Mi último año en GitHub</text>']
    datos = [(cal["totalContributions"], "contribuciones"), (c["totalCommitContributions"], "commits"),
             (activos, "días activos"), (u["repositories"]["totalCount"], "repositorios")]
    cw = (820 - 36) / 4
    for i, (n, t) in enumerate(datos):
        x = 40 + i * (cw + 12)
        p.append(f'<rect x="{x}" y="98" width="{cw}" height="84" rx="16" fill="url(#v)" stroke="#fff" stroke-opacity=".1"/>'
                 f'<text class="t" x="{x+18}" y="138" font-size="28">{miles(n)}</text>'
                 f'<text class="s" x="{x+18}" y="164" font-size="16">{t}</text>')
    paso = 820 / len(semanas)
    lado = paso - 3
    mes, ultima = None, -99
    for i, s in enumerate(semanas):
        x = 40 + i * paso
        m = int(s["contributionDays"][0]["date"][5:7])
        if m != mes:
            if mes is not None or i == 0:
                if x - ultima > 34 and x < 836:
                    p.append(f'<text class="s" x="{x:.1f}" y="216" font-size="14">{MESES[m-1]}</text>')
                    ultima = x
            mes = m
        for d in s["contributionDays"]:
            n = d["contributionCount"]
            nivel = 0 if n == 0 else min(4, 1 + int(3.999 * (n / tope) ** .5))
            p.append(f'<rect x="{x:.1f}" y="{228 + d["weekday"]*paso:.1f}" width="{lado:.1f}" height="{lado:.1f}" '
                     f'rx="3" fill="{NIVELES[nivel]}"/>')
    h = round(228 + 7 * paso + 30)
    return svg(900, h, f'{cal["totalContributions"]} contribuciones en el último año', "".join(p))


def lenguajes(u):
    total, color = {}, {}
    for r in u["repositories"]["nodes"]:
        for e in r["languages"]["edges"]:
            n = e["node"]["name"]
            total[n] = total.get(n, 0) + e["size"]
            color[n] = e["node"]["color"] or "#8d97a4"
    orden = sorted(total.items(), key=lambda t: -t[1])[:8]
    suma = sum(v for _, v in orden) or 1
    p = ['<text class="t" x="40" y="70" font-size="32">Lenguajes más usados</text><g clip-path="url(#b)">']
    x = 40.0
    for n, v in orden:
        a = 820 * v / suma
        p.append(f'<rect x="{x:.2f}" y="96" width="{a+.5:.2f}" height="16" fill="{color[n]}"/>')
        x += a
    p.append("</g>")
    cols = 4 if len(orden) in (4, 7, 8) else min(3, max(len(orden), 1))
    filas = -(-len(orden) // cols)
    for f in range(filas):
        grupo = orden[f * cols:(f + 1) * cols]
        cw = (820 - 12 * (len(grupo) - 1)) / len(grupo)   # la última fila también llena el ancho
        for i, (n, v) in enumerate(grupo):
            x, y = 40 + i * (cw + 12), 132 + f * 58
            pct = 100 * v / suma
            txt = "<0,1 %" if pct < .1 else f"{pct:.1f} %".replace(".", ",")
            p.append(f'<rect x="{x:.1f}" y="{y}" width="{cw:.1f}" height="46" rx="12" fill="url(#v)" stroke="#fff" stroke-opacity=".1"/>'
                     f'<circle cx="{x+20:.1f}" cy="{y+23}" r="6" fill="{color[n]}"/>'
                     f'<text class="n" x="{x+36:.1f}" y="{y+28.5}" font-size="16">{escape(n)}</text>'
                     f'<text class="s" x="{x+cw-16:.1f}" y="{y+28.5}" font-size="16" text-anchor="end">{escape(txt)}</text>')
    return svg(900, 132 + filas * 58 + 22, "Lenguajes más usados: " + ", ".join(n for n, _ in orden), "".join(p))


def guardar(u, carpeta=SALIDA):
    for nombre, dibujo in (("actividad", actividad), ("lenguajes", lenguajes)):
        with open(os.path.join(carpeta, nombre + ".svg"), "w", encoding="utf-8") as f:
            f.write(dibujo(u))


if __name__ == "__main__":
    token = os.environ.get("PERFIL_TOKEN") or os.environ["GITHUB_TOKEN"]
    guardar(pedir(os.environ.get("USUARIO", "SrLycan"), token))
    print("Estadísticas actualizadas:", dt.date.today())
