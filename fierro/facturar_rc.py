#!/usr/bin/env python3
"""Emite FG de RC en :7 (DISTRIBUIDORA) de corrido: cliente, PV 14, importe, descripción, cta cte, avisos, PDF.
Uso: python3 -I facturar_rc.py   (lista PEDIDOS abajo). Se frena ante cualquier ventana desconocida."""
import re, subprocess, sys, glob, os, shutil, time, ctypes

D = ":7"
DIR = os.path.dirname(os.path.abspath(__file__))
CU = [sys.executable, "-I", os.path.join(DIR, "cu.py"), "--display", D]
OUT = os.path.join(DIR, "facturas", "rc")

# (código cliente, nombre para el PDF, importe "304197,60", texto total, ejemplares, descuento)
PEDIDOS = [
    ("Gurv", "Gurvich", "186778,80", "186.778,80", 9, "40"),
]


def cu(*a):
    return subprocess.run(CU + [str(x) for x in a], capture_output=True, text=True).stdout


def ventanas():
    r = []
    for l in cu("ventanas").splitlines():
        m = re.match(r'(0x[0-9a-f]+) "([^"]*)".*?\s(\d+)x(\d+)\+(-?\d+)\+(-?\d+)\s', l)
        if m:
            r.append((m.group(1), m.group(2), *map(int, m.groups()[2:])))
    return r


def lower(wid):
    x = ctypes.CDLL("libX11.so.6")
    x.XOpenDisplay.restype = ctypes.c_void_p
    d = ctypes.c_void_p(x.XOpenDisplay(D.encode()))
    x.XLowerWindow(d, ctypes.c_ulong(int(wid, 16)))
    x.XFlush(d)


def parar(msg):
    print("PARADO:", msg)
    cu("shot", os.path.join(DIR, "capturas", "parado.png"))
    sys.exit(1)


def facturar(cod, nombre, imp, tot, ej, desc, armada=False):
    if armada:
        return emitir(cod, nombre, tot)
    cu("click", 331, 45); cu("esperar", 3)           # icono FG
    cu("type", cod); cu("key", "Tab"); cu("esperar", 2)
    cu("click", 1271, 116); cu("esperar", 1); cu("click", 1200, 236)   # PV 14
    cu("esperar", 1)
    cu("click", 1316, 156); cu("esperar", 1); cu("click", 1210, 192)   # Factura con leyenda
    cu("esperar", 1)
    cu("click", 165, 286); cu("key", "ctrl+a"); cu("type", imp); cu("key", "Tab")
    cu("click", 600, 450)
    cu("type", f"Ejemplares: {ej} - Descuento: {desc} % - Total: $ {tot}")
    cu("click", 155, 244); cu("esperar", 1); cu("click", 989, 287); cu("esperar", 2)
    dlg = [v for v in ventanas() if v[1] == "Pago en Cuenta Corriente" and v[2] == 198 and v[4] > 0 and v[4] != 571 or False]
    cu("click", 631, 370); cu("esperar", 1)           # Aceptar del pago
    cu("click", 155, 244)
    return emitir(cod, nombre, tot)


def emitir(cod, nombre, tot):
    cap = os.path.join(DIR, "capturas", f"pre_{cod}.png")
    cu("shot", cap)
    # control de seguridad: cliente y PV visibles en la captura
    ocr = subprocess.run(["tesseract", cap, "-", "--psm", "6"], capture_output=True, text=True).stdout
    plano = re.sub(r"\s+", " ", ocr).lower()
    if "cuenta" not in plano or tot[:-3] not in plano:
        print(ocr)
        parar(f"{nombre}: la pantalla previa no muestra cuenta corriente + importe (ver {cap})")
    previos = {v[0] for v in ventanas() if v[1].startswith("tmp")}
    cu("click", 1196, 643)                             # Aceptar: emite
    t0 = time.time()
    pdf = None
    while time.time() - t0 < 60:
        cu("esperar", 2)
        vs = ventanas()
        ev = [v for v in vs if "Factura Electr" in v[1] and v[1].startswith("tmp") and v[0] not in previos]
        if ev:
            pdf = ev[0][0]
            break
        for wid, tit, w, h, x, y in vs:
            if tit == "Enviar factura por mail a cliente":
                cu("click", x + 654, y + 485)       # Cancelar
                break
            if (w, h) != (560, 220):
                continue
            if tit == "Factura Electrónica":
                cu("click", x + 512, y + 190)
            elif tit == "Envío de factura" or tit == "Ticket de cambio":
                cu("click", x + 415, y + 190)       # No
            elif tit == "Se generó la factura exitosamente":
                cu("click", x + 515, y + 190)       # Sí imprimir
            else:
                parar(f"{nombre}: ventana desconocida '{tit}' {wid}")
            break
    if not pdf:
        parar(f"{nombre}: no apareció el PDF")
    time.sleep(2)
    tit = [v[1] for v in ventanas() if v[0] == pdf][0]
    tmp = "/tmp/" + tit.split()[0]
    txt = subprocess.run(["pdftotext", "-layout", tmp, "-"], capture_output=True, text=True).stdout
    m = re.search(r"FG (14-\d{8})", txt)
    num = m.group(1) if m else "SIN-NUMERO"
    os.makedirs(OUT, exist_ok=True)
    dest = os.path.join(OUT, f"{nombre} Factura {num}.pdf")
    shutil.copy(tmp, dest)
    lower(pdf)
    print(f"OK {nombre}: {num} ${tot} -> {dest}")
    cu("esperar", 1)


def recopiar():
    """Copia a facturas/rc los PDF de hoy que quedaron en /tmp (por total), con su número real."""
    por_total = {"323.340,00": "Massarino", "481.620,00": "Massarino liquidacion", "917.455,00": "Malapalabra",
                 "1.837.220,00": "Bardini", "304.197,60": "Manuel Bujan", "186.778,80": "Gurvich"}
    hoy = time.time() - 12 * 3600
    for f in sorted(glob.glob("/tmp/tmp*.pdf"), key=os.path.getmtime):
        if os.path.getmtime(f) < hoy:
            continue
        txt = subprocess.run(["pdftotext", "-layout", f, "-"], capture_output=True, text=True).stdout
        m = re.search(r"FG (14-\d{8})", txt)
        t = re.search(r"Total: \$ ([\d.]+,\d\d)", txt)
        if not (m and t) or t.group(1) not in por_total:
            continue
        dest = os.path.join(OUT, f"{por_total[t.group(1)]} Factura {m.group(1)}.pdf")
        shutil.copy(f, dest)
        print("PDF", m.group(1), t.group(1), "->", dest)
    for mal in glob.glob(os.path.join(OUT, "* Factura 14-00000477.pdf")):
        if "Bujan" not in mal:
            os.remove(mal); print("borrado PDF equivocado", mal)


if "--recopiar" in sys.argv:
    recopiar(); sys.exit(0)

for i, p in enumerate(PEDIDOS):
    facturar(*p, armada=(i == 0 and "--armada" in sys.argv))
