"""Buscador de vuelos baratos a Brasil (Google Flights vía fast-flights).

Dos búsquedas:
  1. Fechas fijas: ida/vuelta de config.json con ± flexibilidad.
  2. Ofertas: salidas en los próximos meses; marca oferta si el costo total
     está un X% debajo del promedio histórico de la ruta.

Costo total = precio Google (pasajeros, tasas y equipaje de mano incluidos)
            + percepción de Ganancias sobre (precio - tasas estimadas)
            + valija despachada (si se cargó su precio en config.json).

Uso:  python buscar_vuelos.py [fijas|ofertas|todo]   (por defecto: todo)
Requiere: pip install fast-flights
"""
import csv
import json
import statistics
import sys
import time
from datetime import date, datetime, timedelta
from pathlib import Path

from collections import namedtuple

from fast_flights import FlightQuery, Passengers, create_query
from fast_flights.exceptions import FlightsNotFound
from fast_flights.fetcher import fetch_flights_html
from selectolax.lexbor import LexborHTMLParser

# Itinerario: precio total, aerolíneas, códigos de los aeropuertos de la ida
Itin = namedtuple("Itin", "price airlines flights")

CARPETA = Path(__file__).resolve().parent
CONFIG = json.loads((CARPETA / "config.json").read_text(encoding="utf-8"))
HISTORIAL = CARPETA / "datos" / "historial.csv"
RESUMEN = CARPETA / "datos" / "ultimo_resumen.md"
CAMPOS = ["consulta", "busqueda", "origen", "destino", "ida", "vuelta", "aerolinea",
          "escalas", "precio_google", "percepcion", "valija", "total", "total_por_persona"]

PAX = CONFIG["pasajeros_adultos"]


def leer_respuesta(html):
    """Lee los itinerarios de la página de Google Flights.

    Reemplaza al parser de fast-flights, que falla con toda la consulta si un solo
    itinerario viene sin precio (pasaba con Buenos Aires-Salta). Acá esos se saltean.
    Lanza AttributeError si la página vino incompleta (para reintentar).
    """
    js = LexborHTMLParser(html).css_first(r"script.ds\:1").text()
    data = js.split("data:", 1)[1].rsplit(",", 1)[0]
    if data.endswith("errorHasStatus: true"):
        raise FlightsNotFound("sin vuelos")
    payload = json.loads(data)
    itins, vistos = [], set()
    for bloque in (payload[2], payload[3]):  # "mejores" y "otros" vuelos
        if not bloque or not bloque[0]:
            continue
        for k in bloque[0]:
            try:
                vuelo, precio = k[0], k[1][0][1]
                tramos = [s[3] for s in vuelo[2]] + [vuelo[2][-1][6]]
                itin = Itin(int(precio), list(vuelo[1]), tramos[1:])
            except (IndexError, TypeError, ValueError):
                continue  # itinerario sin precio o con formato distinto
            clave = (itin.price, tuple(itin.airlines), tuple(tramos))
            if clave not in vistos:
                vistos.add(clave)
                itins.append(itin)
    return itins


def consultar(origen, destino, ida, vuelta, intentos=3):
    """Devuelve la lista de itinerarios de Google Flights, o [] si falla."""
    q = create_query(
        flights=[FlightQuery(date=ida, from_airport=origen, to_airport=destino),
                 FlightQuery(date=vuelta, from_airport=destino, to_airport=origen)],
        trip="round-trip", passengers=Passengers(adults=PAX),
        currency=CONFIG["moneda"], language="es",
        carry_on_bags=CONFIG["equipaje_mano"])
    vacias = 0
    for i in range(intentos):
        try:
            itins = leer_respuesta(fetch_flights_html(q))
            vacias += not itins
            # Una respuesta vacía a veces es falla momentánea de Google (pasó con BUE-BPS):
            # se reintenta una vez; si vuelve vacía, la ruta no tiene vuelos esa fecha.
            if itins or vacias >= 2:
                return itins
            time.sleep(2)
            continue
        except FlightsNotFound:
            return []
        except Exception as e:  # página incompleta (falla al azar): reintentar
            if i == intentos - 1:
                print(f"  ! {origen}-{destino} {ida}/{vuelta}: {type(e).__name__}", file=sys.stderr)
            time.sleep(2 + 2 * i)
    return []


