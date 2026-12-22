"""Arma el sitio de Kit Práctico con el diseño de la tienda.

- Páginas de producto: salen de PRODUCTOS (abajo). Para un producto nuevo, agrega un diccionario y corre esto.
- Guías, descargas y el generador: el agente escribe solo el contenido (h1, párrafos, listas, tablas) en
  <carpeta>/index.html, con <title>, <meta name="description"> y canonical; este programa le pone el menú,
  el diseño, la tarjeta del producto que corresponde y el pie de página. Se puede correr las veces que sea.

Uso (desde la raíz de fabrica-sitio):  python .github/tienda/armar.py
Solo librería estándar.
"""
import html
import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
BASE = "https://pserranomustafa-creator.github.io/fabrica-sitio/"
PAYPAL = "https://paypal.me/empresa707/{precio}USD"
# Hotmart (pago en pesos). Se enciende cuando Hotmart aprueba los productos:
# el agente prueba https://pay.hotmart.com/<codigo> y, si ya no lleva a /error, pone True.
# Encendido el 2026-12-11 (presupuesto, inventario y freelancers aprobados).
# Simulador de crédito (ID 9232320): aprobado y encendido el 2026-12-11.
HOTMART_ACTIVO = True
MARCA_GUIA = "<!-- kit-practico:guia -->"
FLECHA = '<svg class="m-arrow" viewBox="0 0 12 12" aria-hidden="true"><path class="m-arrow__stem" d="M1 6h8"/><path class="m-arrow__head" d="M4.5 2.5 8 6l-3.5 3.5"/></svg>'

