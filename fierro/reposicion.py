#!/usr/bin/env python3
"""Pedido de reposición a partir del CSV de la vista "Reposicion" de Fierro.

Velocidad real = ventas en el período / días con stock en el período.
Velocidad usada = confianza × real + (1 − confianza) × (ventas / días del período),
con confianza = días con stock / (días con stock + K): con pocos días con stock la
proyección se acerca al promedio del período; con muchos, a la velocidad real.
Necesidad = velocidad usada × (días de cobertura + días de demora) + stock de seguridad.
A pedir = necesidad − stock actual − cantidad ya pedida (redondeado hacia arriba).
Si el CSV trae la columna "Operaciones" (reposicion_cli.py), las ventas se cuentan como días
distintos con venta, no como ejemplares. Libros sin stock: necesidad mínima de 2 ejemplares.

Uso: python3 -I reposicion.py exportaciones/<export.csv> --desde dd/mm/aaaa --hasta dd/mm/aaaa [--cobertura 90] [--demora 10]
"""
import argparse, csv, io, math, os, re, subprocess, sys
from datetime import datetime
from collections import defaultdict

# Parámetros acordados con el usuario (cobertura 90 y K=15 confirmados; demora 10 es supuesto)
COBERTURA_DIAS = 90      # para cuántos días debe alcanzar el pedido (pedido por el usuario: 3 meses)
DEMORA_DIAS = 10         # días que tarda en llegar
SEGURIDAD_DIAS = 0       # colchón extra en días de venta
MIN_DIAS_CON_STOCK = 7   # con menos días la velocidad no es confiable → revisar a mano
PERIODO_DIAS = 93        # se recalcula con --desde/--hasta
K_CONFIANZA = 15         # días con stock en los que la confianza en la velocidad real llega al 50 %
MIN_SIN_STOCK = 2        # libro vendido y hoy sin stock: pedir para que queden al menos 2 (usuario, 09/12/2026)


VENTANAS = (("3m", 0.5), ("6m", 0.3), ("12m", 0.2))  # peso por recencia de cada ventana
PERIODO_V = {"6m": 182, "12m": 365}
UMBRAL_POCOS_DIAS = 60   # menos días con stock en 12 meses: se aplica la regla de ingreso reciente


def confianza(dias):
    return dias / (dias + K_CONFIANZA) if dias > 0 else 0.0


def leer(path):
    raw = open(path, "rb").read()
    for enc in ("utf-8-sig", "latin-1"):
        try:
            txt = raw.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    dialect = csv.Sniffer().sniff(txt[:5000], delimiters=",;\t")
    return list(csv.DictReader(io.StringIO(txt), dialect=dialect))


def num(v):
    """'$ 31.600,00' / '1.234' / '-2' → float. Vacío → 0."""
    v = (v or "").strip().replace("$", "").replace(" ", "")
    if not v:
        return 0.0
    if "," in v:
        v = v.replace(".", "").replace(",", ".")
    elif re.fullmatch(r"-?\d{1,3}(\.\d{3})+", v):
        v = v.replace(".", "")
    try:
        return float(v)
    except ValueError:
        return 0.0


def col(row, *prefijos):
    for k in row:
        if k and any(k.strip().lower().startswith(p.lower()) for p in prefijos):
            return row[k]
    return ""


NO_REPONIBLE = re.compile(r"usad|gift card|bolsa|funda|vinilo", re.I)
CARACTER = "LINEA"  # solo libros de línea (no usados, oferta, outlet)


def excluir(r):
    """Motivo por el que la fila no entra en la reposición, o '' si entra."""
    if CARACTER and col(r, "Carácter", "Caracter").strip().upper() != CARACTER:
        return f"carácter distinto de {CARACTER}"
    if not col(r, "ISBN").strip():
        return "sin ISBN (usado / ejemplar único)"
    texto = " ".join([col(r, "Título", "Titulo"), col(r, "Proveedor")])
    if NO_REPONIBLE.search(texto):
        return "no reponible (usado, gift card, bolsa…)"
    return ""


