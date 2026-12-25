"""Genera los SVG del README. Uso: npm install && python3 build.py  ->  out/assets/*.svg"""
import base64, json, os
from core import Doc, width, wrap, icon, ROOT

BG, PANEL, PANEL2 = "#0c0e12", "#14171d", "#1b1f27"
BLANCO, TEXTO, SUAVE = "#f4f6f8", "#c3cad3", "#8d97a4"
ROJO = "#ef4444"                      # solo para detalles pequeños
LINEA = 'stroke="#fff" stroke-opacity=".10"'
MARCA = json.load(open(os.path.join(ROOT, "marca.json")))
# marcas demasiado oscuras para un fondo oscuro
MARCA.update({"express": "#e8ecf1", "mariadb": "#4fb3c8", "css": "#a47bd6", "jest": "#e0526a", "pwa": "#9a6bff",
              "postgresql": "#6f8dff", "python": "#5b9bd5", "_aws": "#ff9900", "_lupa": "#e8ecf1", "_sube": "#3fcf8e", "_movil": "#61dafb", "_api": "#e8ecf1"})


def nuevo(w, h, titulo, rx=26, marco=True, luz=(.12, 0)):
    d = Doc(w, h, titulo)
    d.defs.append(f'''<clipPath id="marco"><rect width="{w}" height="{h}" rx="{rx}"/></clipPath>
<radialGradient id="luz" cx="{luz[0]}" cy="{luz[1]}" r=".9"><stop offset="0" stop-color="#39414f" stop-opacity=".75"/>
<stop offset="1" stop-color="#39414f" stop-opacity="0"/></radialGradient>
<linearGradient id="vid" x1="0" y1="0" x2=".3" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".09"/>
<stop offset="1" stop-color="#fff" stop-opacity=".025"/></linearGradient>
<linearGradient id="filo" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/>
<stop offset=".5" stop-color="#fff" stop-opacity=".4"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<filter id="som" x="-20%" y="-20%" width="140%" height="150%"><feDropShadow dx="0" dy="14" stdDeviation="16" flood-color="#000" flood-opacity=".6"/></filter>''')
    d.css.append('''.e{animation:e .8s cubic-bezier(.22,.8,.24,1) backwards}
@keyframes e{from{opacity:0;transform:translateY(14px)}}''')
    if marco:
        d.raw(f'<g clip-path="url(#marco)"><rect width="{w}" height="{h}" fill="{BG}"/>'
              f'<rect width="{w}" height="{h}" fill="url(#luz)"/></g>'
              f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="{rx}" fill="none" {LINEA}/>')
    return d


def g(d, delay=0.0):
    d.raw(f'<g class="e" style="animation-delay:{delay:.2f}s">')


def panel(d, x, y, w, h, rx=16):
    d.raw(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="url(#vid)" {LINEA}/>'
          f'<rect x="{x+rx}" y="{y}" width="{w-2*rx}" height="1" fill="url(#filo)"/>')


def foto(d, archivo, x, y, w, h, rx, cid):
    datos = base64.b64encode(open(os.path.join(ROOT, "img", archivo), "rb").read()).decode()
    tipo = "png" if archivo.endswith("png") else "jpeg"
    d.defs.append(f'<clipPath id="{cid}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}"/></clipPath>')
    d.raw(f'<image href="data:image/{tipo};base64,{datos}" x="{x}" y="{y}" width="{w}" height="{h}" '
          f'preserveAspectRatio="xMidYMin slice" clip-path="url(#{cid})"/>')


def fila_chips(d, x, y, w, chips, h=40, size=15, gap=8):
    """Reparte los chips para que la fila ocupe exactamente todo el ancho: nunca quedan huecos."""
    base = [width(t, "Outfit", 500, size) + (26 if s else 0) + 22 for t, s in chips]
    extra = (w - gap * (len(chips) - 1) - sum(base)) / len(chips)
    assert extra >= 0, (chips, extra)
    for (t, s), b in zip(chips, base):
        cw = b + extra
        d.raw(f'<rect x="{x:.1f}" y="{y}" width="{cw:.1f}" height="{h}" rx="11" fill="url(#vid)" {LINEA}/>')
        tx = x + (cw - (b - 22)) / 2
        if s:
            d.raw(f'<path transform="translate({tx:.1f} {y+(h-18)/2}) scale(.75)" d="{icon(s)}" fill="{MARCA[s]}"/>')
            tx += 26
        d.t(tx, y + h / 2 + size * .35, t, "Outfit", 500, size, BLANCO)
        x += cw + gap


def titulo(d, x, y, texto, size=32):
    d.t(x, y, texto, "Sora", 700, size, BLANCO, ls=-.03)


def flecha(d, x, y, color):
    d.raw(f'<path d="M{x:.1f} {y}h12m-5-5 5 5-5 5" fill="none" stroke="{color}" stroke-width="2" '
          f'stroke-linecap="round" stroke-linejoin="round"/>')


# ---------- Cabecera ----------
def cabecera():
    W, H = 900, 430
    d = nuevo(W, H, "Dennys Vela, desarrollador full-stack", 28, luz=(.85, .1))
    g(d, .05); foto(d, "dennys.jpg", 48, 40, 92, 92, 46, "yo")
    d.raw('<circle cx="94" cy="86" r="46" fill="none" stroke="#fff" stroke-opacity=".3" stroke-width="2"/>')
    d.t(158, 81, "Desarrollador full-stack", "Outfit", 500, 20, BLANCO)
    d.t(158, 107, "Quito, Ecuador · 1 año de experiencia", "Outfit", 400, 16, TEXTO); d.raw('</g>')
    g(d, .12)
    d.t(45, 218, "Dennys", "Sora", 700, 72, BLANCO, ls=-.04)
    d.t(45, 292, "Vela", "Sora", 700, 72, BLANCO, ls=-.04)
    d.raw(f'<rect x="{45+width("Vela","Sora",700,72,-.04)+6:.0f}" y="280" width="12" height="12" rx="3" fill="{ROJO}"/></g>')
    g(d, .2)
    for i, l in enumerate(["Creo sistemas y webs completas,", "del diseño a la base de datos y el servidor."]):
        d.t(48, 344 + i * 27, l, "Outfit", 400, 19, TEXTO)
    d.raw('</g>')
    # ventana de código
    x, y, w, h = 452, 63, 400, 304
    g(d, .25)
    d.raw(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="{PANEL}" {LINEA} filter="url(#som)"/>'
          f'<path d="M{x} {y+40}h{w}" stroke="#fff" stroke-opacity=".08"/>')
    for i, c in enumerate([ROJO, "#e3b341", "#3fb950"]):
        d.raw(f'<circle cx="{x+22+i*18}" cy="{y+20}" r="5" fill="{c}"/>')
    d.t(x + w / 2, y + 25, "dennys.js", "Mono", 400, 13, SUAVE, anchor="middle")
    K, S, P, V, N = "#c792ea", "#a5d6a7", "#82aaff", "#e8ecf1", "#f7b267"
    codigo = [
        [("const ", K), ("dennys", V), (" = {", SUAVE)],
        [("  rol", P), (": ", SUAVE), ("'Full-Stack'", S), (",", SUAVE)],
        [("  creando", P), (": ", SUAVE), ("'CUFAMEC'", S), (",", SUAVE)],
        [("  frontend", P), (": [", SUAVE), ("'React'", S), (", ", SUAVE), ("'Tailwind'", S), ("],", SUAVE)],
        [("  backend", P), (": [", SUAVE), ("'Node'", S), (", ", SUAVE), ("'Kotlin'", S), ("],", SUAVE)],
        [("  datos", P), (": [", SUAVE), ("'PostgreSQL'", S), (", ", SUAVE), ("'MariaDB'", S), ("],", SUAVE)],
        [("  deploy", P), (": [", SUAVE), ("'Docker'", S), (", ", SUAVE), ("'CI'", S), ("],", SUAVE)],
        [("  seo", P), (": ", SUAVE), ("true", N), (",", SUAVE)],
        [("};", SUAVE)],
    ]
    for i, linea in enumerate(codigo):
        ly = y + 70 + i * 27
        g(d, .45 + i * .09)
        d.t(x + 20, ly, str(i + 1), "Mono", 400, 13.5, "#4b5563")
        cx = x + 46
        for t, c in linea:
            n = len(t) - len(t.lstrip(" "))
            adv = width("a", "Mono", 400, 14.5)
            d.t(cx + n * adv, ly, t.lstrip(" "), "Mono", 400, 14.5, c)
            cx += len(t) * adv
        d.raw('</g>')
    d.css.append('.cur{animation:cur 1.1s steps(1) infinite}@keyframes cur{50%{opacity:0}}')
    d.raw(f'<rect class="cur" x="{x+68}" y="{y+70+8*27-13}" width="8" height="17" fill="{BLANCO}"/></g>')
    d.save("cabecera.svg")


def boton(txt, archivo, slug=None, claro=False):
    H, tw = 52, width(txt, "Outfit", 600, 17)
    W = int(tw + 98)
    d = nuevo(W, H, txt, marco=False)
    fondo, tinta = (BLANCO, "#0c0e12") if claro else (PANEL2, BLANCO)
    d.raw(f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="14" fill="{fondo}" stroke="#808a97" stroke-opacity=".45"/>')
    if slug:
        d.raw(f'<path transform="translate(22 16) scale(.83)" d="{icon(slug)}" fill="{tinta}"/>')
    else:
        d.raw(f'<g transform="translate(22 18)" fill="none" stroke="{tinta}" stroke-width="1.8" stroke-linejoin="round">'
              '<rect width="20" height="16" rx="3"/><path d="M1 2l9 7 9-7"/></g>')
    d.t(54, 32, txt, "Outfit", 600, 17, tinta)
    flecha(d, 54 + tw + 10, 26, tinta)
    d.save(archivo)


# ---------- CUFAMEC ----------
def cufamec():
    W, H = 900, 816
    d = nuevo(W, H, "CUFAMEC, mecánica y facturación", 28, luz=(.5, .15))
    g(d, .05)
    foto(d, "cufamec-emblema.png", 40, 38, 74, 74, 0, "emb")
    d.t(130, 77, "CUFAMEC", "Sora", 700, 38, BLANCO, ls=-.03)
    d.t(132, 105, "Mecánica y facturación para talleres", "Outfit", 400, 18, TEXTO)
    et = "Proyecto propio, en desarrollo"
    ew = width(et, "Outfit", 500, 15) + 44
    d.raw(f'<rect x="{W-40-ew:.1f}" y="56" width="{ew:.1f}" height="38" rx="12" fill="url(#vid)" {LINEA}/>'
          f'<circle cx="{W-40-ew+19:.1f}" cy="75" r="4" fill="#3fb950"/>')
    d.t(W - 40 - ew + 31, 80, et, "Outfit", 500, 15, BLANCO)
    d.raw('</g>')
    # capturas reales: tablero detrás, panel delante y celular
    g(d, .15)
    d.raw('<g filter="url(#som)"><rect x="40" y="140" width="700" height="394" rx="14" fill="#0b0d10"/></g>')
    foto(d, "cufamec-panel.jpg", 40, 140, 700, 394, 14, "c1")
    d.raw(f'<rect x="40" y="140" width="700" height="394" rx="14" fill="none" stroke="#fff" stroke-opacity=".18"/></g>')
    g(d, .3)
    d.raw('<g filter="url(#som)"><rect x="624" y="164" width="236" height="388" rx="30" fill="#05070a"/></g>')
    foto(d, "cufamec-movil.jpg", 631, 171, 222, 374, 24, "c2")
    d.raw('<rect x="624.5" y="164.5" width="235" height="387" rx="30" fill="none" stroke="#fff" stroke-opacity=".28"/></g>')
    # funciones: 4 columnas del mismo ancho
    f = [("Recepción", "Ingreso del vehículo con fotos y firma"), ("Órdenes", "Tablero por etapas y aviso por WhatsApp"),
         ("Factura SRI", "Firma, envío y PDF desde la misma orden"), ("Caja y stock", "Cobros, inventario y estadísticas")]
    cw = (W - 80 - 36) / 4
    for i, (t, s) in enumerate(f):
        g(d, .35 + i * .06); x = 40 + i * (cw + 12)
        panel(d, x, 582, cw, 96)
        d.t(x + 18, 615, t, "Sora", 600, 18, BLANCO, ls=-.02)
        for j, l in enumerate(wrap(s, "Outfit", 400, 15.5, cw - 32)):
            d.t(x + 18, 641 + j * 20, l, "Outfit", 400, 15.5, TEXTO)
        d.raw('</g>')
    g(d, .6)
    fila_chips(d, 40, 690, W - 80, [("React", "react"), ("Vite", "vite"), ("Tailwind CSS", "tailwindcss"), ("Zod", "zod"), ("PWA", "pwa")], h=38)
    fila_chips(d, 40, 736, W - 80, [("Node.js", "nodedotjs"), ("Express", "express"), ("MariaDB", "mariadb"), ("Docker", "docker"), ("Caddy", "caddy")], h=38)
    d.raw('</g>')
    d.save("cufamec.svg")


# ---------- Tarjetas de proyecto (dos por fila) ----------
def tarjeta(nombre, desc, chips, accion, archivo, imagen=None, dibujo=None):
    W, H = 440, 478
    d = nuevo(W, H, nombre, 24)
    g(d, .05)
    if imagen:
        foto(d, imagen, 14, 14, 412, 206, 14, "im")
    else:
        d.raw(f'<rect x="14" y="14" width="412" height="206" rx="14" fill="{PANEL2}"/>')
        dibujo(d)
    d.raw(f'<rect x="14.5" y="14.5" width="411" height="205" rx="14" fill="none" {LINEA}/></g>')
    g(d, .15)
    d.t(26, 262, nombre, "Sora", 700, 25, BLANCO, ls=-.03)
    lineas = wrap(desc, "Outfit", 400, 17, W - 52)
    assert len(lineas) == 3, (nombre, lineas)
    for j, l in enumerate(lineas):
        d.t(26, 294 + j * 24, l, "Outfit", 400, 17, TEXTO)
    fila_chips(d, 26, 366, W - 52, chips, h=36, size=14.5, gap=6)
    aw = width(accion, "Outfit", 600, 17)
    d.t(26, 444, accion, "Outfit", 600, 17, BLANCO)
    flecha(d, 26 + aw + 10, 438.5, ROJO)
    d.raw('</g>')
    d.save(archivo)


def dibujo_datos(d):
    """Ilustración abstracta de un dashboard (sin cifras)."""
    d.raw(f'<rect x="36" y="38" width="112" height="70" rx="10" fill="url(#vid)" {LINEA}/><rect x="36" y="118" width="112" height="78" rx="10" fill="url(#vid)" {LINEA}/>'
          f'<rect x="160" y="38" width="244" height="158" rx="10" fill="url(#vid)" {LINEA}/>'
          '<rect x="50" y="54" width="46" height="7" rx="3.5" fill="#8d97a4"/><rect x="50" y="74" width="74" height="16" rx="4" fill="#61dafb"/>'
          '<circle cx="92" cy="157" r="23" fill="none" stroke="#fff" stroke-opacity=".12" stroke-width="11"/>'
          '<circle cx="92" cy="157" r="23" fill="none" stroke="#3fcf8e" stroke-width="11" stroke-dasharray="96 145" transform="rotate(-90 92 157)"/>')
    for i, a in enumerate([48, 72, 60, 96, 84, 118, 104]):
        d.raw(f'<rect x="{180+i*30}" y="{180-a}" width="18" height="{a}" rx="5" fill="#4f8ef7" fill-opacity="{.45+i*.08:.2f}"/>')


def dibujo_capas(d):
    for i, (t, c) in enumerate([("Controller", "#7f52ff"), ("Service", "#6db33f"), ("Repository", "#4169e1")]):
        y = 36 + i * 58
        d.raw(f'<rect x="{60}" y="{y}" width="320" height="46" rx="11" fill="url(#vid)" {LINEA}/><rect x="60" y="{y+10}" width="4" height="26" rx="2" fill="{c}"/>')
        d.t(84, y + 28.5, t, "Mono", 400, 16, BLANCO)
        if i < 2:
            d.raw(f'<path d="M220 {y+47}v10" stroke="#8d97a4" stroke-width="2"/>')


# ---------- CleanTok (ancho completo) ----------
def cleantok():
    W, H = 900, 384
    d = nuevo(W, H, "CleanTok, 1.er lugar en el Reto 1 del Hackathon Expo Clean Ecuador 2026", 28, luz=(.9, 0))
    g(d, .05)
    d.t(40, 76, "CleanTok", "Sora", 700, 34, BLANCO, ls=-.03)
    d.t(41, 106, "Trazabilidad y abastecimiento de insumos de limpieza", "Outfit", 400, 18, TEXTO)
    d.raw(f'<rect x="{W-40-290}" y="44" width="290" height="66" rx="16" fill="url(#vid)" stroke="#e3b341" stroke-opacity=".55"/>')
    d.t(W - 40 - 272, 72, "1.er lugar, Reto 1", "Sora", 600, 18, "#f0c95c", ls=-.02)
    d.t(W - 40 - 272, 95, "Hackathon Expo Clean Ecuador 2026", "Outfit", 400, 15.5, TEXTO)
    d.raw('</g>')
    pasos = [("Escaneo QR", "Consumo por piso desde la app"), ("Inventario", "Stock y alertas antes de que falte"),
             ("Compra", "Proveedores cotizan y se compara"), ("Ruta", "Entrega optimizada con GPS")]
    cw = (W - 80 - 36) / 4
    for i, (t, s) in enumerate(pasos):
        x = 40 + i * (cw + 12)
        g(d, .15 + i * .07)
        panel(d, x, 138, cw, 128)
        d.raw(f'<circle cx="{x+31}" cy="168" r="14" fill="#fff" fill-opacity=".08" {LINEA}/>')
        d.t(x + 31, 173, str(i + 1), "Sora", 600, 14, BLANCO, anchor="middle")
        d.t(x + 54, 174, t, "Sora", 600, 17, BLANCO, ls=-.02)
        for j, l in enumerate(wrap(s, "Outfit", 400, 15.5, cw - 32)):
            d.t(x + 18, 212 + j * 21, l, "Outfit", 400, 15.5, TEXTO)
        d.raw('</g>')
    g(d, .45)
    fila_chips(d, 40, 278, W - 80, [("Kotlin", "kotlin"), ("Spring Boot", "springboot"), ("Jetpack Compose", None), ("React", "react"), ("Docker", "docker")])
    d.t(41, 350, "En equipo · premio de USD 3.000 y acceso a un programa de aceleración", "Outfit", 500, 16, BLANCO)
    d.raw('</g>')
    d.save("cleantok.svg")


# ---------- Trayectoria ----------
def trayectoria():
    W = 900
    it = [("Ahora", "CUFAMEC", "Mi sistema para talleres, que diseño y programo por mi cuenta."),
          ("Ahora", "CEO Marketing USA", "Desarrollador web: sitios responsivos, SEO y posicionamiento."),
          ("Pasantía", "MINTEL", "Dashboard de indicadores del portal de datos abiertos."),
          ("Formación", "PUCE", "Desarrollo de Software. Mi titulación es SSSWAP Colisiones.")]
    H = 316
    d = nuevo(W, H, "Trayectoria", 28)
    titulo(d, 40, 70, "Trayectoria")
    cw = (W - 80 - 36) / 4
    d.raw(f'<path d="M40 116H{W-40}" stroke="#fff" stroke-opacity=".16" stroke-width="2"/>')
    for i, (c, n, s) in enumerate(it):
        x = 40 + i * (cw + 12)
        g(d, .1 + i * .08)
        d.raw(f'<circle cx="{x+8}" cy="116" r="7" fill="{BG}" stroke="{"#3fb950" if i < 2 else "#8d97a4"}" stroke-width="3"/>')
        panel(d, x, 140, cw, 140)
        d.t(x + 16, 167, c, "Outfit", 500, 14.5, SUAVE)
        d.t(x + 16, 192, n, "Sora", 600, 16.5, BLANCO, ls=-.03)
        for j, l in enumerate(wrap(s, "Outfit", 400, 15, cw - 30)):
            d.t(x + 16, 217 + j * 19, l, "Outfit", 400, 15, TEXTO)
        d.raw('</g>')
    d.save("trayectoria.svg")


# ---------- Tecnologías ----------
def tecnologias():
    W = 900
    grupos = [
        ("Frontend", [[("HTML5", "html5"), ("CSS3", "css"), ("JavaScript", "javascript"), ("TypeScript", "typescript")],
                      [("React", "react"), ("Vite", "vite"), ("Tailwind CSS", "tailwindcss"), ("Ionic", "ionic")]]),
        ("Backend", [[("Node.js", "nodedotjs"), ("Express", "express"), ("Kotlin", "kotlin"), ("Spring Boot", "springboot"), ("Python", "python")]]),
        ("Bases de datos", [[("PostgreSQL", "postgresql"), ("MariaDB", "mariadb"), ("MongoDB", "mongodb"), ("Supabase", "supabase")]]),
        ("DevOps", [[("Docker", "docker"), ("GitHub Actions", "githubactions"), ("AWS EC2 y Cognito", "_aws")],
                    [("Linux", "linux"), ("Caddy", "caddy"), ("Jest", "jest")]]),
        ("Marketing", [[("SEO", "_lupa"), ("Posicionamiento web", "_sube"), ("Diseño responsivo", "_movil")]]),
    ]
    H = 104 + sum(len(f) * 50 + 28 for _, f in grupos) + 22
    d = nuevo(W, H, "Tecnologías", 28)
    titulo(d, 40, 70, "Tecnologías")
    y = 104
    for i, (n, filas) in enumerate(grupos):
        alto = len(filas) * 50 + 16
        g(d, .1 + i * .07)
        panel(d, 40, y, W - 80, alto)
        d.t(60, y + alto / 2 + 6, n, "Sora", 600, 16.5, BLANCO, ls=-.02)
        for k, fila in enumerate(filas):
            fila_chips(d, 206, y + 12 + k * 50, W - 40 - 12 - 206, fila, h=42)
        d.raw('</g>')
        y += alto + 12
    d.save("tecnologias.svg")


def web(nombre, dominio, archivo):
    """Caja enlazable, tres por fila."""
    W, H = 290, 92
    d = nuevo(W, H, f"{nombre}, {dominio}", 18)
    for y, t, fam, peso, tam, col in ((40, nombre, "Sora", 600, 18, BLANCO), (67, dominio, "Outfit", 400, 16, TEXTO)):
        assert width(t, fam, peso, tam) < W - 28, t
        d.t(W / 2, y, t, fam, peso, tam, col, anchor="middle")
    d.save(archivo)


def contacto():
    W, H = 900, 150
    d = nuevo(W, H, "¿Construimos algo juntos? dennysvela@hotmail.com", 28, luz=(.9, 1))
    titulo(d, 40, 72, "¿Construimos algo juntos?", 30)
    d.t(41, 106, "dennysvela@hotmail.com", "Outfit", 400, 19, TEXTO)
    d.raw(f'<rect x="{W-94}" y="48" width="54" height="54" rx="16" fill="{BLANCO}"/>')
    d.raw(f'<path d="M{W-77} 75h20m-8-8 8 8-8 8" fill="none" stroke="#0c0e12" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>')
    d.save("contacto.svg")


if __name__ == "__main__":
    cabecera()
    boton("Escríbeme", "boton-correo.svg", claro=True)
    boton("Ver repositorios", "boton-repos.svg", "github")
    cufamec()
    cleantok()
    tarjeta("SSSWAP Colisiones", "Mi proyecto de titulación: citas, órdenes, tienda y chatbot con IA (Gemini) para un taller, con 4 roles, pruebas y CI.",
            [("React", "react"), ("Express", "express"), ("PostgreSQL", "postgresql")], "Ver sitio web", "ssswap-colisiones.svg", "ssswap.jpg")
    tarjeta("TattoolShop", "E-commerce para un estudio de tatuajes con 3 sucursales: carrito, pagos con PayPhone y panel de administración.",
            [("React", "react"), ("Express", "express"), ("Supabase", "supabase")], "Ver repositorio", "tattoolshop.svg", "tattool.jpg")
    tarjeta("Portal de Datos Abiertos", "Dashboard de indicadores de datos abiertos que desarrollé en mi pasantía en MINTEL, conectado a la API de CKAN.",
            [("React", "react"), ("API de CKAN", None)], "Ver dashboard", "datos-abiertos.svg", dibujo=dibujo_datos)
    tarjeta("API REST Estudiantes", "Servicio para gestionar estudiantes con arquitectura por capas: controlador, servicio y repositorio bien separados.",
            [("Kotlin", "kotlin"), ("Spring Boot", "springboot")], "Ver repositorio", "api-estudiantes.svg", dibujo=dibujo_capas)
    trayectoria()
    tecnologias()
    contacto()
    web("Kristian Tree Service", "kristiantreeservicenj.com", "web-kristian.svg")
    web("Storm Shield Roofing", "stormshieldct.com", "web-storm-shield.svg")
    web("A&D Tree Experts", "adtreeexpertsoh.com", "web-ad-tree.svg")