PRODUCTOS = [
    {
        "slug": "presupuesto-mensual", "gancho": "¿Llega fin de mes y no sabes en qué se fue la plata?", "hotmart": "https://pay.hotmart.com/Q108919916J", "precio_cop": "27.900", "precio": 7, "nombre": "Presupuesto mensual en Excel",
        "titulo": "Presupuesto mensual en Excel para Colombia (pesos) – USD 7",
        "descripcion": "Plantilla de presupuesto mensual en pesos colombianos: planeado contra real, deudas con interés y meta de ahorro. USD 7, pago único, descarga al momento.",
        "h1": "Presupuesto mensual en Excel, en pesos",
        "lead": "Escribes lo que planeas gastar y lo que gastas de verdad; la hoja te dice cuánto sobra o falta en cada categoría, cuánto pagas de interés y cuándo llegas a tu meta.",
        "archivo": "presupuesto-mensual-colombia.xlsx",
        "palabras": ["presupuesto", "50-30-20", "ahorro", "gastos-hormiga", "emergencia", "cuatro-por-mil", "diciembre", "enero", "prima", "cesantias", "vacaciones", "horas-extra", "salario-neto", "aumento-de-sueldo", "arriendo"],
        "hero": {"cols": ["Categoría", "Planeado", "Real", "Diferencia"], "filas": [
            ["Vivienda", "1.200.000", "1.200.000", "0"], ["Mercado", "800.000", "865.400", "−65.400"],
            ["Transporte", "300.000", "241.000", "59.000"], ["Servicios", "260.000", "248.900", "11.100"]],
            "total": ["Total", "2.560.000", "2.555.300", "4.700"], "tabs": ["Presupuesto", "Movimientos", "Deudas", "Meta de ahorro"]},
        "hojas": [
            ("Presupuesto con 10 categorías", "Vivienda, mercado, transporte, salud, deudas y más; lo real se suma solo desde tus movimientos.",
             ["Categoría", "Planeado", "Real"], [["Salud", "150.000", "92.000"], ["Educación", "300.000", "300.000"], ["Deudas", "450.000", "450.000"]], "Presupuesto"),
            ("Deudas con su interés del mes", "Pones saldo, tasa efectiva anual y cuota; la hoja calcula el interés y los meses para terminar.",
             ["Deuda", "Saldo", "Meses"], [["Tarjeta", "2.400.000", "14"], ["Crédito moto", "5.900.000", "27"], ["Celular", "680.000", "6"]], "Deudas"),
            ("Meta de ahorro con fecha", "Escribes la meta y cuánto ahorras al mes; ves cuánto falta y en cuántos meses llegas.",
             ["Dato", "Valor"], [["Meta", "3.000.000"], ["Ahorro por mes", "250.000"], ["Meses para llegar", "8"]], "Meta de ahorro"),
        ],
        "cifra": "500 gastos e ingresos",
    },
    {
        "slug": "inventario-ventas", "gancho": "¿Vendes todos los días y no sabes cuánto ganas de verdad?", "hotmart": "https://pay.hotmart.com/K108919975P", "precio_cop": "31.900", "precio": 8, "nombre": "Inventario y ventas en Excel",
        "titulo": "Control de inventario y ventas en Excel para negocio pequeño (pesos) – USD 8",
        "descripcion": "Plantilla de inventario y ventas en pesos para negocios pequeños en Colombia: stock, aviso de reponer, margen y ganancia. USD 8, pago único.",
        "h1": "Inventario y ventas en Excel para tu negocio",
        "lead": "Anotas lo que compras y lo que vendes; la hoja lleva el stock de 200 productos, marca lo que toca reponer y te muestra la ganancia del mes.",
        "archivo": "control-inventario-ventas.xlsx",
        "palabras": ["inventario", "-iva-", "precio-de-venta", "equilibrio", "flujo-de-caja", "separar-finanzas", "ganancia", "descuento-porcentaje", "comision-de-ventas", "vender-al-dia", "costo-de-un-producto"],
        "hero": {"cols": ["Producto", "Costo", "Precio", "Stock"], "filas": [
            ["Camiseta talla M", "18.000", "35.000", "3"], ["Gorra negra", "12.500", "28.000", "18"],
            ["Medias x3", "6.000", "15.000", "2"], ["Termo 500 ml", "21.000", "42.000", "9"]],
            "total": ["Por reponer", "", "", "2"], "tabs": ["Productos", "Compras", "Ventas", "Resumen"]},
        "hojas": [
            ("Productos con su margen", "Costo y precio de cada producto; el margen en pesos y en porcentaje sale solo.",
             ["Producto", "Margen", "%"], [["Camiseta M", "17.000", "49%"], ["Gorra negra", "15.500", "55%"], ["Termo 500 ml", "21.000", "50%"]], "Productos"),
            ("Aviso de reponer", "Pones el mínimo de cada producto y la hoja marca REPONER cuando el stock llega ahí.",
             ["Producto", "Stock", "Mínimo"], [["Camiseta M", "3", "5"], ["Medias x3", "2", "6"], ["Gorra negra", "18", "4"]], "Productos"),
            ("Resumen de ganancia", "Ventas totales, costo de lo vendido, ganancia bruta y valor del inventario, sin fórmulas tuyas.",
             ["Concepto", "Valor"], [["Ventas", "4.820.000"], ["Costo vendido", "2.410.000"], ["Ganancia bruta", "2.410.000"]], "Resumen"),
        ],
        "cifra": "200 productos",
    },
    {
        "slug": "kit-freelancers", "gancho": "¿Te deben plata y ya perdiste la cuenta de quién y cuánto?", "hotmart": "https://pay.hotmart.com/O108920008U", "precio_cop": "35.900", "precio": 9, "nombre": "Kit de cobro para freelancers",
        "titulo": "Kit de cobro para freelancers en Excel (Colombia) – USD 9",
        "descripcion": "Kit en Excel para freelancers en Colombia: cuentas de cobro con días de atraso, ingresos y gastos, cotizador y cuánto cobrar por hora. USD 9.",
        "h1": "Kit de cobro en Excel para freelancers",
        "lead": "Llevas tus cuentas de cobro con su fecha límite y días de atraso, tus ingresos y gastos con lo que apartas para impuestos, y un cotizador por horas.",
        "archivo": "kit-cobro-freelancers.xlsx",
        "palabras": ["cobro", "cotizacion", "cobrar", "freelance", "contrato", "recordatorio", "seguridad-social", "factura"],
        "hero": {"cols": ["Cliente", "Valor", "Fecha límite", "Atraso"], "filas": [
            ["Agencia Norte", "1.800.000", "29 nov", "12 días"], ["Café La Loma", "450.000", "15 dic", "0"],
            ["Tienda Sol", "920.000", "7 dic", "4 días"], ["Estudio Ocre", "1.250.000", "20 dic", "0"]],
            "total": ["Pendiente", "4.420.000", "", ""], "tabs": ["Cuentas de cobro", "Ingresos y gastos", "Cotizador", "Clientes"]},
        "hojas": [
            ("Ingresos, gastos e impuestos", "Hasta 300 movimientos; la hoja aparta el porcentaje que tú eliges para impuestos y ahorro.",
             ["Concepto", "Valor"], [["Ingresos", "5.200.000"], ["Gastos", "1.340.000"], ["Para impuestos", "520.000"]], "Ingresos y gastos"),
            ("Cotizador por horas", "Horas por valor, descuento y anticipo; sale el total listo para mandar al cliente.",
             ["Ítem", "Horas", "Subtotal"], [["Diseño del logo", "12", "960.000"], ["Ajustes", "4", "320.000"], ["Total", "", "1.280.000"]], "Cotizador"),
            ("Cuánto cobrar por hora", "Escribes cuánto quieres ganar al mes y cuántas horas facturas; la hoja te da tu tarifa.",
             ["Dato", "Valor"], [["Meta al mes", "4.000.000"], ["Horas facturables", "100"], ["Tarifa por hora", "40.000"]], "Cotizador"),
        ],
        "cifra": "100 cuentas de cobro",
    },
    {
        "slug": "prestamo-amortizacion", "gancho": "Antes de firmar un crédito, mira cuánto vas a pagar de verdad", "hotmart": "https://pay.hotmart.com/Y108920787A", "precio_cop": "23.900", "precio": 6, "nombre": "Simulador de crédito y tabla de amortización en Excel",
        "titulo": "Simulador de crédito y tabla de amortización en Excel (Colombia, pesos) – USD 6",
        "descripcion": "Plantilla en Excel para calcular la cuota, los intereses y la tabla de amortización de un crédito en pesos colombianos, con abonos extra y comparador de dos ofertas. USD 6.",
        "h1": "Simulador de crédito en Excel, en pesos",
        "lead": "Escribes cuánto te prestan, la tasa efectiva anual y los meses; la hoja te da la cuota, los intereses, la tabla mes a mes y cuánto ahorras si abonas extra.",
        "archivo": "prestamo-amortizacion-colombia.xlsx",
        "palabras": ["tasa-efectiva", "interes-simple", "credito", "prestamo", "amortizacion"],
        "hero": {"cols": ["Mes", "Cuota", "Intereses", "Saldo"], "filas": [
            ["1", "517.326", "180.876", "9.663.549"], ["2", "517.326", "174.790", "9.321.013"],
            ["3", "517.326", "168.600", "8.972.287"], ["4", "517.326", "162.289", "8.617.250"]],
            "total": ["Intereses 24 meses", "", "2.415.833", ""], "tabs": ["Crédito", "Tabla", "Comparar"]},
        "hojas": [
            ("Cuota e intereses al instante", "Valor, tasa efectiva anual y plazo; salen la cuota mensual y lo que pagas en total.",
             ["Dato", "Valor"], [["Crédito", "10.000.000"], ["Tasa E.A.", "24%"], ["Cuota mensual", "517.326"]], "Crédito"),
            ("Tabla de amortización mes a mes", "Cuánto de cada cuota va a intereses y cuánto a capital, hasta 120 meses.",
             ["Mes", "Intereses", "Capital"], [["1", "180.876", "336.451"], ["2", "174.790", "342.536"], ["3", "168.600", "348.727"]], "Tabla"),
            ("Abonos extra y comparador", "Anota un abono extra en cualquier mes y mira cuánto interés ahorras; compara dos ofertas de crédito.",
             ["Oferta", "Cuota", "Intereses"], [["A: 24 meses al 24%", "517.326", "2.415.833"], ["B: 36 meses al 21%", "367.644", "3.235.195"]], "Comparar"),
        ],
        "cifra": "120 meses",
    },
    {
        "slug": "plan-salir-de-deudas", "gancho": "¿Tienes varias deudas y no sabes cuál pagar primero?", "precio_cop": "23.900", "precio": 6, "nombre": "Plan para salir de deudas en Excel (bola de nieve y avalancha)",
        "titulo": "Plan para salir de deudas en Excel: bola de nieve y avalancha (Colombia, pesos) – USD 6",
        "descripcion": "Plantilla en Excel para salir de deudas en pesos colombianos: anotas tus deudas, eliges bola de nieve o avalancha y ves en qué orden pagar, en cuántos meses terminas y cuántos intereses te ahorras. USD 6.",
        "h1": "Plan para salir de deudas en Excel, en pesos",
        "lead": "Anotas hasta 10 deudas con su saldo, tasa y cuota mínima; eliges bola de nieve o avalancha, y la hoja te dice en qué orden pagar, en cuántos meses quedas libre y cuántos intereses te ahorras.",
        "archivo": "plan-salir-de-deudas-colombia.xlsx",
        "palabras": ["salir-de-deudas", "bola-de-nieve", "abonar-capital"],
        "hero": {"cols": ["Orden", "Deuda", "Saldo", "Se paga en"], "filas": [
            ["1", "Celular a cuotas", "680.000", "mes 3"], ["2", "Préstamo familiar", "1.500.000", "mes 6"],
            ["3", "Tarjeta de crédito", "2.400.000", "mes 10"], ["4", "Crédito de moto", "5.900.000", "mes 16"]],
            "total": ["Libre en", "", "16 meses", ""], "tabs": ["Deudas", "Plan", "Mes a mes"]},
        "hojas": [
            ("Tus deudas en una sola hoja", "Saldo, tasa efectiva anual y cuota mínima de hasta 10 deudas, y cuánto extra puedes pagar al mes.",
             ["Deuda", "Saldo", "Tasa"], [["Tarjeta", "2.400.000", "28%"], ["Crédito moto", "5.900.000", "22%"], ["Celular", "680.000", "18%"]], "Deudas"),
            ("Orden de pago y meses para terminar", "Elige bola de nieve (la más pequeña primero) o avalancha (la de más interés primero) y mira en qué mes termina cada una.",
             ["Orden", "Deuda", "Mes"], [["1", "Celular", "3"], ["2", "Préstamo familiar", "6"], ["3", "Tarjeta", "10"]], "Plan"),
            ("Cuánto te ahorras en intereses", "Compara tu plan con pagar solo las cuotas mínimas, con una gráfica del saldo mes a mes.",
             ["Opción", "Meses", "Intereses"], [["Con tu plan", "16", "1.498.592"], ["Solo mínimas", "23", "2.105.715"]], "Mes a mes"),
        ],
        "cifra": "10 deudas",
    },
]