def calcular(rows):
    out = []
    for r in rows:
        if excluir(r):
            continue
        ejemplares = num(col(r, "Ventas en el periodo"))
        dias = num(col(r, "Días con stock", "Dias con stock"))
        stock = num(col(r, "Stock (esta suc"))
        pedida = num(col(r, "Cant. Pedida"))
        if ejemplares <= 0:
            continue
        # Operaciones = días distintos con venta (columna que agrega reposicion_cli.py). Un cliente
        # que lleva varios ejemplares cuenta como una compra: si no, con pocos días con stock la
        # proyección se dispara (Tonio y Tux, 2 ej. en una factura → 13 a pedir; regla del 09/12/2026).
        ops = col(r, "Operaciones")
        ventas = min(num(ops), ejemplares) if ops.strip() else ejemplares
        estado = "ok"
        if dias <= 0:
            vel = ventas / PERIODO_DIAS
            estado = "sin días con stock (vendido sin stock / reservas)"
        else:
            vel = ventas / dias
            if dias < MIN_DIAS_CON_STOCK:
                estado = f"pocos días con stock ({int(dias)})"
        if stock < 0:
            estado = (estado + "; " if estado != "ok" else "") + f"stock negativo ({int(stock)}): se usa el promedio del período"
        prov = col(r, "Proveedor")
        if "(BAJA)" in prov.upper():
            estado = (estado + "; " if estado != "ok" else "") + "proveedor dado de baja"
        # Stock negativo = se vendió mercadería no ingresada: los días con stock no reflejan
        # la disponibilidad física, así que se usa el promedio del período completo.
        conf = 0.0 if stock < 0 else confianza(dias)
        vel_usada = conf * vel + (1 - conf) * ventas / PERIODO_DIAS
        extra = {}
        multi = bool(col(r, "Días 12m").strip())
        if multi:
            # Ventanas de 3, 6 y 12 meses: cada una con su velocidad (con la curva de confianza) y su peso
            # (recencia × confianza, para que pese poco una ventana donde casi no hubo stock). Usuario, 16/12/2026.
            num_, den_, ing_, vs = 0.0, 0.0, 0.0, {}
            for nom, b in VENTANAS:
                if nom == "3m":
                    ev, op, di, per = ejemplares, ventas, dias, PERIODO_DIAS
                else:
                    ev, o = num(col(r, f"Ventas {nom}")), col(r, f"Operaciones {nom}")
                    op, di, per = (min(num(o), ev) if o.strip() else ev), num(col(r, f"Días {nom}")), PERIODO_V[nom]
                c = 0.0 if stock < 0 else confianza(di)
                vu = c * (op / di if di > 0 else op / per) + (1 - c) * op / per
                vs[nom] = vu
                num_ += b * c * vu
                den_ += b * c
                ing_ += b * vu
            vel_usada = num_ / den_ if den_ > 0 else ing_
            ops12, dias12 = num(col(r, "Operaciones 12m")), num(col(r, "Días 12m"))
            rapido = col(r, "Rápido tras ingreso").strip() == "1"
            t = vs["3m"] / vs["12m"] if vs["12m"] > 0 else 1
            extra = {"Ventas 12m": num(col(r, "Ventas 12m")), "Operaciones 12m": ops12, "Días 12m": dias12,
                     "Tendencia": ("poca venta" if ops12 < 3 else "sube" if t > 1.25 else "baja" if t < 0.75 else "igual"),
                     "Rápido tras ingreso": "sí" if rapido else ""}
            if dias12 < UMBRAL_POCOS_DIAS:
                estado = (estado + "; " if estado != "ok" else "") + f"pocos días con stock en 12 meses ({int(dias12)})"
        necesidad = vel_usada * (COBERTURA_DIAS + DEMORA_DIAS + SEGURIDAD_DIAS)
        if multi and dias12 < UMBRAL_POCOS_DIAS:
            # Poco tiempo con stock: si se vendió dentro de los 30 días de haber ingresado, mínimo 2; si no, solo 1
            if ops12 <= 1:
                necesidad = 2.0 if rapido else 1.0   # una sola venta: no proyectar
            else:
                necesidad = max(necesidad, 2.0) if rapido else max(1.0, necesidad)
        else:
            if (ops12 if multi else ventas) <= 1:
                necesidad = 1.0  # una sola venta: mantener 1 ejemplar, no proyectar
            if stock <= 0:
                necesidad = max(necesidad, MIN_SIN_STOCK)  # sin stock: que queden al menos 2
        disponible = max(stock, 0) + pedida
        a_pedir = max(0, math.floor(necesidad - disponible + 0.5))  # redondeo al entero más cercano (0,2 → 0; usuario 16/12/2026)
        out.append({
            "ISBN": col(r, "ISBN"), "Título": col(r, "Título", "Titulo"), "Autor": col(r, "Autor"),
            "Editorial": col(r, "Editorial"), "Proveedor": col(r, "Proveedor") or "(sin proveedor)",
            "Carácter": col(r, "Carácter", "Caracter"),
            "Precio": num(col(r, "Precio")), "Stock": stock, "Ya pedido": pedida,
            "Consignado": num(col(r, "Consignado")), "Firme": num(col(r, "Firme")),
            "Ventas 3m": ejemplares, "Operaciones": ventas, "Días con stock": dias,
            "Ventas/día real": round(vel, 4),
            "Ventas/día ingenua": round(ventas / PERIODO_DIAS, 4),
            "Confianza": round(conf, 2), "Ventas/día usada": round(vel_usada, 4),
            "Necesidad": round(necesidad, 1), "A pedir": a_pedir, "Revisar": estado,
            "Últ. venta": col(r, "Fecha últ. venta"), "Últ. compra": col(r, "Fecha últ. compra"), **extra,
        })
    return out


