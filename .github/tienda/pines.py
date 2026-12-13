"""Hace los pines de Pinterest (PNG 1000x1500) y el feed RSS que Pinterest lee solo.

Uso:  python .github/tienda/pines.py
- 3 pines por producto (uno por cada hoja de PRODUCTOS en armar.py) y 1 por guía.
- Las imágenes quedan en pines/<nombre>.png y el feed en feed.xml (RSS 2.0).
- Si una imagen ya existe no se vuelve a dibujar (así no cambia lo que Pinterest ya publicó).
  Para rehacerla, bórrala antes de correr el script.
- Las cifras de las hojas son ejemplos; nunca pongas reseñas ni ventas inventadas.
"""
import html
import json
import pathlib
import re
import sys
from datetime import datetime, timedelta, timezone
from email.utils import format_datetime

from PIL import Image, ImageDraw, ImageFont

RAIZ = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from armar import PACK, PRODUCTOS, cop, precio_txt, suma_cop  # noqa: E402

BASE = "https://pserranomustafa-creator.github.io/fabrica-sitio/"
W, H = 1000, 1500
# colores del sitio desde el 2026-12-13 (crema, verde y amarillo); AZUL guarda el nombre viejo pero ya es el verde
FONDO, TINTA, GRIS, AZUL, BLANCO, LINEA = "#fff8ef", "#1c1917", "#6b5e55", "#0e7c55", "#ffffff", "#eadfce"
AMARILLO, VERDE_OSCURO, MENTA = "#ffc93c", "#12382b", "#d4f3e3"
INICIO = datetime(2026, 12, 11, 12, 0, tzinfo=timezone.utc)
PINES_POR_DIA = 10


def fuente(tam, negrita=False):
    nombres = (["segoeuib.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf"] if negrita
               else ["segoeui.ttf", "arial.ttf", "DejaVuSans.ttf"])
    carpetas = ["C:/Windows/Fonts", "/usr/share/fonts/truetype/dejavu", "/usr/share/fonts/TTF", ""]
    for n in nombres:
        for c in carpetas:
            try:
                return ImageFont.truetype(str(pathlib.Path(c) / n) if c else n, tam)
            except OSError:
                continue
    return ImageFont.load_default()


def partir(d, texto, f, ancho):
    lineas, actual = [], ""
    for palabra in texto.split():
        prueba = (actual + " " + palabra).strip()
        if d.textlength(prueba, font=f) <= ancho:
            actual = prueba
        else:
            lineas.append(actual)
            actual = palabra
    if actual:
        lineas.append(actual)
    return lineas


def texto(d, xy, txt, f, color, ancho, interlineado=1.18):
    x, y = xy
    for linea in partir(d, txt, f, ancho):
        d.text((x, y), linea, font=f, fill=color)
        y += int(f.size * interlineado)
    return y


def tabla(d, x, y, ancho, cols, filas):
    fh, fc = fuente(30, True), fuente(30)
    alto = 74
    anchos = [ancho * (0.44 if i == 0 else 0.56 / (len(cols) - 1)) for i in range(len(cols))]
    d.rounded_rectangle((x, y, x + ancho, y + alto * (len(filas) + 1)), 14, fill=BLANCO, outline=LINEA, width=2)
    d.rounded_rectangle((x, y, x + ancho, y + alto), 14, fill=AZUL)
    d.rectangle((x, y + alto - 14, x + ancho, y + alto), fill=AZUL)
    for r, fila in enumerate([cols] + filas):
        cx, cy = x, y + r * alto
        if r > 1:
            d.line((x, cy, x + ancho, cy), fill=LINEA, width=2)
        for i, celda in enumerate(fila):
            f = fh if r == 0 else fc
            color = BLANCO if r == 0 else (TINTA if i == 0 else GRIS)
            t = str(celda)
            if i == 0:
                d.text((cx + 22, cy + 20), t, font=f, fill=color)
            else:
                d.text((cx + anchos[i] - 22 - d.textlength(t, font=f), cy + 20), t, font=f, fill=color)
            cx += anchos[i]
    return y + alto * (len(filas) + 1)


