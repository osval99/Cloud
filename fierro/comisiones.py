#!/usr/bin/env python3
"""Comisiones mensuales de Male y Lautaro con reportes de fierro-cli (sin pantalla).

Uso:  python3 -I comisiones.py [AAAA-MM]      (por defecto, el mes anterior)

Criterio (Osvaldo, 10/12/2026):
- Male: 1 % de lo que facturó con su usuario ("Malena Richiger"), en todos los puntos de venta,
  menos sus NC.
- Lautaro: 1 % del total de ventas del mes del mostrador: puntos "FC Electronica Mostrador (COOP)",
  "FC Electronica Mayorista (COOP)" e "Interno cooperativa", menos las NC de esos puntos. Sin plus.
Fuente: reporte saleBills, vista resumedSaleBillsByDay (total de comprobantes neto de NC).
Salida: comisiones/comisiones_AAAA-MM.xlsx, RESUMEN_comisiones_AAAA-MM.md y los TXT de los reportes.
"""
import calendar
import datetime
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

DIR = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(DIR, "comisiones")
FIERRO = shutil.which("fierro-cli") or "/opt/bin/fierro-cli"

USUARIO_MALE = "Malena Richiger"
# Puntos de venta del mostrador (códigos de `fierro-cli sale point search`)
PV_FC_MOSTRADOR = [26, 28, 30]   # FC Mostrador (COOP), FC Mayorista (COOP), Interno cooperativa
PV_NC_MOSTRADOR = [27, 29, 30]   # NC Mostrador (COOP), NC Mayorista (COOP), Interno cooperativa
PORCENTAJE = 0.01


def pesos(x):
    s = f"{x:,.2f}"
    return "$ " + s.replace(",", "_").replace(".", ",").replace("_", ".")


def reporte(destino, fc_extra, nc_extra, desde, hasta):
    base = [{"date": f"{desde}..{hasta}"}, {"cancelled": False}]
    cmd = [FIERRO, "report", "run", "saleBills", "--view", "resumedSaleBillsByDay",
           "--param", "sale_bill_filter=" + json.dumps({"and": base + fc_extra}),
           "--param", "sale_credit_note_filter=" + json.dumps({"and": base + nc_extra}),
           "--destination", destino, "--force", "--output", "json"]
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=tempfile.gettempdir(), timeout=600)
    if r.returncode != 0:
        raise SystemExit(f"Error de fierro-cli ({destino}):\n{r.stdout}\n{r.stderr}")
    ruta = json.loads(r.stdout)["path"]
    texto = open(ruta, encoding="utf-8", errors="replace").read()
    m = re.search(r"^TOTALES.*\$\s*(-?[\d.]+)\s*$", texto, re.M)
    if not m:
        if "TOTALES" not in texto:   # sin comprobantes en el período
            return 0.0, ruta
        raise SystemExit(f"No encuentro la línea TOTALES en {ruta}")
    return float(m.group(1)), ruta


def main():
    if len(sys.argv) > 1:
        mes = sys.argv[1]
    else:
        hoy = datetime.date.today().replace(day=1)
        mes = (hoy - datetime.timedelta(days=1)).strftime("%Y-%m")
    anio, m = map(int, mes.split("-"))
    desde = f"{mes}-01"
    hasta = f"{mes}-{calendar.monthrange(anio, m)[1]:02d}"
    os.makedirs(OUT, exist_ok=True)

    usuario = [{"transaction": {"user_name": USUARIO_MALE}}]
    base_male, txt_male = reporte(os.path.join(OUT, f"reporte_male_{mes}.txt"),
                                  usuario, usuario, desde, hasta)
    pv = lambda cods: [{"or": [{"sale_point": c} for c in cods]}]
    base_most, txt_most = reporte(os.path.join(OUT, f"reporte_mostrador_{mes}.txt"),
                                  pv(PV_FC_MOSTRADOR), pv(PV_NC_MOSTRADOR), desde, hasta)

    com_male = round(base_male * PORCENTAJE, 2)
    com_lau = round(base_most * PORCENTAJE, 2)

    resumen = f"""Comisiones {mes}: Male {pesos(com_male)} – Lautaro {pesos(com_lau)}

Período: {desde[8:]}/{m:02d}/{anio} a {hasta[8:]}/{m:02d}/{anio} (fecha de venta de Fierro), comprobantes no anulados,
importes de comprobantes netos de NC. Calculado con fierro-cli (reporte saleBills por día) el
{datetime.date.today():%d/%m/%Y}; solo consultas.

| | Base (ventas − NC) | % | Comisión |
|---|---:|---:|---:|
| Male (lo facturado con el usuario "{USUARIO_MALE}", todos los puntos) | {pesos(base_male)} | 1 % | **{pesos(com_male)}** |
| Lautaro (total del mostrador: FC Mostrador + FC Mayorista (COOP) + Interno cooperativa) | {pesos(base_most)} | 1 % | **{pesos(com_lau)}** |

Reportes de Fierro: `{os.path.basename(txt_male)}` y `{os.path.basename(txt_most)}`.
"""
    open(os.path.join(OUT, f"RESUMEN_comisiones_{mes}.md"), "w", encoding="utf-8").write(resumen)

    # Excel vía CSV + LibreOffice
    tmp = tempfile.mkdtemp()
    csv_path = os.path.join(tmp, f"comisiones_{mes}.csv")
    with open(csv_path, "w", encoding="utf-8") as f:
        f.write("Vendedor;Criterio;Base (ventas - NC);Porcentaje;Comisión\n")
        f.write(f"Male;Facturado con su usuario, todos los puntos;{base_male:.2f};1%;{com_male:.2f}\n")
        f.write(f"Lautaro;Total mostrador (Mostrador + Mayorista COOP + Interno);{base_most:.2f};1%;{com_lau:.2f}\n")
    r = subprocess.run(["soffice", "--headless", "--infilter=CSV:59,34,76,1,,1033", "--convert-to", "xlsx",
                        csv_path, "--outdir", OUT], capture_output=True, text=True, timeout=180)
    shutil.rmtree(tmp, ignore_errors=True)
    if r.returncode != 0:
        print("Aviso: no se pudo generar el xlsx:", r.stderr)

    print(resumen)


if __name__ == "__main__":
    main()