def escribir(path, filas, campos):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=campos)
        w.writeheader()
        w.writerows(filas)


def a_xlsx(csv_path):
    """Convierte un CSV (UTF-8, decimales con punto) a .xlsx con LibreOffice."""
    subprocess.run(["soffice", "--headless", "--infilter=CSV:44,34,76,1,,1033", "--convert-to", "xlsx",
                    "--outdir", os.path.dirname(os.path.abspath(csv_path)), csv_path],
                   capture_output=True, check=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Pedido de reposición desde el CSV de la vista Reposicion")
    ap.add_argument("csv", help="exportación de Fierro (Catálogo > Libros, panel Ventas, vista Reposicion)")
    ap.add_argument("--desde", required=True, help="inicio del período de ventas, dd/mm/aaaa")
    ap.add_argument("--hasta", required=True, help="fin del período de ventas, dd/mm/aaaa")
    ap.add_argument("--cobertura", type=int, default=COBERTURA_DIAS, help="días que debe cubrir el pedido")
    ap.add_argument("--demora", type=int, default=DEMORA_DIAS, help="días de demora de entrega")
    ap.add_argument("--salida", default=None, help="prefijo de los archivos de salida (por defecto en pedidos/)")
    args = ap.parse_args()
    d0, d1 = (datetime.strptime(x, "%d/%m/%Y").date() for x in (args.desde, args.hasta))
    PERIODO_DIAS = (d1 - d0).days + 1
    COBERTURA_DIAS, DEMORA_DIAS = args.cobertura, args.demora
    base = args.salida or os.path.join(os.path.dirname(os.path.abspath(__file__)), "pedidos",
                                       f"pedido_reposicion_{CARACTER.lower()}_{d1:%Y-%m-%d}")
    filas = calcular(leer(args.csv))
    pedir = sorted((f for f in filas if f["A pedir"] > 0), key=lambda f: (f["Proveedor"], f["Título"]))
    por_prov = defaultdict(list)
    for f in pedir:
        por_prov[f["Proveedor"]].append(f)
    resumen = [{"Proveedor": p, "Títulos": len(fs), "Ejemplares": sum(f["A pedir"] for f in fs),
                "Importe a PVP": round(sum(f["A pedir"] * f["Precio"] for f in fs)),
                "Títulos a revisar": sum(1 for f in fs if f["Revisar"] != "ok")}
               for p, fs in sorted(por_prov.items(), key=lambda kv: -sum(f["A pedir"] for f in kv[1]))]
    escribir(f"{base}_detalle.csv", pedir, list(pedir[0]))
    escribir(f"{base}_resumen.csv", resumen, list(resumen[0]))
    for sufijo in ("_detalle.csv", "_resumen.csv"):
        a_xlsx(base + sufijo)
    print(f"Período: {args.desde}–{args.hasta} ({PERIODO_DIAS} días) | cobertura {COBERTURA_DIAS} + "
          f"demora {DEMORA_DIAS} | K={K_CONFIANZA}")
    print(f"Títulos analizados: {len(filas)} | a reponer: {len(pedir)} | "
          f"ejemplares: {sum(f['A pedir'] for f in pedir)} | proveedores: {len(por_prov)} | "
          f"importe a PVP: ${sum(r['Importe a PVP'] for r in resumen):,.0f}".replace(",", "."))
    print(f"Archivos: {base}_detalle.xlsx y {base}_resumen.xlsx")
    for r in resumen[:15]:
        print(f"  {r['Proveedor'][:40]:40} {r['Títulos']:4} títulos {r['Ejemplares']:5} ej.")