def marca(d):
    # la marca del sitio: tres barras de distinto largo y el nombre
    for i, largo in enumerate((44, 34, 22)):
        d.rounded_rectangle((70, 1376 + i * 15, 70 + largo, 1386 + i * 15), 4, fill=AZUL)
    d.text((130, 1370), "Kit Práctico", font=fuente(40, True), fill=TINTA)


def pin_producto(p, hoja, ruta, n=1):
    im = Image.new("RGB", (W, H), FONDO)
    d = ImageDraw.Draw(im)
    pildora(d, f"Plantilla de Excel · {precio_txt(p)}")
    titulo = p["h1"] if n == 1 else (hoja[0] if "Excel" in hoja[0] else hoja[0] + " en Excel")
    y = texto(d, (70, 190), titulo, fuente(80, True), TINTA, 860, 1.12)
    y = texto(d, (70, y + 28), hoja[1], fuente(38), GRIS, 840, 1.35)
    fin = tabla(d, 70, y + 70, 860, hoja[2], hoja[3])
    if fin > 1150:
        raise SystemExit(f"El pin {ruta.name} no cabe: acorta el título o el texto de la hoja")
    d.rounded_rectangle((70, 1180, 930, 1290), 18, fill=AZUL)
    t = "En pesos colombianos · pago único"
    f = fuente(38, True)
    d.text(((W - d.textlength(t, font=f)) / 2, 1214), t, font=f, fill=BLANCO)
    marca(d)
    im.save(ruta, optimize=True)


def pildora(d, t):
    """Óvalo de arriba, del ancho de su texto (la fuente cambia entre la laptop y la nube)."""
    f = fuente(30, True)
    d.rounded_rectangle((70, 80, 70 + d.textlength(t, font=f) + 50, 140), 30, fill=BLANCO, outline=LINEA, width=2)
    d.text((95, 92), t, font=f, fill=AZUL)


def pin_guia(titulo, ruta):
    im = Image.new("RGB", (W, H), FONDO)
    d = ImageDraw.Draw(im)
    calc = "calculadora" in titulo.lower() or 'id="calc"' in (RAIZ / ruta.stem.replace("guia-", "", 1) / "index.html").read_text(encoding="utf-8", errors="ignore") if (RAIZ / ruta.stem.replace("guia-", "", 1) / "index.html").exists() else False
    f = fuente(32, True)
    t = "Con calculadora gratis" if calc else "Guía gratis · Colombia"
    d.rounded_rectangle((70, 80, 70 + d.textlength(t, font=f) + 56, 144), 32, fill=AMARILLO)
    d.text((98, 92), t, font=f, fill=TINTA)
    y = texto(d, (70, 200), titulo, fuente(84, True), TINTA, 860, 1.12)
    puntos = ["Explicada paso a paso", "Ejemplo con cifras en pesos", "Hecha para Colombia"]
    if calc:
        puntos.insert(0, "Calcula tu caso en segundos")
    y = max(y + 50, 640)
    d.rounded_rectangle((70, y, 930, y + 50 + 100 * len(puntos)), 26, fill=BLANCO, outline=LINEA, width=2)
    y += 36
    for pt in puntos:
        check(d, 104, y + 4, 40)
        d.text((166, y), pt, font=fuente(42, True), fill=TINTA)
        y += 100
    d.rounded_rectangle((70, 1180, 930, 1290), 18, fill=AZUL)
    t = "Léela gratis en Kit Práctico"
    f = fuente(40, True)
    d.text(((W - d.textlength(t, font=f)) / 2, 1212), t, font=f, fill=BLANCO)
    marca(d)
    im.save(ruta, optimize=True)


