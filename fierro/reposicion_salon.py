#!/usr/bin/env python3
"""Reposición del salón de ventas desde el depósito (La Mandrágora).

Libros vendidos en mostrador entre dos fechas que todavía tienen stock → paquete (tipo Grupos, 1 ej. por libro).
Puntos de venta que cuentan (códigos de Fierro): 26 (0002 Mostrador COOP), 28 (0003 Mayorista COOP), 30 (Interno cooperativa).
No cuenta 19 (0001, web/Mercado Libre). Uso: python3 -I reposicion_salon.py --desde aaaa-mm-dd --hasta aaaa-mm-dd [--crear]
"""
import argparse, csv, json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

CLI = "/opt/bin/fierro-cli"
PUNTOS = (26, 28, 30)


def cli(*a):
    p = subprocess.run([CLI, *a, "--output", "json"], capture_output=True, text=True, cwd="/tmp", timeout=900)
    d = json.loads(p.stdout or "{}")
    if p.returncode or "error" in d:
        sys.exit(f"fierro-cli {' '.join(a[:3])}: {d.get('error') or p.stderr.strip()}")
    return d


ap = argparse.ArgumentParser()
ap.add_argument("--desde", required=True)
ap.add_argument("--hasta", required=True)
ap.add_argument("--crear", action="store_true")
a = ap.parse_args()
vend, info, off = {}, {}, 0
while True:
    d = cli("sale", "bill", "search", "--filter", f"date={a.desde}..{a.hasta}", "--filter", "sucursal=SUC3",
            "--filter", "cancelled=false", "--with-object", "--limit", "200", "--offset", str(off))
    for o in d["items"]:
        if o["salePoint"]["code"] not in PUNTOS:
            continue
        for it in o["items"]:
            p = it["product"]
            if p.get("entity") == "book":
                vend[p["id"]] = vend.get(p["id"], 0) + it["quantity"]
                info[p["id"]] = p
    if not d.get("next_offset"):
        break
    off = d["next_offset"]


def stock(bid):
    d = cli("book", "get", str(bid), "--columns", "stock_sucursal")
    pvp = (d.get("prices", {}).get("5") or {}).get("value", 0)  # lista 5 = LISTA MOSTRADOR (PVP)
    return d["columns"]["stock_sucursal"], d["character"]["key"]["code"], pvp


ids = [b for b, q in vend.items() if q > 0]
with ThreadPoolExecutor(6) as ex:
    st = dict(zip(ids, ex.map(stock, ids)))
# caracteres: 1 LINEA; 7 OFERTA!, 9 OUTLET, 14 outlet 1/2; los USADO (8) no se reponen (entran de a un ejemplar)
GRUPOS = {"Línea": {1}, "Ofertas y outlet": {7, 9, 14}}
con = sorted([b for b in ids if st[b][0] > 0 and any(st[b][1] in c for c in GRUPOS.values())], key=lambda b: info[b]["title"])
print(f"{len(ids)} libros vendidos; {len(con)} con stock", file=sys.stderr)
csv_path = os.path.expanduser(f"~/fierro-claude/pedidos/reposicion_salon_{a.desde}_{a.hasta}.csv")
w = csv.writer(open(csv_path, "w", newline="", encoding="utf-8"))
w.writerow(["ISBN", "Título", "Vendido", "Stock", "A reponer"])
for b in con:
    w.writerow([info[b]["isbn"], info[b]["title"], vend[b], st[b][0], 1])
print("CSV:", csv_path)
if a.crear:
    for nom, cods in GRUPOS.items():
        its = [{"product": b, "quantity": 1, "price": st[b][2]} for b in con if st[b][1] in cods]
        tmp = "/tmp/paquete_salon.json"
        json.dump({"name": f"Reposición salón {nom} - mostrador {a.desde} al {a.hasta} (1 ej.)", "type": 6, "items": its}, open(tmp, "w"))
        print("Paquete", nom, cli("packet", "create", "--file", tmp)["id"], f"({len(its)} títulos)")
        os.remove(tmp)
