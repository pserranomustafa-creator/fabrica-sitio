"""Printables en inglés (PDF para imprimir) para EE. UU.: segundo experimento de La Fábrica (2026-12-14).

Uso:  python .github/tienda/printables.py
Hace, desde cero y siempre igual:
- los PDF (en/<slug>/download/<archivo>.pdf) con reportlab, tamaño carta;
- las vistas previas (en/<slug>/p<n>.png) con pypdfium2;
- las páginas de venta en inglés (en/, en/<slug>/) y las de descarga (noindex);
- los pines (pines/en-*.png) y el feed feed-printables.xml, con el mismo calendario
  de pines-calendario.json (máximo 10 pines nuevos al día entre los dos scripts).
Cobro: PayPal.me en USD. Nunca pongas reseñas, ventas ni cifras inventadas.
"""
import html
import json
import pathlib
from datetime import datetime, timedelta, timezone
from email.utils import format_datetime

import pypdfium2 as pdfium
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

RAIZ = pathlib.Path(__file__).resolve().parents[2]
EN = RAIZ / "en"
BASE = "https://pserranomustafa-creator.github.io/fabrica-sitio/"
PAYPAL = "https://paypal.me/empresa707/{}USD"
PINES_POR_DIA = 10
MESES = ["January", "February", "March", "April", "May", "June", "July", "August",
         "September", "October", "November", "December"]

TINTA, GRIS, VERDE, MENTA, AMARILLO, LINEA, CREMA, OSCURO = (
    "#1c1917", "#6b5e55", "#0e7c55", "#d4f3e3", "#ffc93c", "#e3d6c3", "#fff8ef", "#12382b")
W, H = letter
M = 42  # margen


# ---------- dibujo del PDF ----------

def col(c, hexa, fill=True):
    (c.setFillColor if fill else c.setStrokeColor)(HexColor(hexa))


def pagina(c, titulo, sub=None, n=None):
    col(c, VERDE)
    c.rect(M, H - 52, 34, 6, stroke=0, fill=1)
    col(c, TINTA)
    c.setFont("Helvetica-Bold", 24)
    c.drawString(M, H - 84, titulo)
    y = H - 84
    if sub:
        col(c, GRIS)
        c.setFont("Helvetica", 10.5)
        c.drawString(M, H - 102, sub)
        y = H - 102
    col(c, GRIS)
    c.setFont("Helvetica", 8)
    c.drawString(M, 26, "Kit Práctico printables · for personal use")
    if n:
        c.drawRightString(W - M, 26, str(n))
    return y - 24


def campo(c, x, y, etiqueta, ancho):
    col(c, GRIS)
    c.setFont("Helvetica-Bold", 8)
    c.drawString(x, y + 4, etiqueta.upper())
    col(c, LINEA, False)
    c.setLineWidth(0.8)
    c.line(x + c.stringWidth(etiqueta.upper(), "Helvetica-Bold", 8) + 6, y + 2, x + ancho, y + 2)


def tabla(c, x, y, anchos, cabeceras, filas, alto=21):
    total = sum(anchos)
    col(c, MENTA)
    c.roundRect(x, y - alto, total, alto, 4, stroke=0, fill=1)
    col(c, OSCURO)
    c.setFont("Helvetica-Bold", 8.5)
    cx = x
    for a, t in zip(anchos, cabeceras):
        c.drawString(cx + 6, y - alto + 7, t.upper())
        cx += a
    col(c, LINEA, False)
    c.setLineWidth(0.7)
    for i in range(1, filas + 1):
        yy = y - alto * (i + 1)
        c.line(x, yy, x + total, yy)
    cx = x
    for a in anchos[:-1]:
        cx += a
        c.line(cx, y - alto, cx, y - alto * (filas + 1))
    return y - alto * (filas + 1)


def casillas(c, x, y, cols, filas, lado, etiquetas=None, gap=4, alto=None):
    alto = alto or lado
    c.setLineWidth(0.9)
    for f in range(filas):
        for k in range(cols):
            i = f * cols + k
            bx, by = x + k * (lado + gap), y - (f + 1) * alto - f * gap
            col(c, VERDE, False)
            c.roundRect(bx, by, lado, alto, 3, stroke=1, fill=0)
            if etiquetas:
                col(c, GRIS)
                tam = 8 if lado < 40 else 10
                c.setFont("Helvetica", tam)
                c.drawCentredString(bx + lado / 2, by + alto / 2 - 3, etiquetas[i])
    return y - filas * (alto + gap)


def renglones(c, x, y, ancho, n, sep=22):
    col(c, LINEA, False)
    c.setLineWidth(0.7)
    for i in range(1, n + 1):
        c.line(x, y - i * sep, x + ancho, y - i * sep)
    return y - n * sep


def check(c, x, y, lado=9):
    col(c, VERDE, False)
    c.setLineWidth(0.9)
    c.roundRect(x, y, lado, lado, 2, stroke=1, fill=0)


def texto(c, x, y, lineas, tam=10.5, sep=15, negrita_primera=False):
    for i, l in enumerate(lineas):
        col(c, TINTA if (negrita_primera and i == 0) else GRIS)
        c.setFont("Helvetica-Bold" if (negrita_primera and i == 0) else "Helvetica", tam)
        c.drawString(x, y - i * sep, l)
    return y - len(lineas) * sep


def portada(c, titulo, sub, dentro):
    col(c, CREMA)
    c.rect(0, 0, W, H, stroke=0, fill=1)
    col(c, AMARILLO)
    c.roundRect(M, H - 120, 170, 26, 13, stroke=0, fill=1)
    col(c, TINTA)
    c.setFont("Helvetica-Bold", 10)
    c.drawCentredString(M + 85, H - 111, "PRINTABLE PLANNER")
    c.setFont("Helvetica-Bold", 44)
    y = H - 190
    for parte in titulo:
        c.drawString(M, y, parte)
        y -= 50
    col(c, GRIS)
    c.setFont("Helvetica", 14)
    for l in sub:
        c.drawString(M, y - 6, l)
        y -= 20
    y -= 40
    col(c, "#ffffff")
    alto = 40 + 26 * len(dentro)
    c.roundRect(M, y - alto, W - 2 * M, alto, 14, stroke=0, fill=1)
    col(c, VERDE)
    c.setFont("Helvetica-Bold", 11)
    c.drawString(M + 24, y - 30, "WHAT'S INSIDE")
    for i, l in enumerate(dentro):
        yy = y - 58 - i * 26
        col(c, MENTA)
        c.circle(M + 31, yy + 4, 7, stroke=0, fill=1)
        col(c, VERDE, False)
        c.setLineWidth(1.6)
        c.line(M + 27.5, yy + 4, M + 30, yy + 1.5)
        c.line(M + 30, yy + 1.5, M + 34.5, yy + 7)
        col(c, TINTA)
        c.setFont("Helvetica", 12)
        c.drawString(M + 48, yy, l)
    col(c, OSCURO)
    c.rect(0, 0, W, 64, stroke=0, fill=1)
    col(c, CREMA)
    c.setFont("Helvetica-Bold", 12)
    c.drawString(M, 28, "Kit Práctico")
    c.setFont("Helvetica", 10)
    c.drawRightString(W - M, 28, "Print at home · US Letter (fits A4 with 'fit to page')")