def pin_guia_b(titulo, puntos, ruta, etiqueta="GUÍA GRATIS · COLOMBIA"):
    """Segundo diseño para la misma guía: fondo azul y los temas que trae (sus h2)."""
    im = Image.new("RGB", (W, H), AZUL)
    d = ImageDraw.Draw(im)
    d.text((70, 90), etiqueta, font=fuente(32, True), fill=AMARILLO)
    y = texto(d, (70, 160), titulo, fuente(78, True), BLANCO, 860, 1.12)
    y += 50
    d.rounded_rectangle((70, y, 930, min(y + 90 + 110 * len(puntos), 1250)), 22, fill=BLANCO)
    y += 45
    for punto in puntos:
        if y > 1150:
            break
        d.ellipse((110, y + 12, 134, y + 36), fill=AZUL)
        y = texto(d, (160, y), punto, fuente(38, True), TINTA, 730, 1.2) + 40
    d.text((70, 1300), "Con ejemplos en pesos · Kit Práctico", font=fuente(40, True), fill=BLANCO)
    im.save(ruta, optimize=True)


def check(d, x, y, tam=34, fondo=MENTA, color=AZUL):
    d.ellipse((x, y, x + tam, y + tam), fill=fondo)
    d.line((x + tam * .27, y + tam * .52, x + tam * .44, y + tam * .70, x + tam * .74, y + tam * .32), fill=color, width=max(3, tam // 9), joint="curve")


def pin_pack(ruta, version=1):
    """El pack: fondo verde oscuro, sello amarillo, precio grande y la lista de lo que trae."""
    total = suma_cop()
    im = Image.new("RGB", (W, H), VERDE_OSCURO if version == 1 else FONDO)
    d = ImageDraw.Draw(im)
    tinta, suave = (BLANCO, "#cfe3d8") if version == 1 else (TINTA, GRIS)
    f = fuente(32, True)
    sello = f"Te ahorras ${cop(total - int(PACK['precio_cop'].replace('.', '')))}"
    d.rounded_rectangle((70, 80, 70 + d.textlength(sello, font=f) + 56, 144), 32, fill=AMARILLO)
    d.text((98, 92), sello, font=f, fill=TINTA)
    titulo = (f"Las {len(PRODUCTOS)} plantillas de Excel en un solo pack" if version == 1
              else "Ordena tu plata con 5 plantillas de Excel en pesos")
    y = texto(d, (70, 190), titulo, fuente(84, True), tinta, 860, 1.1)
    fp = fuente(44)
    y += 30
    d.text((70, y + 30), f"${cop(total)}", font=fp, fill=suave)
    tw = d.textlength(f"${cop(total)}", font=fp)
    d.line((70, y + 58, 70 + tw, y + 58), fill=suave, width=4)
    d.text((70 + tw + 24, y + 12), f"${PACK['precio_cop']}", font=fuente(76, True), fill=AMARILLO if version == 1 else AZUL)
    y += 140
    caja = BLANCO
    d.rounded_rectangle((70, y, 930, y + 50 + 118 * len(PRODUCTOS)), 26, fill=caja)
    y += 40
    for x in PRODUCTOS:
        nombre = x["nombre"].split(" en Excel")[0].split(" (")[0].split(" y tabla")[0]
        check(d, 104, y + 8, 40)
        texto(d, (166, y), nombre, fuente(44, True), TINTA, 730, 1.15)
        y += 118
    pie = "Pago único · Excel y Google Sheets · Colombia"
    f = fuente(36, True)
    d.text(((W - d.textlength(pie, font=f)) / 2, 1290), pie, font=f, fill=tinta)
    for i, largo in enumerate((44, 34, 22)):
        d.rounded_rectangle((70, 1386 + i * 15, 70 + largo, 1396 + i * 15), 4, fill=AMARILLO if version == 1 else AZUL)
    d.text((130, 1380), "Kit Práctico", font=fuente(40, True), fill=tinta)
    im.save(ruta, optimize=True)


def temas(carpeta):
    s = (RAIZ / carpeta / "index.html").read_text(encoding="utf-8")
    i, j = s.find("<!-- guia:inicio -->"), s.find("<!-- guia:fin -->")
    cuerpo = s[i:j] if i != -1 and j != -1 else s
    h2 = [" ".join(html.unescape(re.sub(r"<[^>]+>", "", t)).split()) for t in re.findall(r"<h2[^>]*>(.*?)</h2>", cuerpo, re.S)]
    h2 = [re.sub(r"\s*\([^)]*\)", "", t).strip() for t in h2]
    return [t for t in h2 if t][:4]


def guias():
    for f in sorted(RAIZ.glob("*/index.html")):
        carpeta = f.parent.name
        if carpeta in {p["slug"] for p in PRODUCTOS} | {PACK["slug"]} or carpeta in {"assets", "shots"}:
            continue
        s = f.read_text(encoding="utf-8")
        if "noindex" in s:
            continue
        h1 = re.search(r"<h1[^>]*>(.*?)</h1>", s, re.S)
        desc = re.search(r'<meta name="description" content="([^"]*)"', s)
        if not h1:
            continue
        titulo = html.unescape(re.sub(r"<[^>]+>", "", h1.group(1))).strip()
        yield carpeta, " ".join(titulo.split()), html.unescape(desc.group(1)) if desc else titulo


def main():
    (RAIZ / "pines").mkdir(exist_ok=True)
    items = []
    for p in PRODUCTOS:
        for n, hoja in enumerate(p["hojas"], 1):
            nombre = f"{p['slug']}-{n}.png"
            ruta = RAIZ / "pines" / nombre
            if not ruta.exists():
                pin_producto(p, hoja, ruta, n)
            titulo = f"{hoja[0]} – {p['nombre']} ({precio_txt(p)})"
            items.append((titulo, BASE + p["slug"] + "/", f"{hoja[1]} {p['descripcion']}", nombre))
    for carpeta, titulo, desc in guias():
        nombre = f"guia-{carpeta}.png"
        ruta = RAIZ / "pines" / nombre
        if not ruta.exists():
            pin_guia(titulo, ruta)
        items.append((titulo, BASE + carpeta + "/", desc, nombre))

    # segundo diseño de cada guía que tenga temas (h2); va al final para no mover las fechas de lo ya publicado
    for carpeta, titulo, desc in guias():
        puntos = temas(carpeta)
        if len(puntos) < 2:
            continue
        nombre = f"guia-{carpeta}-b.png"
        ruta = RAIZ / "pines" / nombre
        if not ruta.exists():
            pin_guia_b(titulo, puntos, ruta)
        items.append((f"{titulo}: {', '.join(puntos[:3]).lower()}"[:100], BASE + carpeta + "/", desc, nombre))

    # el pack completo: dos diseños, van al final
    for v in (1, 2):
        nombre = f"pack-completo-{v}.png"
        ruta = RAIZ / "pines" / nombre
        if not ruta.exists():
            pin_pack(ruta, v)
        titulo = (f"Pack de {len(PRODUCTOS)} plantillas de Excel en pesos (${PACK['precio_cop']})" if v == 1
                  else "Plantillas de Excel para ordenar tu plata: presupuesto, deudas, crédito, inventario y cobros")
        items.append((titulo[:100], BASE + PACK["slug"] + "/",
                      f"Presupuesto mensual, plan para salir de deudas, simulador de crédito, inventario y kit de cobro en Excel, para Colombia. Por separado ${cop(suma_cop())}; el pack ${PACK['precio_cop']}, pago único.",
                      nombre))

    # pines extra que escriben los agentes en .github/tienda/pines-extra.json, en orden (los nuevos al final):
    # [{"id": "presupuesto-mensual-c", "pagina": "presupuesto-mensual", "titulo": "...", "puntos": ["...", "..."], "descripcion": "..."}]
    extra = RAIZ / ".github" / "tienda" / "pines-extra.json"
    if extra.exists():
        import json
        for e in json.loads(extra.read_text(encoding="utf-8")):
            nombre = f"extra-{e['id']}.png"
            ruta = RAIZ / "pines" / nombre
            if not ruta.exists():
                prod = next((p for p in PRODUCTOS if p["slug"] == e["pagina"].strip("/")), None)
                etiqueta = f"PLANTILLA DE EXCEL · {precio_txt(prod)}" if prod else "GUÍA GRATIS · COLOMBIA"
                pin_guia_b(e["titulo"], e["puntos"][:4], ruta, etiqueta)
            items.append((e["titulo"][:100], BASE + e["pagina"].strip("/") + "/", e.get("descripcion", e["titulo"]), nombre))

    # Calendario: cada pin nuevo recibe un día de salida, máximo PINES_POR_DIA por día
    # (una cuenta nueva que publica en masa puede quedar marcada como spam).
    # El feed solo lleva los pines cuyo día ya llegó; los demás esperan su turno.
    cal_archivo = pathlib.Path(__file__).parent / "pines-calendario.json"
    cal = json.loads(cal_archivo.read_text(encoding="utf-8")) if cal_archivo.exists() else {}
    hoy = datetime.now(timezone(timedelta(hours=-5))).date()
    por_dia = {}
    for d in cal.values():
        por_dia[d] = por_dia.get(d, 0) + 1
    for _, _, _, nombre in items:
        if nombre not in cal:
            dia = hoy
            while por_dia.get(dia.isoformat(), 0) >= PINES_POR_DIA:
                dia += timedelta(days=1)
            cal[nombre] = dia.isoformat()
            por_dia[dia.isoformat()] = por_dia.get(dia.isoformat(), 0) + 1
    cal_archivo.write_text(json.dumps(cal, ensure_ascii=False, indent=0, sort_keys=True) + "\n", encoding="utf-8")
    listos = sorted((it for it in items if cal[it[3]] <= hoy.isoformat()), key=lambda it: cal[it[3]])
    en_fila = len(items) - len(listos)
    partes = []
    for i, (titulo, enlace, desc, nombre) in enumerate(listos):
        img = BASE + "pines/" + nombre
        fecha = format_datetime(datetime.fromisoformat(cal[nombre]).replace(hour=12, tzinfo=timezone.utc) + timedelta(minutes=i))
        partes.append(
            "  <item>\n"
            f"    <title>{html.escape(titulo)}</title>\n"
            f"    <link>{enlace}</link>\n"
            f"    <guid isPermaLink=\"false\">{nombre}</guid>\n"
            f"    <pubDate>{fecha}</pubDate>\n"
            f"    <description>{html.escape(desc)}</description>\n"
            f"    <enclosure url=\"{img}\" type=\"image/png\" length=\"{(RAIZ / 'pines' / nombre).stat().st_size}\"/>\n"
            f"    <media:content url=\"{img}\" medium=\"image\" type=\"image/png\"/>\n"
            "  </item>")
    def escribir(archivo, trozos):
        feed = ('<?xml version="1.0" encoding="UTF-8"?>\n'
                '<rss version="2.0" xmlns:media="http://search.yahoo.com/mrss/">\n<channel>\n'
                "  <title>Kit Práctico</title>\n"
                f"  <link>{BASE}</link>\n"
                "  <description>Plantillas de Excel en pesos y guías gratis sobre plata, para Colombia.</description>\n"
                "  <language>es-co</language>\n" + "\n".join(trozos) + "\n</channel>\n</rss>\n")
        (RAIZ / archivo).write_text(feed, encoding="utf-8")

    # Pinterest lee feed-plantillas.xml (tablero "Plantillas de Excel en pesos")
    # y feed-guias.xml (tablero "Finanzas personales en Colombia"). feed.xml tiene todo.
    escribir("feed.xml", partes)
    de_producto = tuple(f"<link>{BASE}{p['slug']}/</link>" for p in PRODUCTOS)
    escribir("feed-plantillas.xml", [t for t in partes if any(x in t for x in de_producto)])
    escribir("feed-guias.xml", [t for t in partes if not any(x in t for x in de_producto)])
    print(f"Listo: {len(items)} pines en pines/; {len(listos)} ya en feed.xml y {en_fila} en fila (máx. {PINES_POR_DIA} nuevos al día)")


if __name__ == "__main__":
    main()
