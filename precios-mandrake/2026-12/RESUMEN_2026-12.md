# Actualización de precios 2026-12 (corrida adelantada 30/11/2026)

## Estado: **CARGADO EN FIERRO** (15/15 tandas, 30/11/2026)
Primera corrida sin consola en la PC; la carga se hizo después en la PC Linux con `cargar_tandas.py` (ver "Carga en Fierro").

## Mails y listas
- 30 hilos con la etiqueta "PRECIOS PARA ACTUALIZAR". Se procesaron 21 listas adjuntas (agente2.py --auto, una pasada):
  Carbono (2), Ciraolo (consolidado + EDUNGS), Quipu, Colibrí Viajera, Blatt & Ríos (2), Big Sur, J. Ossanna, Continente,
  Riverside, Grupo Planeta, El Ateneo (lista de ERRATAS que reemplaza a las anteriores), Gárgola-OVNI, Librum,
  Herramienta, 6 de Enero/La Cebra, Entropía, WHR, Galerna (solo el Unificado, según aviso del proveedor).
- Fe de erratas en cuerpo de mail incorporadas: Librum (2 títulos Catapulta), La Coop (Aguas turbias $28.000).
- Ossanna: "Precio ambiguo" en agente2 → se usó "Nvo. Precio" (regla: PVP nuevo).
- El Ateneo: 7 precios < $1.000 (descatalogados) no se cargan, según regla.
- Sin lista adjunta (pendientes): Siglo XXI y Abrazandocuentos (solo link).

## Resultado
- RESULTADO_FINAL_2026-12.csv: **76.813 precios** (ISBN único, precio más alto), de los cuales **47 de promoción** (El Ateneo "Promo Nov-Dic 2026").
- Las 16 tandas originales quedaron en `sin_filtrar/`. Se rearmaron sin los precios < $1.000
  (`~/fierro-claude/importaciones/precios_dic2026/EXCLUIDOS_precio_menor_1000.xlsx`): **15 tandas, 71.993 filas**
  (`carga_parte01..15.csv` = `precios_dic2026_tanda1..15.csv`).
- ISBN_INVALIDOS_2107.xlsx: 1.521 filas. DUDAS_2107.xlsx: 6 (hojas vacías + Ossanna, resuelto).

## Promociones
- 47 con precio promo (El Ateneo, vigencia Nov-Dic 2026). Precio regular: no informado en la lista.
- Oferta no-precio: Continente "Títulos Outlet" (descuento a conversar con el vendedor).

## Pendientes: 27 filas + 5 consultas generales (PENDIENTES_2026-12.xlsx)

  15 Big Sur/Ossanna con bajas o subas > 50%; 1 El Ateneo "Promo Noviembre 2026".
- Más la hoja **"Quitados en Fierro"** (393 filas, ver abajo), agregada con `herramientas/pendientes_quitados.py`.

## Mail de promociones
- Enviado 30/11 a mandrake.dis, mandrakelibros y Hola.mandrakelibros, con PROMOCIONES_2026-12.xlsx adjunto.

## Gmail
- 30/11: pasaron a **Resuelto** (y sin "PRECIOS PARA ACTUALIZAR") los 4 hilos cargados completos y sin pendientes:
  Blatt & Ríos (reenvío, 2 listas), Entropía, Carbono 30/11 (0Carbono Precios DIC; el mail también pide las ventas de
  noviembre, eso sigue aparte) y la fe de erratas de La Coop (Aguas turbias no está en Fierro como LINEA).
- Quedan con la etiqueta los 26 restantes: tienen filas en PENDIENTES (hoja 1 o "Quitados en Fierro"), no traen lista
  (Siglo XXI ×2, Abrazandocuentos) o no son listas (Continente "Metadatos ECO647").
  El Ateneo (3 hilos) tiene solo 1 pendiente (Vuelta al mundo en 80 días, ¿promo noviembre?).
- `token.json` venció (invalid_grant): las etiquetas se cambiaron con el conector de Gmail. Hay que reautorizarlo.

## Carga en Fierro (30/11/2026, LISTA MOSTRADOR, filtro LINEA)
- `cargar_tandas.py` sobre `~/fierro-claude/importaciones/precios_dic2026/`. Tandas 1-14 cargadas entre las 18:48 y las
  21:15; la corrida se cortó en la 15 (grilla abierta sin aplicar, "El final no quedó seleccionado"). Retomada a las 23:42:
  grilla descartada y tanda 15 recargada y aplicada (798 filas, 23:47). No hubo FALLIDAS.