FUENTES = '''<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=IBM+Plex+Mono:wght@400;500&display=swap" rel="stylesheet">'''

RAIZ_CSS = ''':root {
  --p-bg: #fff8ef; --p-surface: #ffefd9; --p-ink: #1c1917; --p-muted: #6b5e55;
  --p-accent: #0e7c55; --p-accent-ink: #ffffff; --p-action: #0e7c55; --p-action-ink: #ffffff;
  --p-inv-bg: #12382b; --p-inv-surface: #194a39; --p-inv-ink: #fff8ef; --p-inv-muted: #c9d8cf;
  --p-inv-accent: #ffc93c; --p-inv-accent-ink: #1c1917; --p-inv-action: #ffc93c; --p-inv-action-ink: #1c1917;
  --font-display: "Plus Jakarta Sans", system-ui, sans-serif;
  --font-text: "Plus Jakarta Sans", system-ui, sans-serif;
  --font-mono: "IBM Plex Mono", ui-monospace, "SFMono-Regular", Menlo, Consolas, monospace;
  --display-weight: 800; --display-tracking: -0.02em; --display-tracking-xl: -0.03em; --ly-scale: 0.98;
  --amarillo: #ffc93c; --coral: #ff7a59; --menta: #d4f3e3;
}'''


def e(t):
    return html.escape(str(t), quote=True)


def cabeza(titulo, descripcion, canonical, pre, extra="", robots=""):
    return f'''<!doctype html>
<html lang="es" data-type="software" data-ground="sand" data-radius="round" data-buttons="pill" data-motion>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(titulo)}</title>
<meta name="description" content="{e(descripcion)}">
{robots}<meta property="og:type" content="website">
<meta property="og:title" content="{e(titulo)}">
<meta property="og:description" content="{e(descripcion)}">
<meta property="og:image" content="{BASE}share.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{pre}favicon.svg" type="image/svg+xml">
<meta name="theme-color" content="#fff8ef">
{f'<link rel="canonical" href="{e(canonical)}">' if canonical else ''}
<meta name="site-kind" content="software">
<meta name="page-type" content="software">
{FUENTES}
<link rel="stylesheet" href="{pre}assets/system.css">
<link rel="stylesheet" href="{pre}assets/ui/cards.css">
<link rel="stylesheet" href="{pre}assets/motion/motion.css">
<link rel="stylesheet" href="{pre}assets/backgrounds/backgrounds.css">
<link rel="stylesheet" href="{pre}assets/layout/layout.css">
<link rel="stylesheet" href="{pre}assets/icons/icon.css">
<style>
{RAIZ_CSS}
</style>
<link rel="stylesheet" href="{pre}assets/tienda.css">
<script>document.documentElement.classList.add('m-enter');setTimeout(()=>document.documentElement.classList.add('m-enter-done'),700)</script>
<script src="{pre}assets/backgrounds/backgrounds.js"></script>
{extra}</head>
<body>
'''


def menu(pre, boton_txt, boton_href):
    return f'''<header class="nav nav--centre">
  <div class="wrap nav__bar">
    <a class="skip-link" href="#top">Ir al contenido</a>
    <a class="nav__logo" href="{pre}"><span class="mark" data-mark="stack" aria-hidden="true"></span>Kit Práctico</a>
    <nav class="nav__links" aria-label="Principal">
      <div class="nav__item">
        <a class="nav__link" href="{pre}#plantillas">Plantillas <svg class="chev" viewBox="0 0 12 12" aria-hidden="true"><path d="M3 4.5l3 3 3-3" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg></a>
        <div class="nav__menu">
          <div class="wrap grid">
            <div class="menu-col span-4"><p class="t-label">Para tu casa</p>
              <a href="{pre}presupuesto-mensual/">Presupuesto mensual<span>Lo planeado contra lo real</span></a>
              <a href="{pre}prestamo-amortizacion/">Simulador de crédito<span>Cuota, intereses y abonos extra</span></a>
              <a href="{pre}plan-salir-de-deudas/">Plan para salir de deudas<span>Bola de nieve o avalancha</span></a></div>
            <div class="menu-col span-4"><p class="t-label">Para tu negocio</p>
              <a href="{pre}inventario-ventas/">Inventario y ventas<span>Stock, reponer y ganancia</span></a>
              <a href="{pre}kit-freelancers/">Kit de cobro para freelancers<span>Quién te debe y cuánto cobrar</span></a></div>
            <div class="menu-col span-4"><p class="t-label">Gratis</p>
              <a href="{pre}cuenta-de-cobro-gratis/">Cuenta de cobro<span>Hecha en tu navegador</span></a></div>
          </div>
        </div>
      </div>
      <div class="nav__item"><a class="nav__link" href="{pre}#compra">Compra</a></div>
      <div class="nav__item"><a class="nav__link" href="{pre}#gratis">Gratis</a></div>
      <div class="nav__item"><a class="nav__link" href="{pre}#preguntas">Preguntas</a></div>
    </nav>
    <div class="nav__actions"><a class="btn btn--primary" href="{boton_href}">{e(boton_txt)}</a></div>
    <button class="nav__toggle" type="button" aria-expanded="false" aria-label="Menú">
      <svg width="18" height="18" viewBox="0 0 18 18" aria-hidden="true"><path d="M2 5h14M2 13h14" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>
    </button>
  </div>
</header>
'''


