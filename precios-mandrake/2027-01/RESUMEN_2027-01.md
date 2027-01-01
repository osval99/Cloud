# Actualización de precios 2027-01 (corrida del 1/1/2027, 14:30–16:45)

## Estado: **CARGADO EN FIERRO** (7 tandas) — quedan consultas en PENDIENTES_2027-01.xlsx
La corrida automática del 31/12 había fallado por `token.json` vencido; el 1/1 el token ya estaba reautorizado y se hizo todo.

## Mails y listas
- 32 mails con "PRECIOS PARA ACTUALIZAR". 33 listas procesadas con `agente2.py --auto` en una pasada (fuentes en `2027-01/fuentes/`,
  las procesadas en `2027-01/proc/`): Edelvives (solo LITERATURA; EDUCACION conserva precio), PRH Labati (solo hoja "Plantilla"),
  Carbono, Urano (col. "PVP definitivo desde 1/1"), Yump, Riverside, Grupal (adjunto Navarro + link), B&R (2), Colibrí Viajera, WHR,
  EDAF, Continente, La Parte Maldita (Legión), Big Sur, Herramienta, Ossanna, Galerna (solo Unificado), Ciraolo (3), Akal (lista de
  Facturación), Colihue (xlsx + Navarro), Navarro Asunto Impreso, Baltasara.
- Por link: Amorrortu (xlsx), Grupal (lista completa), Jerez Editores (Parramon, Monsa, Paidotribo).
- Cuerpo del mail: Planeta "Títulos que modifican el precio" (10 títulos).
- No se usaron: Akal "PLANTILLA FORMULAS" de J. Ramos (planilla interna con ~27 precios distintos; se usó la oficial de Facturación),
  Galerna por editorial (duplicados del Unificado), Riverside reenviado (idéntico), Colihue csv/pdf y Ciraolo zip (duplicados).
- Librum "Promos nov-dic" (repetido): las colecciones Mi mejor amigo es… y Lego construye y pega **vuelven al precio habitual**
  ($34.900 / $51.900) → se cargaron esos 10 a precio normal (origen "Librum: vuelve al precio habitual").

## Resultado
- `RESULTADO_FINAL_2027-01.csv`: 32.210 precios (ISBN único, precio más alto). `ISBN_INVALIDOS_2027-01.xlsx`: 772 filas (Paidotribo 562 sin ISBN válido, etc.).
- `solo_cambios.py`: 27.316 nuevos o con precio distinto → 6 tandas (`~/fierro-claude/importaciones/precios_2027-01/`); 4 de > $500.000 apartados → tandas de 4.553.
- **Fierro (LISTA MOSTRADOR, LINEA)**: tandas 1-6: 16.481 vinculadas, **15.214 precios aplicados**; verificados 4/4 en cada tanda (24/24).
  Quitados de la grilla: 140 subas > 50 %, 226 bajas/sin precio (y los ceros). Tanda 7 (78 en la grilla): 55 precios de promoción + 34 bajas < 5 %
  (normales), aplicados sin quitar bajas; verificados 6/6.
- La carga falló al principio porque el ícono "Importar precios" cambió de lugar (ahora (813,46), antes (778,46)): corregido en `cargar_fierro.py`.
  Y Fierro pidió reconectar (Sí). `FALLIDAS_precios_2027-01.txt` quedó con ese intento viejo; las 7 tandas están OK.

## Promociones (`PROMOCIONES_2027-01.xlsx`)
- Precio de promoción cargado: Urano "Lecturas de verano" 50 títulos a $19.000 (desde 1/1; ene-mar); La Parte Maldita "Promo especial" 5 títulos.
- Ofertas no-precio (se cargó el precio regular): Librum 2x1 (Marvel guía de personajes ×4, Anne ×4) y libro de regalo "Cuentos ilustrados" (3 títulos),
  hasta el 28/2/2027; La Parte Maldita "Promoción x cantidad" (6). Continente recuerda el listado "Títulos Outlet" (descuento a conversar).
- **Mail de promociones enviado el 1/1** a mandrake.dis, mandrakelibros y Hola.mandrakelibros (asunto "Libros en promoción – enero 2027").

## Pendientes (`PENDIENTES_2027-01.xlsx`)
- Hoja 1 (20): 4 precios > $500.000 (WHR ×2, Akal 1.079.800, Amorrortu Freud O.C. 1.133.950), 14 Urano OUTLET a $14.000 (bajas fuertes, no se sabe si son promo),
  código falso de EDAF "OFERTAS 6" (9780000000002) y la consulta por los dos archivos de Akal.
- Hoja "Quitados en Fierro" (305): 140 subas > 50 %, 163 bajas que no son promoción, 2 sin precio en Fierro. Por proveedor: Grupal 115, Urano 62+,
  Asunto Impreso 34, EDAF 27, Continente 22, Edelvives 16, Herramienta 11, Ciraolo 10, Akal 10, Planeta 8, WHR 8, Ossanna 6, otros.

## Gmail
- 12 mensajes → **Resuelto** (sin "PRECIOS PARA ACTUALIZAR"): Colihue ×2, Big Sur, Legión, Jerez, B&R, Librum, Riverside ×2, Carbono, PRH, Ciraolo 29/12.
- Quedan 20 con la etiqueta: los que tienen filas en PENDIENTES (Grupal ×2, Urano ×2, Edelvives, Continente, Herramienta, Ciraolo 30/12, Akal ×2, Planeta,
  WHR, Ossanna, Yump, Colibrí, Galerna, Baltasara, Asunto Impreso, EDAF, Amorrortu).

## Sin cargar
- Periférica de enero (no manda mail): falta bajar `laperiferica.com.ar/catalogo.xls` y cargarlo.
- No existía RESPUESTAS_2027-01.md (paso 11: nada que aplicar).