- Las tandas 3, 6, 10, 11 y 12 fallaron en el primer intento y se completaron en el reintento o a mano.
- **35.689 filas vinculadas** a fichas LINEA (36.304 no vinculadas: libro inexistente o no LINEA, en
  `errores_precios_dic2026_tandaN.csv`). Las de 0 % se quitaron antes de aplicar.
- **Quitados (no aplicados), 393**: 172 subas > 50 %, 221 bajas, 4 sin precio en Fierro → `QUITADOS_precios_dic2026.csv`
  y hoja **"Quitados en Fierro"** de PENDIENTES_2026-12.xlsx. Por lista: WHR 60, Librum 54, Riverside 53, Ciraolo 51 +
  EDUNGS 32, Continente 44, Gárgola 34, Galerna 19, Colibrí 18, Planeta 14 (todas bajas), La Cebra 13, Big Sur 3,
  Ossanna 1, Herramienta 1.
- **Verificación**: 60 ISBN al azar (4 por tanda, `VERIFICACION_precios_dic2026.csv`) + 12 con cambio real en las tandas
  que fallaron (1, 3, 6, 10, 11, 12, 15) + 2 quitados (siguen con el precio viejo): todo bien. Los 3 "DISTINTO" del
  archivo son falsos: dos por ISBN-10 con el precio correcto y 9789507540417, que tiene 2 fichas (la LINEA quedó en $40.990).

## 1/12/2026
- Carbono-Leteo: Osvaldo confirmó que la columna "PVP NOV" es el precio correcto. Los 10 cargados como tanda 16
  (`precios_dic2026_tanda16.csv`): 10 vinculados, subas de 10 a 12 %, aplicados y verificados 10/10.
  Se sacaron de PENDIENTES. Hilo Carbono 19/11 → Resuelto (quedan 25 con la etiqueta).
- Quipu "EN DISTRIBUCIÓN" (Pocket, lista de junio, $5.500/$5.000): no se carga. 14 de los 15 no existen en Fierro y
  El desertor ya está a $5.500. Los Caídos del Mapa normales están en la hoja "PVP DICIEMBRE 2026" a $25.100 y ya se
  cargaron (tanda 6; verificado en Fierro). Filas sacadas de PENDIENTES; los 2 hilos de Quipu → Resuelto (quedan 23).
- Precios > $500.000 (Riverside 104, WHR 4, Continente 1): Osvaldo confirmó que son correctos. Tanda 17 (109 filas):
  73 vinculadas, subas de 2,9 % a 7,3 %, aplicadas; verificadas 6/6. Sacadas de PENDIENTES. Riverside, WHR y Continente
  siguen con la etiqueta por sus filas en "Quitados en Fierro".
- Precios < $1.000 confirmados (tanda 18, cargada en el Fierro de la pantalla :6): los 2 de Continente ya tenían ese
  precio (0 %) y el de Ciraolo (9789503902196, $960) no está en Fierro como LINEA. No se aplicó nada; sacados de PENDIENTES.
- **Tanda 19** (Osvaldo: "todos esos precios están bien"): los 22 de la hoja 1 con precio (Big Sur 18, Ossanna 3, El Ateneo
  promo 1) + los 393 de "Quitados en Fierro" = 415 (3 ISBN-10 leídos de la grilla pasados a 13). Cargada en el Fierro de
  la pantalla :6: 413 filas en la grilla, 4 no vinculadas; aplicada y verificada 8/8. PENDIENTES queda con las 5 consultas
  generales (sin precio); la hoja de quitados se renombró "Quitados (cargados 1-12)".
- Gmail 1/12: 19 hilos más → Resuelto (Riverside, Herramienta, La Cebra, Ciraolo ×2, Ossanna, Colibrí ×2, Planeta, Big Sur,
  WHR, El Ateneo ×3, Continente circular, Gárgola, Librum ×2, Galerna). Quedan 9 con la etiqueta: Siglo XXI ×4 (por link
  y fe de erratas), Abrazandocuentos (por link), Continente Metadatos (no es lista) y 3 que llegaron el 1/12 sin procesar:
  PRH Labati "Cambio PVP 1-12", Navarro "Promoción Oráculos y Tarots" y La Coop "Novedades + Cambio de precios".

## Mails del 1/12 (PRH Labati, Navarro tarots/oráculos, La Coop + Partícula) → `precios_dic2026_b/`
- Adjuntos en `2026-12/fuentes_1dic/`. `RESULTADO_FINAL_2026-12_1dic.csv`: 13.112 precios (PRH "PVP Nuevo" solo filas
  CAMBIO; Navarro hoja "Tarot y Oráculos" col. PVP; La Coop "Precio 1"; Partícula "PVP DIC"). `ISBN_INVALIDOS_1dic.xlsx`: 105.