def enlaces_pie(pre):
    """Las columnas del pie salen de la portada, con las rutas ajustadas a la profundidad de la página."""
    portada = (RAIZ / "index.html").read_text(encoding="utf-8")
    m = re.search(r'<div class="closing__links">.*?</div>\s*</div>\s*</div>\s*</footer>', portada, re.S)
    bloque = m.group(0).rsplit("</div>", 2)[0]  # hasta el cierre de .closing__links
    bloque = re.sub(r'href="(?!https?:|#|mailto:)([^"]*)"', lambda x: f'href="{pre}{x.group(1)}"', bloque)
    bloque = bloque.replace(f'href="{pre}#top"', f'href="{pre}"').replace('href="#top"', f'href="{pre}"')
    return bloque


def pie(pre, h2, linea, boton_txt, boton_href):
    return f'''<footer class="footer closing footer--statement g2" id="contact" aria-labelledby="close-h">
  <div class="wrap">
    <div class="closing__cta close--type">
      <div class="section-head"><h2 id="close-h">{e(h2)}</h2><p>{e(linea)}</p></div>
      <a class="btn btn--primary btn--xl btn--wide" href="{boton_href}">{e(boton_txt)}{FLECHA}</a>
    </div>
    {enlaces_pie(pre)}
    </div>
  </div>
</footer>
<nav class="actionbar" aria-label="Acción rápida"><a class="btn btn--primary" href="{boton_href}">{e(boton_txt)}</a></nav>
<script type="module" src="{pre}assets/system.js"></script>
<script type="module" src="{pre}assets/motion/motion.js"></script>
<script type="module" src="{pre}assets/layout/layout.js"></script>
</body>
</html>
'''


def celda_clase(v, col):
    if col == 0:
        return ""
    clase = "n"
    if v.startswith("−") or "días" in v and v != "0":
        clase += " neg"
    return clase


def hoja(cols, filas, tabs, activa, total=None, mini=False, archivo=None):
    n = len(cols)
    celdas = "".join(f'<span class="hoja__h{" n" if i else ""}">{e(c)}</span>' for i, c in enumerate(cols))
    for f in filas:
        celdas += "".join(f'<span class="{celda_clase(v, i)}">{e(v)}</span>' for i, v in enumerate(f))
    if total:
        celdas += "".join(f'<span class="hoja__t {celda_clase(v, i)}">{e(v)}</span>' for i, v in enumerate(total))
    barra = f'<div class="hoja__bar"><span class="hoja__dots"><i></i><i></i><i></i></span><b>{e(archivo)}</b></div>' if archivo else ""
    pest = "".join(f'<span{" class=\"on\"" if t == activa else ""}>{e(t)}</span>' for t in tabs)
    return (f'<div class="hoja{" hoja--mini" if mini else ""}" aria-hidden="true">{barra}'
            f'<div class="hoja__grid hoja__grid--{n}">{celdas}</div><div class="hoja__tabs">{pest}</div></div>')


def en_pesos(p):
    """El producto se cobra primero en pesos con Hotmart (aprobado y encendido)."""
    return bool(HOTMART_ACTIVO and p.get("hotmart"))


def precio_txt(p):
    return f'${p["precio_cop"]}' if en_pesos(p) else f'USD {p["precio"]}'


# El pack: las plantillas juntas con descuento real (la suma de los precios sueltos).
PACK = {"slug": "pack-completo", "precio_cop": "59.900", "precio": 15, "hotmart": "",
        "nombre": "Pack completo: las 5 plantillas de Excel"}


def cop(n):
    return f"{n:,}".replace(",", ".")


def suma_cop():
    return sum(int(x["precio_cop"].replace(".", "")) for x in PRODUCTOS if x.get("precio_cop"))


def confianza(pesos):
    """La fila de confianza bajo el botón: solo cosas ciertas."""
    items = ["Pago único, sin mensualidades"]
    if pesos:
        items.append("Garantía de 7 días con Hotmart")
    items.append("Sirve en Excel, Google Sheets y el celular")
    check = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3 8.5l3 3 7-7" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>'
    return '<ul class="confianza">' + "".join(f"<li>{check}{e(t)}</li>" for t in items) + "</ul>"


def banda_pack(pre):
    total = suma_cop(); pack = int(PACK["precio_cop"].replace(".", ""))
    return f'''
  <section class="section banda-pack" id="pack" aria-labelledby="pack-h">
    <div class="wrap">
      <div class="banda-pack__caja">
        <div>
          <p class="sello">Oferta del pack</p>
          <h2 id="pack-h">Llévate las {len(PRODUCTOS)} plantillas por ${PACK["precio_cop"]}</h2>
          <p>Presupuesto, deudas, crédito, inventario y cobros: por separado cuestan <s>${cop(total)}</s>. Con el pack te ahorras <b>${cop(total - pack)}</b>.</p>
        </div>
        <a class="btn btn--primary btn--xl" href="{pre}{PACK["slug"]}/">Ver el pack completo{FLECHA}</a>
      </div>
    </div>
  </section>'''


def hotmart_linea(p):
    if not en_pesos(p):
        return ""
    return (f'\n          <p class="muted">¿Pagas desde fuera de Colombia? <a href="{PAYPAL.format(precio=p["precio"])}">Paga USD {p["precio"]} con PayPal</a> '
            'y luego baja el archivo en <a href="descarga/">la página de descarga</a>.</p>')