def como_usar(c, pasos, nota, n):
    y = pagina(c, "How to use this planner", "Five minutes to set up. Then a few minutes a week.", n)
    for i, (t, d) in enumerate(pasos, 1):
        col(c, AMARILLO)
        c.circle(M + 14, y - 8, 14, stroke=0, fill=1)
        col(c, TINTA)
        c.setFont("Helvetica-Bold", 13)
        c.drawCentredString(M + 14, y - 12.5, str(i))
        texto(c, M + 42, y - 4, [t] + d, tam=11, sep=15, negrita_primera=True)
        y -= 30 + 15 * len(d) + 12
    col(c, MENTA)
    c.roundRect(M, y - 70, W - 2 * M, 70, 10, stroke=0, fill=1)
    texto(c, M + 18, y - 24, nota, tam=10.5, sep=15, negrita_primera=True)


# ---------- Debt payoff planner ----------

def pdf_deudas(ruta):
    c = canvas.Canvas(str(ruta), pagesize=letter)
    c.setTitle("Debt Payoff Planner – Kit Práctico")
    portada(c, ["Debt Payoff", "Planner"], ["Pick snowball or avalanche, then color", "your way down to zero."],
            ["Debt list with balances, rates and minimums", "Snowball vs. avalanche order worksheet",
             "Payoff tracker for each debt (8 debts)", "Debt-free countdown coloring chart",
             "Monthly payment checklist for 12 months", "Extra money log and milestone rewards"])
    c.showPage()
    como_usar(c, [
        ("List every debt", ["Write each balance, interest rate (APR) and minimum payment on the Debt List."]),
        ("Choose your order", ["Snowball: smallest balance first, for quick wins.",
                               "Avalanche: highest APR first, to pay the least interest."]),
        ("Pay minimums on all, extra on one", ["Every extra dollar goes to the debt at the top of your order."]),
        ("Log each payment", ["Use one payoff tracker per debt and check off each month."]),
        ("Roll it over", ["When a debt hits zero, add its payment to the next one on the list."]),
    ], ["Tip", "Color one box of the countdown chart for every $____ you pay off. Seeing it fill up keeps you going."], 2)
    c.showPage()
    y = pagina(c, "Debt List", "Everything you owe, on one page.", 3)
    campo(c, M, y, "Date", 200)
    y = tabla(c, M, y - 18, [150, 82, 62, 82, 72, 80],
              ["Creditor", "Balance", "APR", "Minimum", "Due day", "Order"], 16, alto=24)
    col(c, MENTA)
    c.roundRect(M, y - 44, W - 2 * M, 34, 8, stroke=0, fill=1)
    col(c, OSCURO)
    c.setFont("Helvetica-Bold", 10)
    c.drawString(M + 14, y - 31, "TOTAL DEBT  $____________          TOTAL MINIMUMS  $__________ / month")
    c.showPage()
    y = pagina(c, "Snowball or Avalanche?", "Write your debts in each order, then circle the plan you will follow.", 4)
    for i, (t, s) in enumerate([("SNOWBALL", "Smallest balance first"), ("AVALANCHE", "Highest APR first")]):
        x = M + i * ((W - 2 * M) / 2 + 6)
        ancho = (W - 2 * M) / 2 - 6
        col(c, VERDE if i == 0 else OSCURO)
        c.roundRect(x, y - 44, ancho, 44, 8, stroke=0, fill=1)
        col(c, "#ffffff")
        c.setFont("Helvetica-Bold", 13)
        c.drawString(x + 14, y - 22, t)
        c.setFont("Helvetica", 9.5)
        c.drawString(x + 14, y - 36, s)
        tabla(c, x, y - 56, [26, ancho - 26 - 70, 70], ["#", "Debt", "Balance/APR"], 10, alto=26)
    y -= 56 + 26 * 11 + 30
    campo(c, M, y, "Extra I can pay each month  $", 300)
    campo(c, M + 320, y, "Target debt-free date", W - 2 * M - 320)
    y -= 34
    campo(c, M, y, "Why I want to be debt free", W - 2 * M)
    renglones(c, M, y - 4, W - 2 * M, 3)
    c.showPage()
    n = 5
    for hoja in range(4):
        y = pagina(c, "Payoff Tracker", "One tracker per debt. Two debts per page.", n)
        for k in range(2):
            campo(c, M, y, "Debt", 200)
            campo(c, M + 214, y, "Starting balance $", 160)
            campo(c, M + 388, y, "APR", W - 2 * M - 388)
            y -= 22
            campo(c, M, y, "Minimum $", 200)
            campo(c, M + 214, y, "Goal date", W - 2 * M - 214)
            y = tabla(c, M, y - 10, [90, 110, 110, 110, W - 2 * M - 420],
                      ["Date", "Payment", "Interest", "New balance", "Paid"], 10) - 30
        n += 1
        c.showPage()
    y = pagina(c, "Debt-Free Countdown", "Each box = $________. Color one box for every payment of that amount.", n)
    campo(c, M, y, "Total to pay off $", 230)
    campo(c, M + 250, y, "Start date", 140)
    campo(c, M + 404, y, "Done!", W - 2 * M - 404)
    lado = (W - 2 * M - 9 * 6) / 10
    casillas(c, M, y - 20, 10, 10, lado, [str(100 - i) for i in range(100)], gap=6)
    n += 1
    c.showPage()
    y = pagina(c, "Monthly Payment Checklist", "Write your debts on top and check each month once paid.", n)
    anchos = [90] + [(W - 2 * M - 90) / 6] * 6
    y2 = tabla(c, M, y, anchos, ["Month", "Debt 1", "Debt 2", "Debt 3", "Debt 4", "Debt 5", "Debt 6"], 12, alto=26)
    col(c, GRIS)
    c.setFont("Helvetica", 9.5)
    for i, mes in enumerate(MESES):
        yy = y - 26 * (i + 2) + 9
        c.drawString(M + 6, yy, mes)
        for k in range(6):
            check(c, M + 90 + k * anchos[1] + anchos[1] / 2 - 5, yy - 2, 10)
    n += 1
    c.showPage()
    y = pagina(c, "Extra Money Log", "Side income, refunds, bonuses: write where every extra dollar went.", n)
    y = tabla(c, M, y, [80, 190, 90, W - 2 * M - 360], ["Date", "Source", "Amount", "Applied to"], 18, alto=24)
    col(c, MENTA)
    c.roundRect(M, y - 44, W - 2 * M, 34, 8, stroke=0, fill=1)
    col(c, OSCURO)
    c.setFont("Helvetica-Bold", 10)
    c.drawString(M + 14, y - 31, "TOTAL EXTRA PAID  $____________")
    n += 1
    c.showPage()
    y = pagina(c, "Milestones & Rewards", "Small, cheap rewards that keep you motivated.", n)
    y = tabla(c, M, y, [200, 110, W - 2 * M - 310 - 60, 60],
              ["Milestone", "Date", "Reward", "Done"], 12, alto=30)
    y -= 30
    campo(c, M, y, "Notes", W - 2 * M)
    renglones(c, M, y - 4, W - 2 * M, 6)
    c.showPage()
    c.save()


