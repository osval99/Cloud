#!/usr/bin/env python3
"""Reposición con fierro-cli (sin exportar por pantalla).

Trae los libros LINEA vendidos en La Mandrágora en el período (opcionalmente de uno o más
proveedores principales), con stock, ventas, días con stock y cantidad pedida; cuenta las
operaciones de venta (días distintos con salida por factura) de los libros con 2 o más ventas;
descuenta solo lo pendiente de pedidos enviados (nota "Enviado el…") de los últimos --pedidos-dias; arma un CSV con las
columnas de la vista "Reposicion" y llama a reposicion.py. Con --paquete crea además un paquete
(tipo Grupos) con lo que hay que pedir.

Uso: python3 -I reposicion_cli.py --desde dd/mm/aaaa --hasta dd/mm/aaaa [--proveedor san ...] [--paquete]
"""
import argparse, csv, json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta

CLI = "/opt/bin/fierro-cli"
DIR = os.path.dirname(os.path.abspath(__file__))
TRABAJO = os.path.expanduser("~/fierro-claude")


def cli(*args):
    p = subprocess.run([CLI, *args, "--output", "json"], capture_output=True, text=True, cwd="/tmp", timeout=900)
    d = json.loads(p.stdout or "{}")
    if p.returncode or "error" in d:
        sys.exit(f"fierro-cli {' '.join(args[:3])}…: {d.get('error') or p.stderr.strip()}")
    return d


def buscar(filtros, columnas=None):
    filas, offset = [], 0
    while True:
        args = ["book", "search"]
        for f in filtros:
            args += ["--filter", f]
        if columnas:
            args += ["--columns", columnas]
        d = cli(*args, "--limit", "200", "--offset", str(offset))
        filas += d["items"]
        if not d.get("next_offset"):
            return filas
        offset = d["next_offset"]


def operaciones(book_id, d0, d1, suc):
    d = cli("stock", "movement", "search", "--filter", f"book={book_id}", "--filter", f"sucursal={suc}",
            "--filter", f"date={d0}..{d1}", "--filter", "sign=-1", "--filter", "source=2", "--limit", "200")
    return len({m["date"] for m in d["items"]})


