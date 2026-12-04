# vuelos-baratos — Aéreos baratos a Brasil

Búsqueda periódica en Google Flights (librería `fast-flights`), corre como tarea programada
en la nube cada 3 días y avisa al celular. Todo se configura en `config.json`.

## Pedido del usuario (29/11/2026)
- 2 adultos, ida y vuelta, desde **Buenos Aires (BUE = Ezeiza + Aeroparque)** y **Rosario (ROS)**
  a varias ciudades de Brasil (RIO, SAO, FLN, SSA, REC, NAT, MCZ, FOR, BPS).
  Porto Seguro (BPS) agregado el 29/11/2026 a pedido del usuario.
- **Búsqueda 1 – fechas fijas:** ida 24/01/2027, vuelta 06/02/2027 (~14 días), ±1 día.
- **Búsqueda 2 – ofertas:** salidas en los próximos 6 meses (cada 7 días, estadía 14 días).
  Oferta = costo total ≥ 20 % debajo del promedio histórico de la ruta.
- Costo total: precio con tasas y **equipaje de mano mínimo**; valija despachada opcional.
- **Percepción RG 5617 = 0**: el usuario paga el resumen de la tarjeta con dólares propios,
  así que no se le cobra. Si alguna vez paga en pesos, poner `percepcion_ganancias: 0.30`
  (se calcula sobre precio − tasas estimadas de USD 66 por pasajero: TUA 57 + seguridad 9).
- Cada 3 días; avisar al celular solo si hay ofertas.

## Cómo funciona
- `python buscar_vuelos.py [fijas|ofertas|todo]`. Requiere `pip install fast-flights`
  y acceso a `www.google.com` (ya agregado al entorno de la nube "cloud").
- Resultado: `datos/ultimo_resumen.md` y una fila por consulta (la de menor costo total)
  en `datos/historial.csv`, que es la base del "promedio histórico".
- Mientras una ruta tenga menos de 3 observaciones en los últimos 120 días, la oferta se
  compara contra la mediana de la corrida actual.
- Las fechas de la búsqueda 2 rotan en 3 partes (según el día) para no hacer demasiadas
  consultas por corrida: el rango completo se cubre cada ~3 corridas.
- Corrida completa ≈ 325 consultas. La primera tardó 32 min (antes de dejar de reintentar
  rutas sin vuelos); ahora debería rondar 10–15 min.
- Desde Rosario Google casi no arma itinerarios a Brasil (sin resultados para SAO, SSA, REC,
  NAT, MCZ, FOR); sí hay a RIO y FLN.
- Las escalas del resumen son las del tramo de ida.
- Primera corrida (29/11/2026): mejor fechas fijas BUE→FLN Gol USD 721 (2 pax), 25/1–6/2.

## Datos verificados en las pruebas
- El precio de Google es el **total para todos los pasajeros**, con tasas.
- `carry_on_bags=1` sí suma el equipaje de mano (ej. JetSMART pasó de USD 1170 a 1561 para 2).
- `checked_bags` **no cambia el precio** (Google lo ignora con esta librería). Por eso la
  valija se suma desde `valija_despachada_usd_por_tramo` en `config.json`, que está vacía
  (null): no se encontraron tarifas oficiales confiables. Completar si el usuario las pasa.
- El parser de fast-flights fallaba con toda la consulta si un itinerario venía sin precio
  (IndexError; pasaba siempre con BUE-SLA). `leer_respuesta()` reemplaza ese parser y saltea
  esos itinerarios. Página incompleta (AttributeError) → 3 reintentos. Respuesta vacía → 1 reintento
  (a veces es falla momentánea: BUE-BPS dio vacío y luego 9 resultados); si se repite, [].
- Búsqueda puntual 29/11/2026 a Salta (SLA), 24/1–6/2, 2 pax con mano: BUE→SLA Aerolíneas
  USD 252 / ARS 402.237 (fechas exactas); JetSMART USD 227 / ARS 362.261 (23/1 o 25/1 a 5/2).
  Desde ROS, Google no muestra vuelos a SLA. El usuario tiene 6000 millas Aerolíneas Plus.

## Tarea programada
- "Vuelos baratos a Brasil" (id `trig_016pdyVHziWK3y4f8sKMZM97`), cron
  `CRON_TZ=America/Argentina/Buenos_Aires 36 10 */3 * *` (≈11 h, días 1, 4, 7… del mes).
  Primera corrida: 01/12/2026. Sin conectores (no los necesita). Notificación push activada.
- **Verificar en la primera corrida** que la sesión nueva pueda hacer push a `vuelos-datos`
  (el proxy de git de la nube podría limitarla a su propia rama).
- Corre en una sesión nueva cada 3 días: instala fast-flights, ejecuta el script en la rama
  `vuelos-datos`, hace commit y push de `datos/` a esa rama (es la que guarda el historial)
  y manda notificación si hay ofertas.
- La rama `vuelos-datos` tiene una copia del script: si se cambia el código, actualizar
  también esa rama (merge desde add-readme).

## Búsqueda "como un humano" en las webs de las aerolíneas
El usuario quiere, además de Google Flights, revisar las webs de cada aerolínea que vuela
la ruta (precio final por tarifa, equipaje, promos propias, millas). Desde la nube no se
puede: hay que abrir una sesión **local** en la PC con Chrome + extensión Claude in Chrome
(app de escritorio o `claude --chrome`). El usuario tiene 6000 millas Aerolíneas Plus.

Aerolíneas por ruta (vistas en Google Flights al 29/11/2026; el historial guarda solo la más
barata por consulta, así que puede haber más):
| Ruta | Aerolíneas |
|------|-----------|
| BUE → SLA (Salta) | Aerolíneas Argentinas, JetSMART |
| BUE → FLN | Aerolíneas Argentinas, Gol, JetSMART, LATAM |
| BUE → SAO | Aerolíneas Argentinas, Gol, LATAM |
| BUE → RIO, SSA, REC, NAT, MCZ, FOR | Gol, LATAM |
| ROS → RIO, FLN | Aerolíneas Argentinas, Gol, LATAM (con escala) |

Según prensa (no verificado en las webs): JetSMART vuela además BUE a Río, Natal, Recife,
Maceió y, desde el 05/01/2027, Porto Seguro (en Google, para 24/1–6/2, BPS solo mostró
LATAM y Gol con escala; JetSMART no apareció). Flybondi no
opera Argentina-Brasil en el verano 2026/27 (no apareció en ningún resultado).

## Pendientes
- Cargar precios de valija despachada por aerolínea si se quieren sumar.
- Las tasas de Brasil no están en la estimación (solo afecta si se usa la percepción).