def costo(itin):
    """Calcula percepción, valija y total para un itinerario."""
    precio = itin.price
    base = max(precio - CONFIG["tasas_estimadas_por_pasajero_usd"] * PAX, 0)
    percepcion = round(base * CONFIG["percepcion_ganancias"])
    tarifa = CONFIG["valija_despachada_usd_por_tramo"].get(itin.airlines[0] if itin.airlines else "")
    valija = tarifa * 2 * PAX if isinstance(tarifa, (int, float)) else None
    total = precio + percepcion + (valija or 0)
    return percepcion, valija, total


def mejor(origen, destino, ida, vuelta, busqueda, ahora):
    """Consulta una combinación y devuelve la fila del itinerario de menor costo total."""
    itins = [i for i in consultar(origen, destino, ida, vuelta) if i.price]
    if not itins:
        return None
    filas = []
    for it in itins:
        percepcion, valija, total = costo(it)
        filas.append({
            "consulta": ahora, "busqueda": busqueda, "origen": origen, "destino": destino,
            "ida": ida, "vuelta": vuelta, "aerolinea": ", ".join(it.airlines),
            "escalas": max(len(it.flights) - 1, 0), "precio_google": it.price,
            "percepcion": percepcion, "valija": "" if valija is None else valija,
            "total": total, "total_por_persona": round(total / PAX)})
    return min(filas, key=lambda f: f["total"])


def leer_historial():
    if not HISTORIAL.exists():
        return []
    with HISTORIAL.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def guardar(filas):
    nuevo = not HISTORIAL.exists()
    with HISTORIAL.open("a", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=CAMPOS)
        if nuevo:
            w.writeheader()
        w.writerows(filas)


def nombre(codigo):
    for d in (CONFIG["origenes"], CONFIG["destinos"]):
        for k, v in d.items():
            if v == codigo:
                return k
    return codigo


def rutas():
    return [(o, d) for o in CONFIG["origenes"].values() for d in CONFIG["destinos"].values()]


def fmt(f):
    return (f"{nombre(f['origen'])} → {nombre(f['destino'])} | {f['ida']} a {f['vuelta']} | "
            f"{f['aerolinea']} ({f['escalas']} esc. ida) | Google USD {f['precio_google']}"
            + (f" + percepción {f['percepcion']}" if f["percepcion"] else "")
            + (f" + valija {f['valija']}" if f["valija"] != "" else "")
            + f" = **USD {f['total']}** (USD {f['total_por_persona']} c/u)")


# ---------- Búsqueda 1: fechas fijas ----------
def buscar_fijas(ahora):
    cf = CONFIG["fechas_fijas"]
    ida0 = date.fromisoformat(cf["ida"])
    vta0 = date.fromisoformat(cf["vuelta"])
    flex = cf["flexibilidad_dias"]
    combos = [((ida0 + timedelta(a)).isoformat(), (vta0 + timedelta(b)).isoformat())
              for a in range(-flex, flex + 1) for b in range(-flex, flex + 1)]
    filas = []
    for o, d in rutas():
        for ida, vta in combos:
            f = mejor(o, d, ida, vta, "fijas", ahora)
            if f:
                filas.append(f)
            time.sleep(1)
    return filas


# ---------- Búsqueda 2: ofertas en rango amplio ----------
def fechas_ofertas(hoy):
    co = CONFIG["ofertas"]
    fin = hoy + timedelta(days=30 * co["meses_adelante"])
    salidas, d = [], hoy + timedelta(days=7)
    while d <= fin:
        salidas.append(d)
        d += timedelta(days=co["salidas_cada_dias"])
    # rotación: cada corrida revisa una parte de las fechas, según el día del año
    partes = co["partes_rotacion"]
    parte = hoy.toordinal() % partes
    return [s for i, s in enumerate(salidas) if i % partes == parte]


def referencia(historial, o, d, hoy):
    """Promedio histórico del costo total (mínimo por consulta y fecha) de la ruta."""
    co = CONFIG["ofertas"]
    limite = (hoy - timedelta(days=co["dias_historial"])).isoformat()
    vals = [float(h["total"]) for h in historial
            if h["origen"] == o and h["destino"] == d and h["consulta"][:10] >= limite]
    return (statistics.mean(vals), len(vals)) if vals else (None, 0)