def pedido_enviado(d0, d1, suc):
    """Cantidad pendiente por libro en pedidos pendientes de la sucursal entre d0 y d1 que se mandaron al proveedor
    (Fierro les deja la nota "Enviado el dd-mm-aaaa" al mandarlos por mail; los que no la tienen no se descuentan)
    y que todavía no tuvieron ninguna entrega: si el proveedor ya sirvió el pedido (algún remito asignado), lo que
    faltó es que no lo tiene y no se descuenta (regla del usuario, 09/12/2026)."""
    pend, offset = {}, 0
    while True:
        d = cli("buy", "order", "search", "--filter", f"date={d0}..{d1}", "--filter", f"sucursal={suc}",
                "--with-object", "--limit", "200", "--offset", str(offset))
        for o in d["items"]:
            if o["status"] != 0 or not any("Enviado" in (n.get("body") or "") for n in o.get("notes") or []):
                continue
            if any(it.get("assignedRemits") or it.get("assignedStockTransfers") for it in o["items"]):
                continue  # ya servido: lo que falta no lo tienen
            for it in o["items"]:
                if it["product"].get("entity") != "book" or it.get("status", 0) != 0:
                    continue
                q = (it["quantity"] - sum(r["quantity"] for r in it.get("assignedRemits") or [])
                     - sum(t.get("quantity", 0) for t in it.get("assignedStockTransfers") or []))
                if q > 0:
                    pend[it["product"]["id"]] = pend.get(it["product"]["id"], 0) + q
        if not d.get("next_offset"):
            return pend
        offset = d["next_offset"]


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--desde", required=True)
    ap.add_argument("--hasta", required=True)
    ap.add_argument("--proveedor", action="append", default=[], help="código de proveedor principal (repetible)")
    ap.add_argument("--sucursal", default="SUC3")
    ap.add_argument("--pedidos-dias", type=int, default=30, help="solo se descuenta lo pedido y enviado en los últimos N días")
    ap.add_argument("--paquete", action="store_true", help="crear el paquete con lo que hay que pedir")
    a = ap.parse_args()
    d0, d1 = (datetime.strptime(x, "%d/%m/%Y").date() for x in (a.desde, a.hasta))
    rango = f'{{"fromDate":"{d0}","toDate":"{d1}","sucursal":"{a.sucursal}"}}'
    cols = ("id,isbn,title,author,editorial,character,main_provider,stock_sucursal,ordered_quantity_this_suc,"
            f"consigned_this_suc,last_order_date_this_suc,last_sale_date,sales_between_dates={rango},"
            f"stock_available_days_between_dates={rango}")
    base = [f'sale_date_range={{"dateRange":["{d0}","{d1}"],"sucursal":"{a.sucursal}"}}', "character=LINEA"]
    libros, precios = [], {}
    for prov in a.proveedor or [None]:
        f = base + ([f'provider={{"provider":"{prov}","criteria":1}}'] if prov else [])
        libros += buscar(f, cols)
        precios.update({x["id"]: x["default_price"]["value"] for x in buscar(f)})
    print(f"{len(libros)} libros vendidos; contando operaciones…", file=sys.stderr)
    multi = [x for x in libros if (x["sales_between_dates"] or 0) >= 2]
    with ThreadPoolExecutor(6) as ex:
        ops = dict(zip([x["id"] for x in multi], ex.map(lambda x: operaciones(x["id"], d0, d1, a.sucursal), multi)))
    enviados = pedido_enviado(d1 - timedelta(days=a.pedidos_dias), d1, a.sucursal)
    nombre = "_".join(a.proveedor) or "todos"
    csv_path = os.path.join(TRABAJO, "exportaciones", f"reposicion_cli_{nombre}_{d1:%Y-%m-%d}.csv")
    with open(csv_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["Id", "ISBN", "Título", "Autor", "Editorial", "Proveedor Principal", "Precio", "Stock (esta suc.)",
                    "Ventas en el periodo", "Operaciones", "Días con stock en el periodo", "Cant. Pedida (esta suc.)",
                    "Pedido sin descontar", "Fecha últ. pedido", "Consignado", "Fecha últ. venta", "Carácter"])
        for x in libros:
            ped, f = x["ordered_quantity_this_suc"] or 0, x["last_order_date_this_suc"]
            env = min(enviados.get(x["id"], 0), ped) if ped > 0 else 0
            w.writerow([x["id"], x["isbn"], x["title"], x["author"], x["editorial"], x["main_provider"],
                        str(precios.get(x["id"], 0)).replace(".", ","), x["stock_sucursal"], x["sales_between_dates"],
                        ops.get(x["id"], ""), x["stock_available_days_between_dates"], env,
                        (ped - env) or "", f or "", x["consigned_this_suc"], x["last_sale_date"] or "", x["character"]])
    salida = os.path.join(TRABAJO, "pedidos", f"reposicion_{nombre}_{d1:%d-%m-%Y}")
    subprocess.run([sys.executable, "-I", os.path.join(DIR, "reposicion.py"), csv_path, "--desde", a.desde,
                    "--hasta", a.hasta, "--salida", salida], check=True)
    if a.paquete:
        ids = {str(x["isbn"]): x["id"] for x in libros}  # el CSV guarda str() del ISBN (a veces es una lista)
        items = [{"product": ids[r["ISBN"]], "quantity": int(float(r["A pedir"])), "price": precios[ids[r["ISBN"]]]}
                 for r in csv.DictReader(open(f"{salida}_detalle.csv", encoding="utf-8")) if float(r["A pedir"]) > 0]
        tmp = os.path.join("/tmp", f"paquete_{nombre}.json")
        json.dump({"name": f"Reposición {nombre} {d1:%d-%m-%Y}", "type": 6, "items": items}, open(tmp, "w"))
        print("Paquete creado:", cli("packet", "create", "--file", tmp)["id"],
              f"({len(items)} títulos, {sum(i['quantity'] for i in items)} ej.)")
        os.remove(tmp)