# ---------- Monthly budget planner ----------

def pdf_presupuesto(ruta):
    c = canvas.Canvas(str(ruta), pagesize=letter)
    c.setTitle("Monthly Budget Planner – Kit Práctico")
    portada(c, ["Monthly Budget", "Planner"], ["Give every dollar a job, one month", "at a time. Undated, use it any year."],
            ["Year at a glance: income, spending, savings", "12 monthly budget pages, January to December",
             "Expense tracker and bill payment tracker", "Sinking funds and savings goal trackers",
             "Subscription list and net worth tracker", "Month-end review page"])
    c.showPage()
    como_usar(c, [
        ("Start with your income", ["Write what you expect to earn this month after taxes."]),
        ("List fixed bills", ["Rent, utilities, phone, insurance: things that cost the same each month."]),
        ("Plan variable spending", ["Groceries, gas, eating out. Be honest with past months."]),
        ("Pay yourself", ["Savings and extra debt payments go in the plan, not in what is left over."]),
        ("Track and compare", ["Log spending as you go and fill the Actual column at month end."]),
    ], ["Goal", "Income minus everything you planned should equal zero. Then every dollar has a job."], 2)
    c.showPage()
    y = pagina(c, "Year at a Glance", "Fill one row at the end of each month.", 3)
    y = tabla(c, M, y, [96, 104, 104, 104, W - 2 * M - 408], ["Month", "Income", "Spent", "Saved", "Notes"], 12, alto=28)
    col(c, GRIS)
    c.setFont("Helvetica", 9.5)
    for i, mes in enumerate(MESES):
        c.drawString(M + 6, H - 102 - 24 - 28 * (i + 2) + 10, mes)
    col(c, MENTA)
    c.roundRect(M, y - 50, W - 2 * M, 38, 8, stroke=0, fill=1)
    col(c, OSCURO)
    c.setFont("Helvetica-Bold", 10)
    c.drawString(M + 14, y - 35, "YEAR TOTAL    INCOME $__________    SPENT $__________    SAVED $__________")
    y -= 84
    campo(c, M, y, "My money goals for this year", W - 2 * M)
    renglones(c, M, y - 4, W - 2 * M, 5)
    c.showPage()
    n = 4
    for mes in MESES:
        y = pagina(c, f"{mes} Budget", None, n)
        campo(c, M, y + 8, "Year", 110)
        campo(c, M + 130, y + 8, "Total income $", 200)
        campo(c, M + 350, y + 8, "Savings goal $", W - 2 * M - 350)
        mitad = (W - 2 * M - 14) / 2
        y0 = y - 14
        izq = tabla(c, M, y0, [mitad - 140, 70, 70], ["Income", "Planned", "Actual"], 4)
        izq = tabla(c, M, izq - 14, [mitad - 140, 70, 70], ["Fixed bills", "Planned", "Actual"], 10)
        der = tabla(c, M + mitad + 14, y0, [mitad - 140, 70, 70], ["Variable spending", "Planned", "Actual"], 9)
        der = tabla(c, M + mitad + 14, der - 14, [mitad - 140, 70, 70], ["Savings & debt", "Planned", "Actual"], 5)
        y = min(izq, der) - 18
        col(c, MENTA)
        c.roundRect(M, y - 64, W - 2 * M, 64, 10, stroke=0, fill=1)
        col(c, OSCURO)
        c.setFont("Helvetica-Bold", 10)
        c.drawString(M + 16, y - 24, "INCOME  $__________   −   PLANNED  $__________   =   $__________  (aim for 0)")
        c.drawString(M + 16, y - 46, "ACTUAL LEFT AT MONTH END  $__________")
        y -= 86
        campo(c, M, y, "Notes", W - 2 * M)
        renglones(c, M, y - 4, W - 2 * M, max(1, int((y - 50) / 22)))
        n += 1
        c.showPage()
    for titulo, sub, anchos, cab, filas, alto in [
        ("Expense Tracker", "Write every purchase. Print as many as you need.", [70, 220, 130, 0], ["Date", "Description", "Category", "Amount"], 24, 24),
        ("Bill Tracker", "Due day, amount and a check when paid.", [150, 60, 70, 0], ["Bill", "Due", "Amount", "Paid (Jan–Dec)"], 14, 32),
        ("Sinking Funds", "Save a little each month for big expenses you know are coming.", [160, 90, 90, 0], ["Fund", "Goal", "Monthly", "Saved so far"], 14, 30),
        ("Subscriptions", "Every app, membership and auto-payment you have.", [170, 90, 90, 0], ["Service", "Cost", "Renews", "Keep / cancel"], 16, 28),
    ]:
        anchos = anchos[:-1] + [W - 2 * M - sum(anchos[:-1])]
        y = pagina(c, titulo, sub, n)
        tabla(c, M, y, anchos, cab, filas, alto=alto)
        if titulo == "Bill Tracker":
            for f in range(filas):
                for k in range(12):
                    check(c, M + 285 + k * 18, y - alto * (f + 2) + 11, 10)
        n += 1
        c.showPage()
    y = pagina(c, "Savings Goal Tracker", "Each box = $________. Color one each time you save that amount.", n)
    campo(c, M, y, "Saving for", 250)
    campo(c, M + 270, y, "Goal $", W - 2 * M - 270)
    lado = (W - 2 * M - 9 * 6) / 10
    casillas(c, M, y - 20, 10, 10, lado, [str(i + 1) for i in range(100)], gap=6)
    n += 1
    c.showPage()
    y = pagina(c, "Net Worth Tracker", "What you own minus what you owe. Update it every few months.", n)
    y = tabla(c, M, y, [100, 130, 130, W - 2 * M - 360], ["Date", "Assets", "Debts", "Net worth"], 12, alto=30)
    n += 1
    c.showPage()
    y = pagina(c, "Month-End Review", "Ten minutes at the end of each month.", n)
    for p in ["What went well with money this month?", "Where did I overspend, and why?",
              "What will I do differently next month?", "One money win to celebrate:"]:
        campo(c, M, y, p, W - 2 * M)
        y = renglones(c, M, y - 4, W - 2 * M, 4) - 26
    c.showPage()
    c.save()


# ---------- Savings challenges ----------