- 27 de PRH < $1.000: después Osvaldo pidió cargarlos → tanda 6: 20 vinculados (varios de $35 a $499), aplicados, verificados 3/3.
- Tandas 1-3 (PRH + La Coop, 12.297) con `cargar_tandas.py` en `:6`: aplicadas, 72 quitados (22 subas > 50 %, 50 bajas).
  Tanda 4 (Navarro, baja de precios = promo, 787): 552 vinculadas, aplicadas todas sin quitar bajas.
  Tanda 5: los 72 quitados menos 13 de Bluey (PRH) que Osvaldo dijo NO cargar → 59 aplicados, verificados 4/4.
  Los 13 de Bluey quedan en PENDIENTES, hoja "Bluey PRH (no cargar)". Los 3 hilos → Resuelto.

## Listas por link + Ciraolo + Periférica (1-2/12) → `precios_dic2026_c/`
- Siglo XXI (lista de la fe de erratas) y Abrazandocuentos bajados de sus links (`2026-12/links_1dic/`). La tanda final la
  armó otra sesión: Ciraolo (mail 1/12) + Siglo XXI + Periférica diciembre, 1.718 precios; Abrazandocuentos descartado.
- Tanda 1: 1.467 vinculadas, 15 subas > 50 % y 772 ceros/bajas quitados → 680 aplicados (4/4 verificados).
  Tanda 2 = bajas chicas < 5 % (385): aplicadas (4/4). Sin aplicar: 21 en `QUITADOS_precios_dic2026_c_con_proveedor.csv`.

## 2/12/2026 — Ciraolo II, Siglo XXI (fe de erratas) y La Periférica → `precios_dic2026_c/`
- Fuentes en `2026-12/fuentes_1dic_b/`. Siglo XXI: vale la lista de la **fe de erratas** (`...pesos-1.xlsx`, 662 precios
  distintos de la primera). La sábana "(AUMENTO DE PRECIOS)" trae los precios de la primera lista: **no se carga**
  (`fuentes_1dic_b/no_cargar/`). Ciraolo coincide con Siglo XXI en los 541 que comparten. Periférica: catálogo de diciembre.
- Abrazandocuentos: descartada por Osvaldo (archivo en `Descartados/`, hilo → Resuelto).
- 4.601 precios, 2.883 ya cargados igual → tanda 1 (1.718): 680 aplicados; tanda 2 = bajas < 5 % (385) aplicadas.
  Verificado 8/8. La carga la terminó la sesión "Cargá en Fierro las 16 tandas" en `:6` (chocamos en la pantalla).
- Los 21 quitados (Periférica 18, Ciraolo 3; subas > 50 % y bajas > 5 %) los confirmó Osvaldo el 2/12 → tanda 3, aplicados y verificados 21/21.
- Los 5 hilos (Ciraolo, Siglo XXI ×4) → Resuelto. Queda solo Continente Metadatos (no es lista).

## 2/12/2026 — Ossanna, Libros Silvestres → `precios_dic2026_d/`
- Lista con "Precio" y "Nvo Precio" (vale el nuevo); fuentes en `2026-12/fuentes_2dic/`. 68 ISBN (Paren de pisar a ese gato
  trae dos pegados: 9789873399206 y 9789874659378). Dos tapa dura sin ISBN, no cargadas.
- Aplicados y verificados: Los Raros $28.000, Qué es la poesía $19.500 y, confirmadas por Osvaldo, Los Raros vol. II $24.000 y
  Paren de pisar a ese gato $22.000. El resto ya estaba igual; 11 no están como LINEA. Hilo → Resuelto.
- `cargar_tandas.py` falló en esta tanda chica (OCR del final de la grilla): se cargaron tandas 2 y 3 sin quitar filas.
- 3/12: Osvaldo confirmó los 21 quitados (Ciraolo 3, Periférica 18) → tanda 3: 21 aplicados, verificados 21/21.
  Regla nueva: Siglo XXI y Capital Intelectual solo de la lista del editor. Los 1.040 precios de esas editoriales ya
  aplicados en las tandas 1-2 coinciden con la lista de Siglo XXI: nada que corregir.
- Ojo: el 3/12 otra sesión dejó `dir.txt` en `precios_dic2026_d` y se re-aplicó su tanda 3 (2 precios de Libros Silvestres
  del 2/12, sin cambios). Antes de cargar, revisar siempre `/tmp/fierro_tandas/dir.txt`.