def pagina_producto(p):
    pre = "../"
    pesos = en_pesos(p)
    if pesos:
        pago = p["hotmart"]
        comprar = f'Comprar por ${p["precio_cop"]} con Hotmart'
    else:
        pago = PAYPAL.format(precio=p["precio"])
        comprar = f'Comprar por USD {p["precio"]} con PayPal'
    precio = precio_txt(p)
    h = p["hero"]
    tarjetas = ""
    for titulo, texto, cols, filas, pest in p["hojas"]:
        tarjetas += f'''
        <article class="card card--row card--open span-4">
          <h3>{e(titulo)}</h3>
          <p>{e(texto)}</p>
          <div class="panel" role="img" aria-label="{e(titulo)}: {e(", ".join(cols))}">{hoja(cols, filas, [pest], pest, mini=True)}</div>
        </article>'''
    otros = [o for o in PRODUCTOS if o["slug"] != p["slug"]]
    garantia_faq = ('\n          <div class="faq__item"><h3>¿Y si no me sirve?</h3><p>Si pagaste con Hotmart, tienes 7 días de garantía: '
                    'pides la devolución en Hotmart y te regresan tu dinero.</p></div>') if pesos else ""
    if pesos:
        paso1 = (f'''<article class="card card--row span-4"><span class="step-num">1</span><h3>Paga en pesos con Hotmart</h3>
          <p>El botón abre el pago de Hotmart con ${p["precio_cop"]} COP. Con tarjeta de crédito también puedes pagar en cuotas.</p>
          <div class="panel"><div class="logo-pago" aria-hidden="true"><b>${p["precio_cop"]} COP</b></div></div></article>''')
        paso2 = ('''<article class="card card--row span-4"><span class="step-num">2</span><h3>Recibe el archivo en tu correo</h3>
          <p>Hotmart te manda el acceso al correo que pongas al pagar. Ahí descargas el archivo .xlsx.</p>''')
        faq_recibo = ('<div class="faq__item"><h3>¿Cómo recibo el archivo?</h3><p>Pagas en Hotmart y te llega el acceso a tu correo. '
                      'Si pagaste con PayPal desde fuera de Colombia, lo bajas en <a href="descarga/">la página de descarga</a>.</p></div>')
    else:
        paso1 = (f'''<article class="card card--row span-4"><span class="step-num">1</span><h3>Paga con PayPal</h3>
          <p>El botón abre PayPal con USD {p["precio"]} ya puestos. PayPal cobra y te manda el recibo.</p>
          <div class="panel"><div class="logo-pago" aria-hidden="true"><img src="{pre}assets/icons/paypal.svg" alt="" width="48" height="56"><b>USD {p["precio"]}</b></div></div></article>''')
        paso2 = ('''<article class="card card--row span-4"><span class="step-num">2</span><h3>Abre la página de descarga</h3>
          <p>Vuelves aquí y pulsas “Ya pagué”. No hay que crear cuenta ni esperar un correo.</p>''')
        faq_recibo = ('<div class="faq__item"><h3>¿Cómo recibo el archivo?</h3><p>Pagas en PayPal, vuelves a esta página y pulsas “Ya pagué”. '
                      'Ahí descargas el archivo .xlsx al momento.</p></div>')
    cuerpo = f'''<main id="top">
  <section class="hero hero--split" data-enter aria-labelledby="hero-h">
    <div class="wrap">
      <div class="hero-text grid hero-split">
        <div class="hero-copy span-5">
          <p class="sello">{e(p["gancho"])}</p>
          <h1 id="hero-h">{e(p["h1"])}</h1>
          <p class="t-lead">{e(p["lead"])}</p>
          <div class="btn-row">
            <a class="btn btn--primary" href="{pago}">{e(comprar)}{FLECHA}</a>
            {"" if pesos else '<a class="btn btn--secondary" href="descarga/">Ya pagué: ir a la descarga</a>'}
          </div>
          {confianza(pesos)}{hotmart_linea(p)}
          <dl class="hero-facts">
            <div><dt>Precio</dt><dd>{precio}{" COP" if pesos else ""}</dd></div>
            <div><dt>Archivo</dt><dd>.xlsx</dd></div>
            <div><dt>Abre en</dt><dd>Excel y Google Sheets</dd></div>
          </dl>
        </div>
        <div class="hero-visual hoja-marco span-7 start-6" role="img" aria-label="La plantilla {e(p["nombre"])} abierta con datos de ejemplo">
          {hoja(h["cols"], h["filas"], h["tabs"], h["tabs"][0], total=h["total"], archivo=p["archivo"])}
        </div>
      </div>
    </div>
  </section>

  <section class="section" id="trae" aria-labelledby="trae-h">
    <div class="wrap">
      <div class="section-head"><h2 id="trae-h">Lo que trae el archivo. <span class="muted">Escribes en las celdas blancas y el resto se calcula solo.</span></h2></div>
      <div class="grid">{tarjetas}
      </div>
    </div>
  </section>

  <section class="section ground-surface" id="compra" aria-labelledby="compra-h">
    <div class="wrap">
      <div class="section-head"><h2 id="compra-h">Tu plantilla en 3 pasos. <span class="muted">Tarda unos dos minutos.</span></h2></div>
      <div class="grid">
        {paso1}
        {paso2}
          <div class="panel"><div class="descarga-mini" aria-hidden="true"><img src="{pre}assets/icons/xlsx.svg" alt="" width="32" height="32"><span>{e(p["archivo"])}</span><i class="chip">Descargar</i></div></div></article>
        <article class="card card--row span-4"><span class="step-num">3</span><h3>Úsala en Excel o Google Sheets</h3>
          <p>Abres el archivo, escribes tus datos y los totales se calculan solos, también en el celular.</p>
          <div class="panel"><div class="logo-pago" aria-hidden="true"><img src="{pre}assets/icons/xlsx.svg" alt="" width="56" height="56"><img src="{pre}assets/icons/google-sheets.svg" alt="" width="56" height="56"></div></div></article>
      </div>
    </div>
  </section>

{banda_pack(pre)}

  <section class="section libre" id="preguntas" aria-labelledby="preguntas-h">
    <div class="wrap">
      <div class="section-head"><h2 id="preguntas-h">Preguntas sobre esta plantilla</h2></div>
      <div class="grid grid--top">
        <div class="faq span-7">
          {faq_recibo}
          <div class="faq__item"><h3>¿Pago todos los meses?</h3><p>No. Son {precio}{" COP" if pesos else ""} una sola vez y el archivo queda tuyo.</p></div>{garantia_faq}
          <div class="faq__item"><h3>¿Qué hago con los datos de ejemplo?</h3><p>Los borras y escribes los tuyos en las celdas blancas. El resto de la hoja se calcula solo con lo que escribas.</p></div>
          <div class="faq__item"><h3>¿Sirve en Google Sheets?</h3><p>Sí. Sube el archivo a tu Google Drive y ábrelo con Hojas de cálculo, o ábrelo directo en Excel.</p></div>
          <div class="faq__item"><h3>¿Se conecta a mi banco?</h3><p>No. Tú escribes tus datos y se quedan en tu archivo; no se envían a ningún lado.</p></div>
          <div class="faq__item"><h3>¿Puedo usarla en el celular?</h3><p>Sí. Se abre con la app de Excel o con la app de Hojas de cálculo de Google. Para llenarla con más comodidad, es mejor un computador.</p></div>
          <div class="faq__item"><h3>¿Necesito saber Excel?</h3><p>No. Solo escribes en las celdas blancas y las cuentas se hacen solas; no tienes que tocar fórmulas.</p></div>
          <div class="faq__item"><h3>¿Esto es asesoría contable?</h3><p>No. Es una herramienta para organizarte; no reemplaza a un contador ni la facturación electrónica.</p></div>
        </div>
        <div class="span-5 start-8 stack-4 otros">
          <p class="t-label muted">Otras plantillas</p>
          {"".join(f'<a class="card otros__item" href="{pre}{o["slug"]}/"><span class="t-card">{e(o["nombre"])}</span><span class="muted">{precio_txt(o)}</span></a>' for o in otros)}
        </div>
      </div>
    </div>
  </section>
</main>
'''
    usd = f'USD {p["precio"]}'
    titulo = p["titulo"].replace(usd, precio) if pesos else p["titulo"]
    desc = p["descripcion"].replace(usd, f'{precio} COP') if pesos else p["descripcion"]
    texto = cabeza(titulo, desc, f'{BASE}{p["slug"]}/', pre)
    texto += f'<!-- deal: igual que la portada (hero split en las páginas de producto) -->\n'
    texto += menu(pre, comprar, pago) + cuerpo
    import json as _json
    _qa = re.findall(r'<div class="faq__item"><h3>(.*?)</h3><p>(.*?)</p></div>', cuerpo, re.S)
    _qa = [(q, re.sub(r"<[^>]+>", "", a)) for q, a in _qa]
    if _qa:
        texto += '<script type="application/ld+json">' + _json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in _qa]}, ensure_ascii=False) + '</script>\n'
    texto += producto_ld(p["nombre"], desc, f'{BASE}{p["slug"]}/', f'{BASE}pines/{p["slug"]}-1.png', pesos, p.get("precio_cop", ""), p["precio"])
    linea = "Pago único en pesos con Hotmart; el archivo llega a tu correo." if pesos else "Pago único con PayPal y descarga al momento."
    texto += pie(pre, f'{p["nombre"]} por {precio}', linea, comprar, pago)
    (RAIZ / p["slug"]).mkdir(exist_ok=True)
    (RAIZ / p["slug"] / "index.html").write_text(texto, encoding="utf-8")