def reto(c, titulo, sub, n, cols, filas, etiquetas, total, gap=5, rect=False):
    y = pagina(c, titulo, sub, n)
    campo(c, M, y, "Start date", 200)
    campo(c, M + 220, y, "Finished", W - 2 * M - 220 - 170)
    col(c, AMARILLO)
    c.roundRect(W - M - 150, y - 6, 150, 24, 12, stroke=0, fill=1)
    col(c, TINTA)
    c.setFont("Helvetica-Bold", 11)
    c.drawCentredString(W - M - 75, y + 2, f"TOTAL {total}")
    lado = min((W - 2 * M - (cols - 1) * gap) / cols, (y - 70 - (filas - 1) * gap) / filas)
    alto = lado
    if rect:
        lado, alto = (W - 2 * M - (cols - 1) * gap) / cols, (y - 70 - (filas - 1) * gap) / filas
    ancho_total = cols * lado + (cols - 1) * gap
    casillas(c, M + (W - 2 * M - ancho_total) / 2, y - 22, cols, filas, lado, etiquetas, gap=gap, alto=alto)


def pdf_ahorro(ruta):
    c = canvas.Canvas(str(ruta), pagesize=letter)
    c.setTitle("Savings Challenge Printables – Kit Práctico")
    portada(c, ["Savings", "Challenges"], ["Color a box every time you save.", "Watch the chart fill up."],
            ["52-week money challenge ($1,378)", "100-envelope challenge ($5,050)",
             "$1,000, $5,000 and $10,000 savings trackers", "Emergency fund tracker",
             "Blank chart for any goal and any amount"])
    c.showPage()
    como_usar(c, [
        ("Pick one challenge", ["Choose the one that fits your budget. You can always start another later."]),
        ("Print and hang it", ["Put it somewhere you see every day: the fridge, a mirror, your desk."]),
        ("Save, then color", ["Move the money to savings first, then color the box. Never the other way around."]),
        ("Any order works", ["Tight week? Pick a small box. Good week? Take a big one."]),
        ("Keep the money apart", ["A separate savings account makes it harder to spend by accident."]),
    ], ["Example", "The 52-week challenge starts at $1 and grows by $1 a week: $1,378 by week 52."], 2)
    c.showPage()
    reto(c, "52-Week Money Challenge", "Week 1 = $1, week 2 = $2 ... week 52 = $52.", 3, 4, 13,
         [f"Week {i}  ·  ${i}" for i in range(1, 53)], "$1,378", gap=6, rect=True)
    c.showPage()
    reto(c, "100-Envelope Challenge", "Number 100 envelopes. Draw one, save that amount, color the box.", 4, 10, 10,
         [f"${i}" for i in range(1, 101)], "$5,050")
    c.showPage()
    reto(c, "$1,000 Savings Tracker", "Each box = $10.", 5, 10, 10, ["$10"] * 100, "$1,000")
    c.showPage()
    reto(c, "$5,000 Savings Tracker", "Each box = $50.", 6, 10, 10, ["$50"] * 100, "$5,000")
    c.showPage()
    reto(c, "$10,000 Savings Tracker", "Each box = $100.", 7, 10, 10, ["$100"] * 100, "$10,000")
    c.showPage()
    reto(c, "Emergency Fund Tracker", "Aim for 3 to 6 months of basic expenses. Each box = $______.", 8, 10, 5,
         None, "$______")
    y = H - 450
    campo(c, M, y, "My basic monthly expenses $", 300)
    campo(c, M + 320, y, "x months =", W - 2 * M - 320)
    y -= 40
    campo(c, M, y, "Where the fund lives", W - 2 * M)
    renglones(c, M, y - 4, W - 2 * M, 5)
    c.showPage()
    reto(c, "My Savings Goal", "Write your goal and the value of each box.", 9, 10, 10, None, "$______")
    c.showPage()
    c.save()


PRINTABLES = [
    {"slug": "debt-payoff-planner", "precio": 5, "archivo": "debt-payoff-planner.pdf", "pdf": pdf_deudas,
     "nombre": "Debt Payoff Planner", "corto": "Debt payoff",
     "gancho": "Too many debts and no idea which one to pay first?",
     "h1": "Debt Payoff Planner printable: snowball or avalanche",
     "lead": "List every debt on one page, pick the snowball or avalanche order, and color a box each time you pay. Payoff trackers for 8 debts and a 12-month payment checklist.",
     "desc": "Printable debt payoff planner PDF: debt list, snowball vs avalanche worksheet, payoff tracker for 8 debts, debt-free countdown coloring chart and monthly checklist. $5, instant download.",
     "vistas": [3, 5, 9],
     "trae": [("All your debts on one page", "Creditor, balance, APR, minimum and due day for up to 16 debts, with totals."),
              ("Payoff tracker for each debt", "Date, payment, interest and new balance, two debts per page, 8 in total."),
              ("A countdown you color in", "100 boxes from 100 to 1. Each one is a payment you already made.")],
     "pin": ["Debt payoff planner you color as you pay", "Snowball or avalanche: pay off debt with a printable plan"]},
    {"slug": "monthly-budget-planner", "precio": 6, "archivo": "monthly-budget-planner.pdf", "pdf": pdf_presupuesto,
     "nombre": "Monthly Budget Planner", "corto": "Budget planner",
     "gancho": "Paycheck gone and not sure where it went?",
     "h1": "Monthly Budget Planner printable, January to December",
     "lead": "Plan each month on paper: income, bills, spending and savings side by side, planned vs. actual. 12 monthly pages, a year overview and 7 trackers, undated so it works for any year.",
     "desc": "Printable monthly budget planner PDF: 12 monthly budget pages, year at a glance, expense and bill trackers, sinking funds, subscriptions, savings goal and net worth. $6, instant download.",
     "vistas": [4, 16, 3],
     "trae": [("A budget page for every month", "Income, fixed bills, variable spending and savings, planned against actual."),
              ("Bills and spending trackers", "An expense log, a bill tracker with 12 monthly check boxes and a subscription list."),
              ("The whole year on one page", "Income, spending and savings for each month, plus a net worth tracker.")],
     "pin": ["Monthly budget planner printable: 12 months on paper", "Where did your paycheck go? A printable budget for every month"]},
    {"slug": "savings-challenge-printables", "precio": 4, "archivo": "savings-challenge-printables.pdf", "pdf": pdf_ahorro,
     "nombre": "Savings Challenge Printables", "corto": "Savings challenges",
     "gancho": "Want to save $1,000 without thinking about it every day?",
     "h1": "Savings Challenge printables: 52-week, 100-envelope and more",
     "lead": "Seven color-in charts: the 52-week challenge, the 100-envelope challenge, $1,000, $5,000 and $10,000 trackers, an emergency fund chart and a blank chart for any goal.",
     "desc": "Printable savings challenge charts PDF: 52-week money challenge, 100-envelope challenge, $1,000, $5,000 and $10,000 savings trackers, emergency fund and blank goal chart. $4, instant download.",
     "vistas": [3, 4, 5],
     "trae": [("52-week money challenge", "Start at $1 and add $1 each week. By week 52 you have $1,378."),
              ("100-envelope challenge", "Draw a number from 1 to 100, save that amount and color the box: $5,050 in total."),
              ("Trackers for $1,000 to $10,000", "100 boxes each, plus an emergency fund chart and a blank one for your own goal.")],
     "pin": ["52-week money challenge and 100-envelope challenge printables", "Save $1,000 to $10,000 with color-in savings charts"]},
]
BUNDLE = {"slug": "budget-printables-bundle", "precio": 10, "nombre": "Budget Printables Bundle"}


