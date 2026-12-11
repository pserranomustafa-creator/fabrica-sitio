"""Revisor del sitio de La Fábrica.

Corre en GitHub Actions (que sí puede abrir github.io) y escribe estado.md y
estado.json. Los agentes de la nube los leen con:
    git -C ../fabrica-sitio fetch origin estado
    git -C ../fabrica-sitio show origin/estado:estado.md

Uso: python revisar.py <carpeta_del_sitio> <carpeta_salida> [--sin-red]
Solo usa la librería estándar de Python.
"""
import json
import re
import sys
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlparse

BASE = "https://pserranomustafa-creator.github.io/fabrica-sitio/"
PAYPAL = re.compile(r"^https://(www\.)?paypal\.me/empresa707/\d+(\.\d{1,2})?USD$")
BOGOTA = timezone(timedelta(hours=-5))


class Pagina(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links, self.titulo, self.descripcion = [], "", ""
        self.h1, self.noindex, self._en_titulo = 0, False, False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("a", "link") and a.get("href"):
            self.links.append(a["href"])
        if tag in ("img", "script") and a.get("src"):
            self.links.append(a["src"])
        if tag == "title":
            self._en_titulo = True
        if tag == "h1":
            self.h1 += 1
        if tag == "meta":
            nombre = (a.get("name") or "").lower()
            if nombre == "description":
                self.descripcion = (a.get("content") or "").strip()
            if nombre == "robots" and "noindex" in (a.get("content") or "").lower():
                self.noindex = True

    def handle_endtag(self, tag):
        if tag == "title":
            self._en_titulo = False

    def handle_data(self, data):
        if self._en_titulo:
            self.titulo += data.strip()


def url_de(sitio: Path, archivo: Path) -> str:
    rel = archivo.relative_to(sitio).as_posix()
    if rel == "index.html":
        return BASE
    if rel.endswith("/index.html"):
        return BASE + rel[: -len("index.html")]
    return BASE + rel


def archivo_de(sitio: Path, url: str):
    """Archivo local que sirve esa URL del sitio, o None si no existe."""
    ruta = urlparse(url).path
    prefijo = urlparse(BASE).path
    if not ruta.startswith(prefijo):
        return None
    rel = ruta[len(prefijo):]
    candidato = sitio / rel
    if rel == "" or rel.endswith("/"):
        candidato = candidato / "index.html"
    elif candidato.is_dir():
        candidato = candidato / "index.html"
    return candidato if candidato.is_file() else None


def urls_sitemap(sitio: Path):
    mapa = sitio / "sitemap.xml"
    if not mapa.is_file():
        return None
    try:
        raiz = ET.parse(mapa).getroot()
    except ET.ParseError:
        return None
    return [e.text.strip() for e in raiz.iter() if e.tag.endswith("loc") and e.text]


def revisar_local(sitio: Path):
    """Problemas que se ven sin internet. Devuelve (errores, avisos, paginas)."""
    errores, avisos, paginas = [], [], []
    en_mapa = urls_sitemap(sitio)
    if en_mapa is None:
        errores.append("sitemap.xml falta o está dañado")
        en_mapa = []
    for archivo in sorted(sitio.rglob("*.html")):
        partes_ruta = archivo.relative_to(sitio).parts
        if any(p.startswith(".") for p in partes_ruta) or partes_ruta[0] in ("assets", "shots"):
            continue  # carpetas internas: el diseño y las capturas no son páginas
        if re.fullmatch(r"google[0-9a-f]+\.html", archivo.name):
            continue  # archivo de verificación de Google Search Console: no se borra
        url = url_de(sitio, archivo)
        paginas.append(url)
        p = Pagina()
        p.feed(archivo.read_text(encoding="utf-8", errors="replace"))
        nombre = url.replace(BASE, "/") or "/"
        es_descarga = "/descarga" in url
        if not p.titulo:
            errores.append(f"{nombre}: no tiene <title>")
        if not es_descarga:
            if not p.descripcion:
                avisos.append(f"{nombre}: no tiene meta description (Google)")
            if p.h1 != 1:
                avisos.append(f"{nombre}: tiene {p.h1} títulos h1 (debe ser 1)")
            if url not in en_mapa and not p.noindex:
                avisos.append(f"{nombre}: no está en sitemap.xml")
        elif not p.noindex:
            avisos.append(f"{nombre}: página de descarga sin noindex (Google la puede mostrar gratis)")
        for href in p.links:
            if href.startswith(("mailto:", "tel:", "#", "data:", "javascript:")):
                continue
            destino = urljoin(url, href)
            if "paypal" in destino.lower() and not destino.startswith(BASE):
                if not PAYPAL.match(destino):
                    errores.append(f"{nombre}: botón de PayPal mal hecho: {href}")
                continue
            if destino.startswith(BASE) and archivo_de(sitio, destino.split("#")[0].split("?")[0]) is None:
                errores.append(f"{nombre}: enlace roto a {href}")
    for url in en_mapa:
        if archivo_de(sitio, url) is None:
            errores.append(f"sitemap.xml apunta a una página que no existe: {url}")
    return errores, avisos, paginas


def abrir(url: str) -> int:
    for intento in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "revisor-fabrica"})
            with urllib.request.urlopen(req, timeout=20) as r:
                return r.status
        except urllib.error.HTTPError as e:
            codigo = e.code
        except Exception:
            codigo = 0
        time.sleep(5 * (intento + 1))
    return codigo


def revisar_en_vivo(paginas):
    errores = []
    for url in paginas:
        codigo = abrir(url)
        if codigo != 200:
            errores.append(f"{url} no abre en internet (código {codigo or 'sin respuesta'})")
    return errores


def main(argv):
    sitio, salida = Path(argv[1]), Path(argv[2])
    sin_red = "--sin-red" in argv
    errores, avisos, paginas = revisar_local(sitio)
    if not sin_red:
        errores += revisar_en_vivo(paginas)
    ahora = datetime.now(BOGOTA).strftime("%Y-%m-%d %H:%M")
    ok = not errores
    salida.mkdir(parents=True, exist_ok=True)
    datos = {"fecha_bogota": ahora, "ok": ok, "paginas": len(paginas),
             "errores": errores, "avisos": avisos, "revisado_en_vivo": not sin_red}
    (salida / "estado.json").write_text(json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")
    lineas = [f"# Estado del sitio — {ahora} (hora de Bogotá)", "",
              f"**{'TODO BIEN' if ok else 'HAY ERRORES: arréglalos antes de publicar algo nuevo'}**",
              f"Páginas revisadas: {len(paginas)} ({'abiertas en internet' if not sin_red else 'solo archivos'})", ""]
    lineas += ["## Errores"] + [f"- {e}" for e in errores] + [""] if errores else []
    lineas += ["## Avisos (mejoras)"] + [f"- {a}" for a in avisos] + [""] if avisos else []
    (salida / "estado.md").write_text("\n".join(lineas), encoding="utf-8")
    print("\n".join(lineas))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