def producto_ld(nombre, desc, url, imagen, pesos, precio_cop, precio_usd):
    """Datos de producto para Google (precio y garantía). Sin reseñas ni estrellas: no hay y no se inventan."""
    import json as _json
    oferta = {"@type": "Offer", "url": url, "availability": "https://schema.org/InStock",
              "price": precio_cop.replace(".", "") if pesos else str(precio_usd),
              "priceCurrency": "COP" if pesos else "USD"}
    if pesos:
        oferta["hasMerchantReturnPolicy"] = {"@type": "MerchantReturnPolicy", "applicableCountry": "CO",
                                             "returnPolicyCategory": "https://schema.org/MerchantReturnFiniteReturnWindow",
                                             "merchantReturnDays": 7, "returnFees": "https://schema.org/FreeReturn"}
    # producto digital: no hay envío, llega por correo o descarga al momento
    oferta["shippingDetails"] = {"@type": "OfferShippingDetails",
                                 "shippingRate": {"@type": "MonetaryAmount", "value": "0", "currency": oferta["priceCurrency"]},
                                 "shippingDestination": {"@type": "DefinedRegion", "addressCountry": "CO"},
                                 "deliveryTime": {"@type": "ShippingDeliveryTime",
                                                  "handlingTime": {"@type": "QuantitativeValue", "minValue": 0, "maxValue": 0, "unitCode": "DAY"},
                                                  "transitTime": {"@type": "QuantitativeValue", "minValue": 0, "maxValue": 0, "unitCode": "DAY"}}}
    d = {"@context": "https://schema.org", "@type": "Product", "name": nombre, "description": desc, "image": imagen,
         "brand": {"@type": "Brand", "name": "Kit Práctico"}, "offers": oferta}
    return '<script type="application/ld+json">' + _json.dumps(d, ensure_ascii=False) + '</script>\n'