def suma():
    return sum(p["precio"] for p in PRINTABLES)


# ---------- HTML ----------

def e(t):
    return html.escape(t, quote=True)


FLECHA = '<svg class="m-arrow" viewBox="0 0 12 12" aria-hidden="true"><path class="m-arrow__stem" d="M1 6h8"/><path class="m-arrow__head" d="M4.5 2.5 8 6l-3.5 3.5"/></svg>'
OK = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3 8.5l3 3 7-7" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>'


def cabeza(titulo, desc, url, pre, imagen, indexar=True):
    return f"""<!doctype html>
<html lang="en" data-type="software" data-ground="sand" data-radius="round" data-buttons="pill" data-motion>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(titulo)}</title>
<meta name="description" content="{e(desc)}">
{'' if indexar else '<meta name="robots" content="noindex">'}
<meta property="og:type" content="website">
<meta property="og:title" content="{e(titulo)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{imagen}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{pre}favicon.svg" type="image/svg+xml">
<meta name="theme-color" content="#fff8ef">
<link rel="canonical" href="{url}">
<meta name="site-kind" content="software">
<meta name="page-type" content="software">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{pre}assets/system.css">
<link rel="stylesheet" href="{pre}assets/ui/cards.css">
<link rel="stylesheet" href="{pre}assets/motion/motion.css">
<link rel="stylesheet" href="{pre}assets/layout/layout.css">
<style>
:root {{
  --p-bg: #fff8ef; --p-surface: #ffefd9; --p-ink: #1c1917; --p-muted: #6b5e55;
  --p-accent: #0e7c55; --p-accent-ink: #ffffff; --p-action: #0e7c55; --p-action-ink: #ffffff;
  --p-inv-bg: #12382b; --p-inv-surface: #194a39; --p-inv-ink: #fff8ef; --p-inv-muted: #c9d8cf;
  --p-inv-accent: #ffc93c; --p-inv-accent-ink: #1c1917; --p-inv-action: #ffc93c; --p-inv-action-ink: #1c1917;
  --font-display: "Plus Jakarta Sans", system-ui, sans-serif;
  --font-text: "Plus Jakarta Sans", system-ui, sans-serif;
  --display-weight: 800; --display-tracking: -0.02em; --display-tracking-xl: -0.03em; --ly-scale: 0.98;
  --amarillo: #ffc93c; --menta: #d4f3e3;
}}
</style>
<link rel="stylesheet" href="{pre}assets/tienda.css">
<script>document.documentElement.classList.add('m-enter');setTimeout(()=>document.documentElement.classList.add('m-enter-done'),700)</script>
</head>
<body>
<header class="nav nav--centre">
  <div class="wrap nav__bar">
    <a class="skip-link" href="#top">Skip to content</a>
    <a class="nav__logo" href="{pre}en/"><span class="mark" data-mark="stack" aria-hidden="true"></span>Kit Práctico</a>
    <nav class="nav__links" aria-label="Main">
      {''.join(f'<div class="nav__item"><a class="nav__link" href="{pre}en/{p["slug"]}/">{e(p["corto"])}</a></div>' for p in PRINTABLES)}
      <div class="nav__item"><a class="nav__link" href="{pre}en/{BUNDLE['slug']}/">Bundle</a></div>
    </nav>
    <div class="nav__actions"><a class="btn btn--primary" href="{pre}en/{BUNDLE['slug']}/">All 3 for ${BUNDLE['precio']}</a></div>
  </div>
</header>
<main id="top">
"""


def pie(pre, cierre_h, cierre_p, boton_txt, boton_url):
    return f"""</main>
<footer class="footer closing footer--statement g2" aria-labelledby="close-h">
  <div class="wrap">
    <div class="closing__cta close--type">
      <div class="section-head"><h2 id="close-h">{e(cierre_h)}</h2><p>{e(cierre_p)}</p></div>
      <a class="btn btn--primary btn--xl btn--wide" href="{boton_url}">{e(boton_txt)}{FLECHA}</a>
    </div>
    <div class="closing__links">
      <div class="grid">
        <div class="span-4 stack-4">
          <a class="nav__logo" href="{pre}en/"><span class="mark" data-mark="stack" aria-hidden="true"></span>Kit Práctico</a>
          <p class="footer__lede">Printable money planners you fill in by hand. One-time payment with PayPal, instant PDF download.</p>
        </div>
        <div class="span-4 footer__col"><h3>Printables</h3><ul>
          {''.join(f'<li><a href="{pre}en/{p["slug"]}/">{e(p["nombre"])}</a></li>' for p in PRINTABLES)}
          <li><a href="{pre}en/{BUNDLE['slug']}/">{e(BUNDLE['nombre'])}</a></li></ul></div>
        <div class="span-4 footer__col"><h3>En español</h3><ul>
          <li><a href="{pre}">Plantillas de Excel para Colombia</a></li></ul></div>
      </div>
    </div>
  </div>
</footer>
<script type="module" src="{pre}assets/system.js"></script>
<script type="module" src="{pre}assets/motion/motion.js"></script>
<script type="module" src="{pre}assets/layout/layout.js"></script>
</body>
</html>
"""


def confianza():
    return ('<ul class="confianza">' + "".join(f"<li>{OK}{t}</li>" for t in
            ["One-time payment, no subscription", "Instant PDF download", "Print at home as many times as you need"]) + "</ul>")


def pila(imgs, alt):
    a, b = imgs[0], imgs[1]
    return (f'<div class="pdf-pila" role="img" aria-label="{e(alt)}">'
            f'<img src="{b}" alt="" width="850" height="1100" class="pdf-pila__atras" loading="eager">'
            f'<img src="{a}" alt="" width="850" height="1100" class="pdf-pila__frente" loading="eager"></div>')


def faq(items):
    cuerpo = "".join(f'<div class="faq__item"><h3>{e(q)}</h3><p>{e(r)}</p></div>' for q, r in items)
    ld = {"@context": "https://schema.org", "@type": "FAQPage",
          "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": r}} for q, r in items]}
    return cuerpo, f'<script type="application/ld+json">{json.dumps(ld)}</script>'


def producto_ld(nombre, desc, url, imagen, precio):
    ld = {"@context": "https://schema.org", "@type": "Product", "name": nombre, "description": desc, "image": imagen,
          "brand": {"@type": "Brand", "name": "Kit Práctico"},
          "offers": {"@type": "Offer", "price": f"{precio:.2f}", "priceCurrency": "USD", "url": url,
                     "availability": "https://schema.org/InStock"}}
    return f'<script type="application/ld+json">{json.dumps(ld)}</script>'


