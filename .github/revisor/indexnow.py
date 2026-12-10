"""Avisa a los buscadores (Bing, Yandex y otros, vía IndexNow) las páginas del sitemap.

Gratis y sin cuenta: la prueba de que el sitio es nuestro es el archivo
<CLAVE>.txt publicado en la raíz del sitio. Uso: python indexnow.py <carpeta_del_sitio>
"""
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from revisar import BASE, urls_sitemap  # noqa: E402

CLAVE = "f3a9c2e17b6d48e0a5c4b9d2e8f1a7c3"


def main(sitio: Path) -> int:
    urls = urls_sitemap(sitio) or []
    if not urls:
        print("sitemap vacío o dañado: no se avisa nada")
        return 0
    cuerpo = json.dumps({
        "host": "pserranomustafa-creator.github.io",
        "key": CLAVE,
        "keyLocation": f"{BASE}{CLAVE}.txt",
        "urlList": urls,
    }).encode()
    req = urllib.request.Request("https://api.indexnow.org/indexnow", data=cuerpo,
                                 headers={"Content-Type": "application/json; charset=utf-8"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            print(f"IndexNow respondió {r.status}: {len(urls)} páginas avisadas")
    except urllib.error.HTTPError as e:
        print(f"IndexNow respondió {e.code}: {e.read()[:200]!r}")
    except Exception as e:  # el aviso nunca debe tumbar la revisión
        print(f"IndexNow no respondió: {e}")
    return 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1])))