def pagina_pack():
    pre = "../"
    total = suma_cop(); pack = int(PACK["precio_cop"].replace(".", ""))
    if PACK.get("hotmart"):
        pago, comprar, pesos = PACK["hotmart"], f'Comprar el pack por ${PACK["precio_cop"]} con Hotmart', True
    else:
        pago, comprar, pesos = PAYPAL.format(precio=PACK["precio"]), f'Comprar el pack por USD {PACK["precio"]} con PayPal', False
    tarjetas = "".join(f'''
        <a class="card pack__item span-4" href="{pre}{x["slug"]}/">
          <p class="t-label muted">{e(x["gancho"])}</p>
          <h3>{e(x["nombre"])}</h3>
          <p class="muted">{e(x["lead"])}</p>
          <p class="pack__suelto">Suelta: {"$" + x["precio_cop"] if x.get("precio_cop") else precio_txt(x)}</p>
        </a>''' for x in PRODUCTOS) + f'''
        <a class="card pack__item pack__item--total span-4" href="{pago}">
          <p class="t-label">Todo junto</p>
          <h3>Las {len(PRODUCTOS)} por ${PACK["precio_cop"]}</h3>
          <p>En vez de ${cop(total)} comprándolas una por una.</p>
          <p class="pack__suelto">{e(comprar)}</p>
        </a>'''
    h = PRODUCTOS[0]["hero"]
    cuerpo = f'''<main id="top">
  <section class="hero hero--split" data-enter aria-labelledby="hero-h">
    <div class="wrap">
      <div class="hero-text grid hero-split">
        <div class="hero-copy span-5">
          <p class="sello">Te ahorras ${cop(total - pack)}</p>
          <h1 id="hero-h">Las {len(PRODUCTOS)} plantillas de Excel en un solo pack</h1>
          <p class="t-lead">Tu presupuesto, tus deudas, tus créditos, tu negocio y tus cobros, todo en pesos y listo para llenar. Pagas una vez y los archivos son tuyos.</p>
          <p class="precio-ancla"><s>${cop(total)}</s> <b>${PACK["precio_cop"]}</b> <span class="muted">COP{"" if pesos else f" · o USD {PACK['precio']}"}</span></p>
          <div class="btn-row">
            <a class="btn btn--primary" href="{pago}">{e(comprar)}{FLECHA}</a>
            {"" if pesos else '<a class="btn btn--secondary" href="descarga/">Ya pagué: ir a la descarga</a>'}
          </div>
          {confianza(pesos)}
        </div>
        <div class="hero-visual hoja-marco span-7 start-6" role="img" aria-label="Una de las plantillas del pack abierta con datos de ejemplo">
          {hoja(h["cols"], h["filas"], [x["nombre"].split(" en Excel")[0] for x in PRODUCTOS][:4], PRODUCTOS[0]["nombre"].split(" en Excel")[0], total=h["total"], archivo="pack-completo-kit-practico.zip")}
        </div>
      </div>
    </div>
  </section>

  <section class="section libre" id="incluye" aria-labelledby="incluye-h">
    <div class="wrap">
      <div class="section-head"><h2 id="incluye-h">Lo que trae el pack. <span class="muted">{len(PRODUCTOS)} archivos .xlsx, uno para cada problema.</span></h2></div>
      <div class="grid">{tarjetas}
      </div>
    </div>
  </section>

  <section class="section libre" id="preguntas" aria-labelledby="preguntas-h">
    <div class="wrap">
      <div class="section-head"><h2 id="preguntas-h">Preguntas sobre el pack</h2></div>
      <div class="faq">
        <div class="faq__item"><h3>¿Pago todos los meses?</h3><p>No. Es un pago único y los archivos quedan tuyos.</p></div>
        <div class="faq__item"><h3>¿Cuánto me ahorro con el pack?</h3><p>Por separado las {len(PRODUCTOS)} plantillas suman ${cop(total)}; en el pack cuestan ${PACK["precio_cop"]}. La diferencia es ${cop(total - pack)}.</p></div>
        <div class="faq__item"><h3>¿Sirven en Google Sheets?</h3><p>Sí. Sube el archivo a tu Google Drive y ábrelo con Hojas de cálculo, o ábrelo directo en Excel.</p></div>
        <div class="faq__item"><h3>¿Necesito saber Excel?</h3><p>No. Solo escribes en las celdas blancas y las cuentas se hacen solas; no tienes que tocar fórmulas.</p></div>
        <div class="faq__item"><h3>¿Se conecta a mi banco?</h3><p>No. Tú escribes tus datos y se quedan en tu archivo; no se envían a ningún lado.</p></div>
        <div class="faq__item"><h3>¿Esto es asesoría contable?</h3><p>No. Son herramientas para organizarte; no reemplazan a un contador ni la facturación electrónica.</p></div>
      </div>
    </div>
  </section>
</main>
'''
    titulo = f'Pack de {len(PRODUCTOS)} plantillas de Excel para Colombia (pesos) – ${PACK["precio_cop"]}'
    desc = (f'Las {len(PRODUCTOS)} plantillas de Excel de Kit Práctico en un pack: presupuesto, plan para salir de deudas, simulador de crédito, '
            f'inventario y kit de cobro. Por separado ${cop(total)}; el pack ${PACK["precio_cop"]}, pago único.')
    texto = cabeza(titulo, desc, f'{BASE}{PACK["slug"]}/', pre) + menu(pre, comprar, pago) + cuerpo
    import json as _json
    _qa = [(q, re.sub(r"<[^>]+>", "", a)) for q, a in re.findall(r'<div class="faq__item"><h3>(.*?)</h3><p>(.*?)</p></div>', cuerpo, re.S)]
    texto += '<script type="application/ld+json">' + _json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in _qa]}, ensure_ascii=False) + '</script>\n'
    texto += producto_ld(PACK["nombre"], desc, f'{BASE}{PACK["slug"]}/', f'{BASE}pines/pack-completo-1.png', pesos, PACK["precio_cop"], PACK["precio"])
    texto += pie(pre, f'Las {len(PRODUCTOS)} plantillas por ${PACK["precio_cop"]}', f'Por separado cuestan ${cop(total)}. Pago único.', comprar, pago)
    (RAIZ / PACK["slug"] / "descarga").mkdir(parents=True, exist_ok=True)
    (RAIZ / PACK["slug"] / "index.html").write_text(texto, encoding="utf-8")
    # descarga: los 5 archivos, fuera de Google
    enlaces = "".join(f'<li><a href="../../{x["slug"]}/descarga/{x["archivo"]}" download>{e(x["nombre"])}</a> <span class="muted">({x["archivo"]})</span></li>' for x in PRODUCTOS)
    d = cabeza("Descarga del pack completo", "Descarga de las plantillas del pack.", "", "../../", robots='<meta name="robots" content="noindex">\n')
    d += menu("../../", "Volver al pack", "../") + f'''<main id="top">
  <section class="section guia" aria-label="Descarga">
    <div class="wrap"><div class="guia__cuerpo">
      <h1>Tus {len(PRODUCTOS)} plantillas</h1>
      <p>Gracias por tu compra. Descarga cada archivo y ábrelo en Excel o en Google Sheets. Escribe en las celdas blancas: lo demás se calcula solo.</p>
      <ul>{enlaces}</ul>
    </div></div>
  </section>
</main>
''' + pie("../../", "Tus archivos están arriba", "Escribe en las celdas blancas; los totales se calculan solos.", "Volver al pack", "../")
    (RAIZ / PACK["slug"] / "descarga" / "index.html").write_text(d, encoding="utf-8")


def producto_para(carpeta):
    for p in PRODUCTOS:
        if any(w in carpeta for w in p["palabras"]):
            return p
    return PRODUCTOS[0]


def partes(texto):
    """Saca título, descripción, canonical, robots y el contenido, sea una guía simple o una ya armada."""
    def tag(rx):
        m = re.search(rx, texto, re.S | re.I)
        return html.unescape(m.group(1)) if m else ""
    titulo = tag(r"<title>(.*?)</title>")
    desc = tag(r'<meta name="description" content="(.*?)">')
    canon = tag(r'<link rel="canonical" href="(.*?)">')
    robots = '<meta name="robots" content="noindex">\n' if re.search(r'name="robots"[^>]*noindex', texto) else ""
    if MARCA_GUIA in texto:
        cuerpo = texto.split("<!-- guia:inicio -->", 1)[1].split("<!-- guia:fin -->", 1)[0]
        scripts = texto.split("<!-- guia:scripts -->", 1)[1].split("<!-- guia:scripts-fin -->", 1)[0]
    else:
        cuerpo = re.search(r"<body[^>]*>(.*)</body>", texto, re.S | re.I).group(1)
        scripts = "\n".join(re.findall(r"<script\b(?![^>]*src=)[^>]*>.*?</script>", cuerpo, re.S))
        cuerpo = re.sub(r"<script\b.*?</script>", "", cuerpo, flags=re.S)
    return titulo, desc, canon, robots, cuerpo.strip(), scripts.strip()