PREGUNTAS = [
    ("How do I get the file?", "Pay with PayPal, come back to this page and tap “I paid: go to download”. The PDF downloads right away. No account and no waiting for an email."),
    ("Is this a physical product?", "No. It is a digital PDF. Nothing is shipped: you print it at home or at a print shop."),
    ("What paper size is it?", "US Letter (8.5 × 11 in). On A4 paper, choose “fit to page” in the print window."),
    ("Can I fill it in on a tablet?", "Yes. Open the PDF in an app like GoodNotes, Notability or Adobe Acrobat and write on it with a stylus."),
    ("Do I pay every month?", "No. It is a one-time payment and the file is yours to print as often as you like for personal use."),
    ("Is this financial advice?", "No. It is a paper tool to organize your own numbers. It does not replace a financial professional."),
]


def pagina_producto(p, pre="../../"):
    slug, precio = p["slug"], p["precio"]
    url = f"{BASE}en/{slug}/"
    imgs = [f"p{n}.png" for n in p["vistas"]]
    paypal = PAYPAL.format(precio)
    titulo = f"{p['nombre']} Printable PDF – ${precio} instant download"
    cuerpo_faq, ld_faq = faq(PREGUNTAS)
    otros = [o for o in PRINTABLES if o["slug"] != slug]
    d = cabeza(titulo, p["desc"], url, pre, f"{BASE}pines/en-{slug}-1.png")
    d += f"""  <section class="hero hero--split" data-enter aria-labelledby="hero-h">
    <div class="wrap">
      <div class="hero-text grid hero-split">
        <div class="hero-copy span-5">
          <p class="sello">{e(p['gancho'])}</p>
          <h1 id="hero-h">{e(p['h1'])}</h1>
          <p class="t-lead">{e(p['lead'])}</p>
          <div class="btn-row">
            <a class="btn btn--primary" href="{paypal}">Buy for ${precio} with PayPal{FLECHA}</a>
            <a class="btn btn--secondary" href="download/">I paid: go to download</a>
          </div>
          {confianza()}
          <dl class="hero-facts">
            <div><dt>Price</dt><dd>${precio}</dd></div>
            <div><dt>File</dt><dd>PDF, {p['paginas']} pages</dd></div>
            <div><dt>Size</dt><dd>US Letter</dd></div>
          </dl>
        </div>
        <div class="hero-visual span-7 start-6">{pila(imgs, f"Pages of the {p['nombre']}")}</div>
      </div>
    </div>
  </section>

  <section class="section libre" id="inside" aria-labelledby="inside-h">
    <div class="wrap">
      <div class="section-head"><h2 id="inside-h">What's inside the PDF. <span class="muted">{p['paginas']} pages, ready to print.</span></h2></div>
      <div class="grid">
        {''.join(f'''<article class="card card--row card--open span-4">
          <h3>{e(t)}</h3>
          <p>{e(x)}</p>
          <div class="panel pdf-hoja"><img src="{img}" alt="{e(t)}: a page of the {e(p['nombre'])}" width="850" height="1100" loading="lazy"></div>
        </article>''' for (t, x), img in zip(p['trae'], imgs))}
      </div>
    </div>
  </section>

  <section class="section libre ground-surface" id="buy" aria-labelledby="buy-h">
    <div class="wrap">
      <div class="section-head"><h2 id="buy-h">Get it in 3 steps. <span class="muted">About two minutes.</span></h2></div>
      <div class="grid">
        <article class="card card--row span-4"><span class="step-num">1</span><h3>Pay with PayPal</h3><p>The button opens PayPal with ${precio} filled in. Card or PayPal balance both work.</p></article>
        <article class="card card--row span-4"><span class="step-num">2</span><h3>Open the download page</h3><p>Come back here and tap “I paid”. The PDF downloads right away.</p></article>
        <article class="card card--row span-4"><span class="step-num">3</span><h3>Print and start</h3><p>Print the pages you need, as many times as you want, at home or at a print shop.</p></article>
      </div>
    </div>
  </section>

  <section class="section banda-pack" id="bundle" aria-labelledby="bundle-h">
    <div class="wrap">
      <div class="banda-pack__caja">
        <div>
          <p class="sello">Bundle offer</p>
          <h2 id="bundle-h">Get all 3 printables for ${BUNDLE['precio']}</h2>
          <p>Budget, debt payoff and savings challenges: separately they cost <s>${suma()}</s>. With the bundle you save <b>${suma() - BUNDLE['precio']}</b>.</p>
        </div>
        <a class="btn btn--primary btn--xl" href="{pre}en/{BUNDLE['slug']}/">See the bundle{FLECHA}</a>
      </div>
    </div>
  </section>

  <section class="section libre" id="faq" aria-labelledby="faq-h">
    <div class="wrap">
      <div class="section-head"><h2 id="faq-h">Questions about this printable</h2></div>
      <div class="grid grid--top">
        <div class="faq span-7">{cuerpo_faq}</div>
        <div class="span-5 start-8 stack-4 otros">
          <p class="t-label muted">Other printables</p>
          {''.join(f'<a class="card otros__item" href="{pre}en/{o["slug"]}/"><span class="t-card">{e(o["nombre"])}</span><span class="muted">${o["precio"]}</span></a>' for o in otros)}
        </div>
      </div>
    </div>
  </section>
{ld_faq}
{producto_ld(p['nombre'] + ' (printable PDF)', p['desc'], url, f"{BASE}pines/en-{slug}-1.png", precio)}
"""
    d += pie(pre, f"{p['nombre']} for ${precio}", "One-time payment with PayPal and instant PDF download.",
             f"Buy for ${precio} with PayPal", paypal)
    (EN / slug / "index.html").write_text(d, encoding="utf-8")


def pagina_descarga(slug, nombre, archivos, pre="../../../"):
    url = f"{BASE}en/{slug}/download/"
    lista = "".join(f'<li><a class="btn btn--primary" href="{h}" download>Download {e(n)} (PDF){FLECHA}</a></li>' for n, h in archivos)
    d = cabeza(f"Download: {nombre}", f"Download page for {nombre}.", url, pre, f"{BASE}share.jpg", indexar=False)
    d += f"""  <section class="section libre" aria-labelledby="dl-h">
    <div class="wrap">
      <div class="section-head"><h2 id="dl-h">Thank you. Here is your {e(nombre)}.</h2>
      <p class="t-lead">Tap the button to save the PDF. Keep it on your phone or computer and print it whenever you need.</p></div>
      <ul class="descargas stack-4">{lista}</ul>
      <p class="muted">Haven't paid yet? <a href="../">Go back to the product page</a>.</p>
    </div>
  </section>
"""
    d += pie(pre, "Want the other printables too?", f"All 3 for ${BUNDLE['precio']}, one-time payment.",
             "See the bundle", f"{pre}en/{BUNDLE['slug']}/")
    (EN / slug / "download").mkdir(parents=True, exist_ok=True)
    (EN / slug / "download" / "index.html").write_text(d, encoding="utf-8")