def buscar_ofertas(ahora, historial):
    co = CONFIG["ofertas"]
    hoy = date.fromisoformat(ahora[:10])
    filas = []
    for o, d in rutas():
        for s in fechas_ofertas(hoy):
            f = mejor(o, d, s.isoformat(), (s + timedelta(co["estadia_dias"])).isoformat(),
                      "ofertas", ahora)
            if f:
                filas.append(f)
            time.sleep(1)
    # detectar ofertas contra el historial (sin contar esta corrida)
    ofertas = []
    umbral = 1 - co["porcentaje_bajo_promedio"] / 100
    for o, d in rutas():
        delaruta = [f for f in filas if f["origen"] == o and f["destino"] == d]
        if not delaruta:
            continue
        prom, n = referencia(historial, o, d, hoy)
        fuente = f"promedio histórico ({n} obs.)"
        if n < co["minimo_observaciones_historicas"]:
            prom = statistics.median(f["total"] for f in delaruta)
            fuente = "mediana de esta corrida (todavía no hay historial suficiente)"
        for f in delaruta:
            if f["total"] <= prom * umbral:
                ofertas.append((f, prom, fuente))
    return filas, ofertas


def main():
    modo = sys.argv[1] if len(sys.argv) > 1 else "todo"
    ahora = datetime.now().strftime("%Y-%m-%d %H:%M")
    historial = leer_historial()
    perc = CONFIG["percepcion_ganancias"]
    nota_perc = (f"Percepción {int(perc * 100)}% estimada sobre el precio menos USD "
                 f"{CONFIG['tasas_estimadas_por_pasajero_usd']} de tasas por pasajero." if perc
                 else "Sin percepción (resumen pagado con dólares propios).")
    lineas = [f"# Vuelos a Brasil — {ahora}", "",
              f"{PAX} adultos, ida y vuelta, equipaje de mano y tasas incluidos. {nota_perc}", ""]
    todas = []

    if modo in ("fijas", "todo"):
        fijas = buscar_fijas(ahora)
        todas += fijas
        cf = CONFIG["fechas_fijas"]
        lineas += [f"## 1. Fechas fijas ({cf['ida']} a {cf['vuelta']}, ±{cf['flexibilidad_dias']} día)", ""]
        if fijas:
            lineas.append("**Las 10 opciones más baratas:**")
            lineas += [f"{i}. {fmt(f)}" for i, f in enumerate(sorted(fijas, key=lambda f: f["total"])[:10], 1)]
            lineas += ["", "**Mejor por destino:**"]
            for d in CONFIG["destinos"].values():
                fd = [f for f in fijas if f["destino"] == d]
                if fd:
                    lineas.append(f"- {fmt(min(fd, key=lambda f: f['total']))}")
        else:
            lineas.append("Sin resultados (falló la consulta a Google Flights).")
        lineas.append("")

    if modo in ("ofertas", "todo"):
        filas, ofertas = buscar_ofertas(ahora, historial)
        todas += filas
        co = CONFIG["ofertas"]
        lineas += [f"## 2. Ofertas (próximos {co['meses_adelante']} meses, estadía {co['estadia_dias']} días, "
                   f"≥{co['porcentaje_bajo_promedio']}% bajo el promedio)", "",
                   f"Fechas de salida revisadas en esta corrida: {len({f['ida'] for f in filas})}.", ""]
        if ofertas:
            for f, prom, fuente in sorted(ofertas, key=lambda x: x[0]["total"] / x[1]):
                lineas.append(f"- {fmt(f)} — {round((1 - f['total'] / prom) * 100)}% bajo "
                              f"{fuente} (USD {round(prom)})")
        else:
            lineas.append("No apareció ninguna oferta en esta corrida.")
        if filas:
            lineas += ["", "**Más baratos de la corrida:**"]
            lineas += [f"- {fmt(f)}" for f in sorted(filas, key=lambda f: f["total"])[:5]]
        lineas.append("")
        print(f"OFERTAS={len(ofertas)}")

    guardar(todas)
    RESUMEN.write_text("\n".join(lineas), encoding="utf-8")
    print("\n".join(lineas))
    print(f"CONSULTAS_OK={len(todas)}")


if __name__ == "__main__":
    main()