def pagina_guia(carpeta: Path):
    archivo = carpeta / "index.html"
    rel = archivo.relative_to(RAIZ).as_posix()
    pre = "../" * (rel.count("/"))
    titulo, desc, canon, robots, cuerpo, scripts = partes(archivo.read_text(encoding="utf-8"))
    # el generador ya no vive en la portada
    cuerpo = re.sub(r'href="\.\./"(>[^<]*generador)', r'href="../cuenta-de-cobro-gratis/"\1', cuerpo)
    es_descarga = "/descarga/" in "/" + rel
    p = producto_para(carpeta.as_posix())
    if es_descarga:
        p = next(x for x in PRODUCTOS if f"{x['slug']}/descarga" in rel)
        aside = ""
        boton = ("Volver a la plantilla", "../")
    else:
        pago = PAYPAL.format(precio=p["precio"])
        aside = f'''<aside class="guia__producto card" aria-label="Plantilla relacionada">
          <p class="sello">{e(p["gancho"])}</p>
          <p class="t-card">{e(p["nombre"])}</p>
          <div class="panel" role="img" aria-label="Vista de la plantilla {e(p["nombre"])}">{hoja(p["hojas"][0][2], p["hojas"][0][3], [p["hojas"][0][4]], p["hojas"][0][4], mini=True)}</div>
          <p>{e(p["lead"])}</p>
          <p class="guia__precio">{precio_txt(p)} <span class="muted">{"COP, " if en_pesos(p) else ""}pago único</span></p>
          <a class="btn btn--primary" href="{pre}{p["slug"]}/">Ver la plantilla{FLECHA}</a>
          <a class="guia__pack" href="{pre}{PACK["slug"]}/">O llévate las {len(PRODUCTOS)} por <b>${PACK["precio_cop"]}</b> y ahorra ${cop(suma_cop() - int(PACK["precio_cop"].replace(".", "")))}</a>
        </aside>'''
        boton = ('Ver la plantilla', f'{pre}{p["slug"]}/')
    extra = scripts and f"<!-- guia:scripts -->\n{scripts}\n<!-- guia:scripts-fin -->\n" or "<!-- guia:scripts -->\n<!-- guia:scripts-fin -->\n"
    if not es_descarga and 'id="calc"' in cuerpo:
        # al calcular, aparece la plantilla justo debajo del resultado (el momento en que la persona ya confía)
        cta = (f'<div class="calc-cta"><p class="sello">{e(p["gancho"])}</p>'
               f'<p><b>{e(p["nombre"])}</b>: {e(p["lead"])}</p>'
               f'<a class="btn btn--primary" href="{pre}{p["slug"]}/">Ver la plantilla por {precio_txt(p)}{FLECHA}</a></div>')
        extra += ("<script>(function(){var f=document.getElementById('calc'),v=document.getElementById('vista');if(!f||!v)return;"
                  "f.addEventListener('submit',function(){setTimeout(function(){if(document.querySelector('.calc-cta'))return;"
                  f"v.insertAdjacentHTML('afterend',{json.dumps(cta)});}},50);}});}})();</script>\n")
    texto = cabeza(titulo, desc, canon, pre, robots=robots)
    texto += MARCA_GUIA + "\n" + menu(pre, boton[0], boton[1])
    texto += f'''<main id="top">
  <section class="section guia" aria-label="Guía">
    <div class="wrap">
      <div class="grid grid--top">
        <article class="guia__cuerpo span-7">
<!-- guia:inicio -->
{cuerpo}
<!-- guia:fin -->
        </article>
        {f'<div class="span-4 start-9">{aside}</div>' if aside else ''}
      </div>
    </div>
  </section>
</main>
'''
    if es_descarga:
        cierre = ("Tu archivo está arriba", "Escribe en las celdas blancas; los totales se calculan solos.")
    else:
        cierre = (f'{p["nombre"]} por {precio_txt(p)}', "Pago único en pesos con Hotmart; el archivo llega a tu correo." if en_pesos(p) else "Pago único con PayPal y descarga al momento.")
    pie_html = pie(pre, cierre[0], cierre[1], boton[0], boton[1])
    # datos estructurados para Google: las preguntas frecuentes visibles de la guía (solo las que ya están en la página)
    if not es_descarga and not robots:
        m = re.search(r"<h2[^>]*>\s*(?:\d+\.\s*)?Preguntas frecuentes\s*</h2>(.*?)(?=<h2|\Z)", cuerpo, re.S)
        qa = re.findall(r"<h3[^>]*>(.*?)</h3>\s*<p>(.*?)</p>", m.group(1), re.S) if m else []
        if m and not qa:  # preguntas escritas como <p><b>Pregunta</b> respuesta</p>
            qa = re.findall(r"<p><b>(¿[^<]*?)</b>\s*(.*?)</p>", m.group(1), re.S)
        qa = [(re.sub(r"<[^>]+>", "", q).strip(), re.sub(r"<[^>]+>", "", a).strip()) for q, a in qa]
        if qa:
            extra += ('<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qa]}, ensure_ascii=False) + '</script>\n')
    texto += pie_html.replace("</body>", extra + "</body>")
    archivo.write_text(texto, encoding="utf-8")


def main():
    for p in PRODUCTOS:
        pagina_producto(p)
    pagina_pack()
    slugs = {p["slug"] for p in PRODUCTOS} | {PACK["slug"]}
    hechas = 0
    for carpeta in sorted(RAIZ.iterdir()):
        if not carpeta.is_dir() or carpeta.name.startswith((".", "_")) or carpeta.name in ("assets", "shots", "en"):
            continue
        if carpeta.name == PACK["slug"]:
            continue
        if carpeta.name in slugs:
            d = carpeta / "descarga"
            if (d / "index.html").exists():
                pagina_guia(d); hechas += 1
            continue
        if (carpeta / "index.html").exists():
            pagina_guia(carpeta); hechas += 1
    print(f"Listo: {len(PRODUCTOS)} páginas de producto y {hechas} guías y páginas armadas.")


if __name__ == "__main__":
    sys.exit(main())