def pagina_bundle(pre="../../"):
    slug, precio = BUNDLE["slug"], BUNDLE["precio"]
    url = f"{BASE}en/{slug}/"
    paypal = PAYPAL.format(precio)
    desc = (f"All 3 printable money planners in one bundle: monthly budget planner, debt payoff planner and savings challenges. "
            f"${precio} instead of ${suma()}, instant PDF download.")
    cuerpo_faq, ld_faq = faq(PREGUNTAS)
    total_pag = sum(p["paginas"] for p in PRINTABLES)
    d = cabeza(f"Budget Printables Bundle: budget, debt payoff and savings – ${precio}", desc, url, pre, f"{BASE}pines/en-{slug}-1.png")
    d += f"""  <section class="hero hero--split" data-enter aria-labelledby="hero-h">
    <div class="wrap">
      <div class="hero-text grid hero-split">
        <div class="hero-copy span-5">
          <p class="sello">You save ${suma() - precio}</p>
          <h1 id="hero-h">Budget printables bundle: plan, pay off debt and save</h1>
          <p class="t-lead">The monthly budget planner, the debt payoff planner and the savings challenges in one download: {total_pag} printable pages for the whole year.</p>
          <p class="precio-ancla">Separately <s>${suma()}</s> <b>${precio}</b></p>
          <div class="btn-row">
            <a class="btn btn--primary" href="{paypal}">Buy all 3 for ${precio} with PayPal{FLECHA}</a>
            <a class="btn btn--secondary" href="download/">I paid: go to download</a>
          </div>
          {confianza()}
        </div>
        <div class="hero-visual span-7 start-6">{pila(['../' + PRINTABLES[1]['slug'] + '/p4.png', '../' + PRINTABLES[0]['slug'] + '/p3.png'], 'Pages of the three printables')}</div>
      </div>
    </div>
  </section>

  <section class="section libre" id="inside" aria-labelledby="inside-h">
    <div class="wrap">
      <div class="section-head"><h2 id="inside-h">Three planners in one download. <span class="muted">Print only the pages you need.</span></h2></div>
      <div class="grid">
        {''.join(f'''<a class="card card--row card--open span-4" href="../{p['slug']}/">
          <h3>{e(p['nombre'])}</h3>
          <p>{e(p['lead'])}</p>
          <div class="panel pdf-hoja"><img src="../{p['slug']}/p{p['vistas'][0]}.png" alt="A page of the {e(p['nombre'])}" width="850" height="1100" loading="lazy"></div>
          <p class="muted">Separately ${p['precio']}</p>
        </a>''' for p in PRINTABLES)}
      </div>
    </div>
  </section>

  <section class="section libre" id="faq" aria-labelledby="faq-h">
    <div class="wrap">
      <div class="section-head"><h2 id="faq-h">Questions about the bundle</h2></div>
      <div class="grid grid--top"><div class="faq span-7">{cuerpo_faq}</div></div>
    </div>
  </section>
{ld_faq}
{producto_ld(BUNDLE['nombre'] + ' (printable PDF)', desc, url, f"{BASE}pines/en-{slug}-1.png", precio)}
"""
    d += pie(pre, f"All 3 printables for ${precio}", f"Instead of ${suma()}. One-time payment with PayPal.",
             f"Buy all 3 for ${precio} with PayPal", paypal)
    (EN / slug).mkdir(parents=True, exist_ok=True)
    (EN / slug / "index.html").write_text(d, encoding="utf-8")
    pagina_descarga(slug, BUNDLE["nombre"],
                    [(p["nombre"], f"../../{p['slug']}/download/{p['archivo']}") for p in PRINTABLES])


def pagina_tienda(pre="../"):
    url = f"{BASE}en/"
    desc = (f"Printable money planners for the US: monthly budget, debt payoff and savings challenges. "
            f"PDF from ${min(p['precio'] for p in PRINTABLES)}, one-time payment, instant download.")
    d = cabeza("Printable budget, debt payoff and savings planners (PDF) – Kit Práctico", desc, url, pre,
               f"{BASE}pines/en-{BUNDLE['slug']}-1.png")
    d += f"""  <section class="hero hero--split" data-enter aria-labelledby="hero-h">
    <div class="wrap">
      <div class="hero-text grid hero-split">
        <div class="hero-copy span-5">
          <p class="sello">Money planners on paper</p>
          <h1 id="hero-h">Printable budget, debt and savings planners</h1>
          <p class="t-lead">Simple PDF pages you print and fill in by hand: a budget for every month, a plan to pay off debt and charts you color as you save.</p>
          <div class="btn-row">
            <a class="btn btn--primary" href="#printables">See the printables{FLECHA}</a>
            <a class="btn btn--secondary" href="{BUNDLE['slug']}/">All 3 for ${BUNDLE['precio']}</a>
          </div>
          {confianza()}
        </div>
        <div class="hero-visual span-7 start-6">{pila([PRINTABLES[2]['slug'] + '/p3.png', PRINTABLES[1]['slug'] + '/p4.png'], 'Pages of the printables')}</div>
      </div>
    </div>
  </section>

  <section class="section libre" id="printables" aria-labelledby="pr-h">
    <div class="wrap">
      <div class="section-head"><h2 id="pr-h">Pick your printable. <span class="muted">Or take all 3 for ${BUNDLE['precio']}.</span></h2></div>
      <div class="grid">
        {''.join(f'''<a class="card card--row card--open span-4" href="{p['slug']}/">
          <p class="sello">{e(p['gancho'])}</p>
          <h3>{e(p['nombre'])}</h3>
          <div class="panel pdf-hoja"><img src="{p['slug']}/p{p['vistas'][0]}.png" alt="A page of the {e(p['nombre'])}" width="850" height="1100" loading="lazy"></div>
          <p><b>${p['precio']}</b> <span class="muted">· PDF, {p['paginas']} pages</span></p>
        </a>''' for p in PRINTABLES)}
      </div>
    </div>
  </section>
"""
    d += pie(pre, f"All 3 printables for ${BUNDLE['precio']}", f"Instead of ${suma()}. One-time payment with PayPal.",
             "See the bundle", f"{BUNDLE['slug']}/")
    EN.mkdir(exist_ok=True)
    (EN / "index.html").write_text(d, encoding="utf-8")


# ---------- vistas previas y pines ----------

def vistas(p):
    pdf = pdfium.PdfDocument(str(EN / p["slug"] / "download" / p["archivo"]))
    p["paginas"] = len(pdf)
    for n in set(p["vistas"]) | {1}:
        img = pdf[n - 1].render(scale=850 / W).to_pil().convert("RGB")
        img.save(EN / p["slug"] / f"p{n}.png", optimize=True)


def fuente(tam, negrita=False):
    for n in (["segoeuib.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf"] if negrita else ["segoeui.ttf", "arial.ttf", "DejaVuSans.ttf"]):
        for c in ["C:/Windows/Fonts", "/usr/share/fonts/truetype/dejavu", ""]:
            try:
                return ImageFont.truetype(str(pathlib.Path(c) / n) if c else n, tam)
            except OSError:
                continue
    return ImageFont.load_default()


def partir(d, t, f, ancho):
    lineas, actual = [], ""
    for palabra in t.split():
        prueba = (actual + " " + palabra).strip()
        if d.textlength(prueba, font=f) <= ancho:
            actual = prueba
        else:
            lineas.append(actual)
            actual = palabra
    return lineas + [actual]


def hoja_con_sombra(lienzo, img, x, y, ancho):
    img = img.resize((ancho, int(ancho * img.height / img.width)), Image.LANCZOS)
    sombra = Image.new("RGBA", (img.width + 60, img.height + 60), (0, 0, 0, 0))
    ImageDraw.Draw(sombra).rounded_rectangle((30, 36, img.width + 30, img.height + 36), 14, fill=(60, 40, 20, 70))
    sombra = sombra.filter(ImageFilter.GaussianBlur(14))
    lienzo.alpha_composite(sombra, (x - 30, y - 30))
    marco = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(marco).rounded_rectangle((0, 0, img.width - 1, img.height - 1), 10, fill=(255, 255, 255, 255))
    lienzo.paste(img.convert("RGBA"), (x, y), marco)


def pin(ruta, titulo, etiqueta, precio_txt, pagina_a, pagina_b):
    lienzo = Image.new("RGBA", (1000, 1500), CREMA)
    d = ImageDraw.Draw(lienzo)
    f_et = fuente(30, True)
    ancho_et = d.textlength(etiqueta, font=f_et) + 56
    d.rounded_rectangle((60, 60, 60 + ancho_et, 116), 28, fill=AMARILLO)
    d.text((88, 70), etiqueta, font=f_et, fill=TINTA)
    f_t = fuente(70, True)
    y = 150
    for l in partir(d, titulo, f_t, 880)[:4]:
        d.text((60, y), l, font=f_t, fill=TINTA)
        y += 84
    ancho = 620
    alto = int(ancho * pagina_a.height / pagina_a.width) + 60
    y = y + max(20, (1345 - y - alto) // 2)
    hoja_con_sombra(lienzo, pagina_b, 320, y + 60, ancho)
    hoja_con_sombra(lienzo, pagina_a, 60, y, ancho)
    d = ImageDraw.Draw(lienzo)
    d.rectangle((0, 1370, 1000, 1500), fill=OSCURO)
    d.text((60, 1405), precio_txt, font=fuente(46, True), fill=AMARILLO)
    d.text((940, 1412), "Kit Práctico", font=fuente(36, True), fill=CREMA, anchor="ra")
    lienzo.convert("RGB").save(ruta, optimize=True)


def pines():
    (RAIZ / "pines").mkdir(exist_ok=True)
    items = []
    for p in PRINTABLES:
        a = Image.open(EN / p["slug"] / f"p{p['vistas'][0]}.png")
        for v, titulo in enumerate(p["pin"], 1):
            nombre = f"en-{p['slug']}-{v}.png"
            ruta = RAIZ / "pines" / nombre
            if not ruta.exists():
                b = Image.open(EN / p["slug"] / f"p{p['vistas'][v]}.png")
                pin(ruta, titulo, "PRINTABLE PDF", f"${p['precio']} · instant download", a if v == 1 else b, b if v == 1 else a)
            items.append((titulo, f"{BASE}en/{p['slug']}/", p["desc"], nombre))
    nombre = f"en-{BUNDLE['slug']}-1.png"
    if not (RAIZ / "pines" / nombre).exists():
        pin(RAIZ / "pines" / nombre, "Budget, debt payoff and savings printables bundle", f"SAVE ${suma() - BUNDLE['precio']}",
            f"All 3 for ${BUNDLE['precio']}", Image.open(EN / PRINTABLES[1]["slug"] / "p4.png"),
            Image.open(EN / PRINTABLES[0]["slug"] / "p3.png"))
    items.append(("Budget printables bundle: monthly budget, debt payoff and savings challenges", f"{BASE}en/{BUNDLE['slug']}/",
                  f"Three printable money planners in one PDF download. ${BUNDLE['precio']} instead of ${suma()}.", nombre))

    # mismo calendario que pines.py: máximo PINES_POR_DIA pines nuevos al día entre los dos
    cal_archivo = pathlib.Path(__file__).parent / "pines-calendario.json"
    cal = json.loads(cal_archivo.read_text(encoding="utf-8")) if cal_archivo.exists() else {}
    hoy = datetime.now(timezone(timedelta(hours=-5))).date()
    por_dia = {}
    for dia in cal.values():
        por_dia[dia] = por_dia.get(dia, 0) + 1
    for *_, nombre in items:
        if nombre not in cal:
            dia = hoy
            while por_dia.get(dia.isoformat(), 0) >= PINES_POR_DIA:
                dia += timedelta(days=1)
            cal[nombre] = dia.isoformat()
            por_dia[dia.isoformat()] = por_dia.get(dia.isoformat(), 0) + 1
    cal_archivo.write_text(json.dumps(cal, ensure_ascii=False, indent=0, sort_keys=True) + "\n", encoding="utf-8")
    listos = sorted((it for it in items if cal[it[3]] <= hoy.isoformat()), key=lambda it: cal[it[3]])
    partes = []
    for i, (titulo, enlace, desc, nombre) in enumerate(listos):
        img = BASE + "pines/" + nombre
        fecha = format_datetime(datetime.fromisoformat(cal[nombre]).replace(hour=13, tzinfo=timezone.utc) + timedelta(minutes=i))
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
    feed = ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<rss version="2.0" xmlns:media="http://search.yahoo.com/mrss/">\n<channel>\n'
            "  <title>Kit Práctico printables</title>\n"
            f"  <link>{BASE}en/</link>\n"
            "  <description>Printable budget, debt payoff and savings planners.</description>\n"
            "  <language>en-us</language>\n" + "\n".join(partes) + "\n</channel>\n</rss>\n")
    (RAIZ / "feed-printables.xml").write_text(feed, encoding="utf-8")
    print(f"Pines: {len(items)} en total, {len(listos)} ya en feed-printables.xml")


def main():
    for p in PRINTABLES:
        (EN / p["slug"] / "download").mkdir(parents=True, exist_ok=True)
        p["pdf"](EN / p["slug"] / "download" / p["archivo"])
        vistas(p)
    for p in PRINTABLES:
        pagina_producto(p)
        pagina_descarga(p["slug"], p["nombre"], [(p["nombre"], p["archivo"])])
    pagina_bundle()
    pagina_tienda()
    pines()
    print("Listo: en/ con", len(PRINTABLES), "printables y el bundle")


if __name__ == "__main__":
    main()
