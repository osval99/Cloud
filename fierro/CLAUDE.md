# Fierro — librería La Mandrágora

Carpeta de trabajo para operar el ERP **Fierro** (proveedor q123 / Lambda Sistemas) de la librería.
Fierro es un cliente de escritorio (Python/wx) sin API: se maneja por pantalla con `cu.py`.

**Ubicación**: los scripts y este archivo están versionados en `Cloud/fierro/` (repo osval99/cloud). La carpeta de
trabajo sigue siendo `~/fierro-claude/` (PC Linux), que tiene **enlaces simbólicos** a estos archivos más los datos
no versionados (`capturas/`, `exportaciones/`, `facturas/`, `importaciones/`, `novedades/`, `pedidos/`, `logs/`).
Editar siempre en `Cloud/fierro/` (o por el enlace) y subir los cambios al repo.

## Reglas del usuario (obligatorias)

- **Sucursal: solo La Mandrágora.** Prescindir de DISTRIBUIDORA y LIBRERIA.
- **El login de Fierro lo hace siempre el usuario.** Nunca escribir usuario ni clave.
- **No confirmar, guardar ni enviar pedidos** (ni modificar datos en Fierro) sin el visto bueno explícito del usuario. Consultar, buscar y exportar sí se puede.
- **Nunca buscar sin filtro de fecha**: Fierro avisa "Búsqueda sin filtros" porque traería todo el histórico y puede colgarse. Ese aviso sale en blanco en las capturas y Escape no lo cierra: pedirle al usuario que lo cierre.
- **No clicar íconos de la barra sin leer antes su descripción**: en Catálogo > Libros están "Eliminar el libro seleccionado" y "Desactivar libros". Preferir los menús (Ventana Activa, etc.).
- Solo una sesión de Claude maneja Fierro a la vez (hay una sola pantalla virtual).

## fierro-cli y Cruz (Fierro 1.70.1, desde el 9/12/2026)

- **`/opt/bin/fierro-cli`** consulta Fierro directo, sin pantalla. Login hecho por el usuario (`fierro-cli config login`,
  guardado en `~/.config/fierro/config.yaml`: usuario OS, sucursal SUC3 = La Mandrágora). Skill `fierro-cli` instalada en
  `~/.claude/skills/fierro-cli` (leer sus `references/`). **Preferirlo a `cu.py` para consultas**; para escribir solo existe
  `packet create`, y cualquier escritura sigue necesitando el visto bueno del usuario.
- Probado: `fierro-cli book search --identifier <ISBN> --output json` (id, stock_current, precio);
  `book get <id> --columns 'sales_between_dates={"fromDate":"2026-11-09","toDate":"2026-12-09"}'` → `columns` (sin sucursal
  da el total de todas); `buy bill search --identifier "B 00028-00046608"` (estado, importe). Correr con `cd /tmp`.
- **Cruz** = chat de IA dentro de Fierro (ícono azul de la barra). Usa el Claude Code del usuario (login aparte del de Claude
  Desktop: `~/.config/Claude/claude-code/<ver>/…/claude auth login`). "Entorno de Cruz" = solo herramientas de Fierro; por
  debajo corre `fierro-cli` y pide aprobación para comandos que no reconoce (esas aprobaciones las da el usuario).

## Arranque: pantalla virtual dedicada

Fierro se abre en una pantalla virtual propia (Xephyr `:5`, 1340×690) para no tocar el escritorio del usuario:

1. `./iniciar_fierro.sh` — abre la ventana "Fierro (Claude)" y Fierro adentro (teclado en español).
2. Si dice **FALTA LOGIN**, pedirle al usuario que inicie sesión en esa ventana y esperar.
3. `./iniciar_fierro.sh ajustar` — estira Fierro a toda la pantalla (no hay gestor de ventanas).

## Herramienta `cu.py`

Ejecutar siempre como `python3 -I cu.py …` desde `~/fierro-claude` (trabaja en `:5`; otra pantalla: `python3 -I cu.py --display :7 …`):

- `shot [salida.png] [x0 y0 x1 y1]` → captura (por defecto `capturas/pantalla.png`); mirarla con Read.
- `click X Y [botón] [veces]` (botón 3 = derecho), `move X Y`, `scroll X Y up|down [n]`
- `type "texto"` (acentos ok), `key Return Escape Down ctrl+b …`
- `fit <id>` estira una ventana a la pantalla; `shotwin <id>` captura una ventana.
- **Alt trabada**: `click`/`move`/`type`/`key`/`scroll` sueltan solos Alt/Ctrl/Shift trabadas antes de actuar (solo en `:5`/`:6`); `soltar` lo hace a mano. Para Ctrl+clic con Ctrl apretado aparte: `CU_NO_SOLTAR=1`.
- Ids de ventanas: `python3 -I cu.py [--display :7] ventanas` (lista Fierro/evince).

Consejos:
- **Capturar antes de cada clic** y verificar después. Recortar las capturas a la zona que importa.
- En menús y listas el teclado (Down/Right/Escape) es más fiable que el mouse.
- En listas, la búsqueda por escritura se corta en espacios y acentos: escribir solo la primera palabra y bajar con Down.
- Campos de fecha (máscara dd/mm/aaaa): clic, `key Home`, escribir los 8 dígitos.
- En Facturas de compra, el filtro **Número** busca en todas las sucursales (el combo Sucursal no lo limita).
- El botón Buscar a veces no responde: usar **Ctrl+B** (Ventana Activa > Herramientas de búsqueda > Búsqueda).
- Diálogos más grandes que la pantalla (ej. "Guardar como..."): `fit <id>` y escribir la ruta completa en "Nombre".

## Fierro: dónde está cada cosa

- **Catálogo > Libros** (Ctrl+L). La lista de la barra elige el panel de filtros; el panel **"Ventas"** = "Vendido entre fechas" + Sucursal + Consignados/No consignados ("Consignados" exige cliente: usar "Todos").
- **Columnas**: clic derecho en los encabezados → "Vistas personalizadas" / "Personalizar vista actual".
- **Vista "Reposicion"** (la última de la lista): ISBN, Título, Autor, Editorial, Proveedor Principal, Precio, Stock (esta suc.), Ventas en el periodo, Días con stock en el periodo, Cant. Pedida (esta suc.), Consignado, Firme, Fecha últ. venta, Fecha últ. compra, Carácter.
- **"Días con stock en el periodo"**: Fierro reconstruye el stock diario y cuenta los días con stock > 0 en la sucursal elegida. Requiere fechas; solo lista libros con ≥ 1 venta en el período.
- **Carácter** de los libros: LINEA, OFERTA!, USADO, OUTLET (y algunos sueltos).
- **Límite de resultados**: clic derecho sobre el Total o Ventana Activa > Herramientas de búsqueda > Límite de la búsqueda. Usar "Sin límite" (3 meses ≈ 5000 títulos, ~2 min de búsqueda).
- **Exportar**: Ventana Activa > Exportar resultados > "Planilla CSV" > Aceptar > (esperar; ~5000 filas ≈ 17 min) > "Guardar en un archivo" > ruta en `exportaciones/`.
- **Compras > Pedidos**: Pedidos, Pedidos de Baja, Sugerencias de compras (lista manual de los vendedores, no calcula), Generación de Pedidos (y a múltiples proveedores / por lote).
- **Compras > Reportes**: Consignaciones, Saldos cta. cte., Libro IVA Compras, Pedidos Pendientes…
- **Stock > Reportes**: Stock, Control de stock entre fechas, Kardex, Ingresos de mercadería, Tomas de inventario…
- **Ventas > Reportes**: Venta entre fechas, Ventas por período (por libro / por cliente), Análisis de la librería (Rentabilidad, Ventas por hora), Reporte de cajas…
- Manual: https://soporte.fierro.com.ar/portal/es/kb/fierro (leerlo con el navegador integrado).
- "Fierro acceso a datos": servicio pago de réplica SQL de solo lectura. Si el usuario lo contrata, reemplaza el manejo por pantalla para consultas.

## Reposición de libros

Método acordado con el usuario (comando `/reposicion`):

- Solo carácter **LINEA**, sucursal La Mandrágora; entran los libros con al menos 1 venta en los **últimos 3 meses**.
- **Reglas vigentes (usuario, 16/12/2026)**:
  1. **Ventanas de 3, 6 y 12 meses**: en cada una velocidad usada = confianza × (operaciones ÷ días con stock) + (1 − confianza) ×
     operaciones ÷ días de la ventana, con confianza = días con stock ÷ (días con stock + 15) (stock negativo → confianza 0).
     Velocidad final = promedio ponderado con peso **50 % / 30 % / 20 %** (recencia) **× la confianza de cada ventana** (una ventana
     con casi nada de stock pesa poco). Hay columna **Tendencia** (3m contra 12m; "poca venta" si hubo < 3 operaciones en el año).
  2. Necesidad = velocidad final × (**90 días de cobertura + 10 de demora**; la demora es supuesto). A pedir = necesidad − stock −
     cantidad ya pedida, **redondeado al entero más cercano** (0,2 → 0; no hacia arriba).
  3. **Ventas = operaciones** (días distintos con venta), no ejemplares.
  4. **Una sola operación en 12 meses → mantener 1 ejemplar.** Libro con ventas y **stock ≤ 0** → que queden **al menos 2**.
  5. **Pocos días con stock (< 60 en 12 meses)**: la venta puede deberse a que no hubo stock. Si se vendió **dentro de los 30 días
     de haber ingresado** (ingreso = último movimiento de entrada de stock anterior a la venta) → **mínimo 2**; si no → **solo 1**
     (con 2 o más operaciones: máx(proyección, 2) si fue rápida, máx(1, proyección) si no).
  6. **"Consignado" no es stock**: es independiente (puede haber más si hay firme + consignado, o menos si se vendió y falta la factura
     de baja). **Nunca descontarlo ni usarlo** para decidir cuánto pedir.
  7. Cantidad pedida: solo se descuenta lo pendiente de pedidos **enviados** (nota "Enviado el dd-mm-aaaa") de los últimos 30 días
     **sin ninguna entrega**. Un pedido guardado y no enviado no cuenta; si ya llegó un remito, lo que faltó no se descuenta.
     Los pedidos pendientes viejos (p. ej. de 2024) que avisa Fierro al guardar se ignoran: contestar Sí.
  8. Stock negativo → promedio del período y marcar "Revisar". Se excluyen sin ISBN, usados, gift cards, bolsas.
- **Un pedido guardado se puede modificar** (corrección del usuario, 16/12/2026): antes de eliminarlo y rehacerlo, ver si alcanza con modificarlo.
- **Con fierro-cli (preferido)**: `python3 -I reposicion_cli.py --desde dd/mm/aaaa --hasta dd/mm/aaaa [--proveedor san]
  [--paquete]` → trae todo sin pantalla, cuenta operaciones, arma `exportaciones/reposicion_cli_…csv`, corre
  `reposicion.py` → `pedidos/reposicion_<prov>_<fecha>_detalle.xlsx` y con `--paquete` crea el paquete (tipo Grupos).
  Santillana (47 títulos) tardó 19 s. Primera prueba: paquete **24726** "Reposición Santillana 09-12-2026 (v2)"
  (20 títulos, 52 ej.); el 24725 es la versión vieja (por ejemplares).
- **Pedido a partir del paquete**: Compras > Pedidos > Pedidos > Ctrl+N, proveedor + Tab, Tipo, Ventana Activa >
  **Agregar paquete** (tildar "Los últimos días" + nombre, Buscar, elegir, Aceptar) → **"Solo cantidades"** (precios del
  proveedor). **Planeta (`PLA`), PRH (`SUD`) y Santillana (`san`/`gs`) se piden con Sucursal LIBRERIA** (CUIT OS),
  porque después se reconsignan a La Mandrágora (ver "Remitos de consignación… LIBRERIA → La Mandrágora"); el resto, La
  Mandrágora. Corrección del usuario, 09/12/2026.
- Con exportación de pantalla: `python3 -I reposicion.py exportaciones/<archivo>.csv --desde dd/mm/aaaa --hasta dd/mm/aaaa`
  (sin columna Operaciones cuenta ejemplares).

## Reposición del salón (depósito → bibliotecas del salón de ventas)

- Pedido del usuario (15/12/2026): paquete con los libros **vendidos en mostrador** desde una fecha que **todavía tienen stock**.
- **Siempre 1 ejemplar por libro** (se repone para que el libro vuelva al salón; no se usan las cantidades vendidas).
- Mostrador = puntos de venta **0002 Mostrador COOP (código 26)**, **0003 Mayorista COOP (28)** y **Interno cooperativa (30)**,
  sucursal La Mandrágora (SUC3), facturas no anuladas. **No** el 0001 FC ELECTRONICA COOP (19, web/Mercado Libre). **Dos paquetes**: LINEA (carácter 1) y OFERTA!/OUTLET/outlet 1/2 (7, 9, 14). **Sin USADOS** (entran de a un ejemplar, no se reponen). Stock = stock de la sucursal > 0 hoy. No se descuentan NC.
- `python3 -I reposicion_salon.py --desde aaaa-mm-dd --hasta aaaa-mm-dd [--crear]` (sin `--crear` solo deja el CSV en `pedidos/`).
  Paquete tipo 6 (Grupos), renglones en cantidad 1 con el PVP (LISTA MOSTRADOR, lista 5). `packet create` no se puede borrar por CLI: el usuario lo borra
  en Compras > Paquetes si hay que rehacerlo.
- 15/12/2026 (7 al 15/12): paquetes con PVP **24787** línea (128) y **24788** ofertas y outlet (168); los anteriores sin precio (24784, 24785, 24786) ya se borraron.

## Facturas de compra de Penguin Random House

- En Fierro el proveedor es **EDITORIAL SUDAMERICANA** (Compras > Facturas; buscar "random" + fechas).
- Los PDF llegan a mandrake.dis como "Fwd: Comprobante Electrónico 0016B000xxxxx"; se bajan a `facturas/prh/`.
- **Si el domicilio de entrega dice Quilmes** (12 de Octubre 2638, (1879) QUILMES): cargar como **Factura General
  (FG) sin movimiento de stock** (van a un depósito en Quilmes). Modelo: FG B 00016-00080252 y 00016-00080647.
  Criterio del usuario desde el 3/11/2026; no pedir confirmación. Se cargan en la **sucursal DISTRIBUIDORA**
  (excepción a la regla de La Mandrágora; el usuario inicia sesión en esa sucursal).
- Cómo: Facturas de compra > ícono **FG** "Ingresar una factura general". Proveedor `SUD` + Tab (pone letra B),
  Tipo "Factura general", Fecha = fecha de la factura, Vencimiento = el del PDF (60 días), Importe total = total
  del PDF, IVA 0, Descripción `DIS <ejemplares> ej`. Sin formas de pago (queda en cuenta corriente). Aceptar → Sí.
- **Campo Número** (`00000-00000000`): cada tramo se llena como calculadora, de derecha a izquierda. Escribir de a
  **un dígito por vez** (con `type` de varios dígitos se pierden): borrar con Ctrl+A/BackSpace, Home, `0 0 0 1 6`;
  después **clic en el segundo tramo** y escribir `8 1 4 6 2`. Verificar con captura (Home y End).
- Cargada así: FG B 00016-00081462 (24/08/2026, $877.939,70, 46 ej.) el 3/11/2026.
- 20/11/2026 (resumen de cuenta de Camila Andrada): FG B 00016-00081809 ($965.827,50, 50 ej.), 00016-00082548
  ($1.133.520,30, 54 ej.) y 00016-00082964 ($845.053,55, 39 ej.). Quilmes se ve en "Domicilio/Localidad" del PDF.
- **Resumen de cuenta PRH** (Camila Andrada, Cobranzas, imagen adjunta): se paga lo vencido del mes. OP en Compras >
  Órdenes de Pago/Recibos > ícono OP, **Sucursal** según la factura (DISTRIBUIDORA = Quilmes, LIBRERIA = Rosario),
  `SUD` + Enter. Se guardan **sin asignar pagos** si el usuario no da la transferencia.
  Noviembre 2026: FG 81809 (DIS) pagada con OP 4951; **OP 4968** (25/11, LIBRERIA, sin asignar pagos, $7.364.965,50:
  FC 81634, 82441, 82052, 82061). PRH pide $9.299,40 más por la 82441 (crédito CD 526, Pokemon sin remito, a la espera
  de NC): se paga el total de PRH y el sobrante queda a favor en la OP.
  Diciembre 2026 (resumen del 09/12, vence $20.203.380,20): **OP 4993** DISTRIBUIDORA (FG 82548, $1.133.520,30) y
  **OP 4994** LIBRERIA (FC 82975, 82119, 82107: $18.891.314,50 = saldos en Fierro; PRH cobra $19.069.859,90, la
  diferencia son CD 527 $19.799,40 y CD 529 $158.746), las dos sin asignar pagos (14/12/2026).
  **FC B 0016-00082119** cargada el 14/12 por SINLI (mensaje 8428), LIBRERIA, firme, **descuento especial 50 %** con el
  ícono "%+" (SINLI trae 35/40 %), total $7.706.935,50. Por orden del usuario se contestó Sí a "ítems no asignados":
  **CD 529** $158.746 (8 ej. del remito 700165 que tomaron la FC A 81447 —5— y la FC 82975 —3—). El usuario **bloqueó
  el CD 529** (no se borra, para que quede el registro; no va en los resúmenes). La FC B 0016-00083171 (03/12, liquidación
  oct., 908 ej., **55 %** en todos los renglones, $16.409.596,05, vto 02/04/2027; SINLI mensaje 8584, LIBRERIA) **queda sin
  cargar hasta que estén los remitos** (usuario, 14/12/2026): 28 renglones / 71 ej. (~$1.496.893) sin consignación pendiente
  en LIBRERIA, detalle en `facturas/prh/83171 sin remito.csv`; el remito SINLI 0030-00707648 (mensaje 8585) tampoco está.
  Al probarla quedó creado el paquete de pasaje a firme "… 00016-00083171 (Prov: SUD) 03-12-2026" (4 libros).

## Pedidos de RC para PRH (DISTRIBUIDORA): reenvío por mail

- RC manda a mandrake.dis "PEDIDO PARA PRH - ENVIAR A QUILMES" con un Excel (`PEDIDO <ddmmaaaa> PRH.xlsx`) y la
  dirección de Quilmes. Se pasa a **Mariana.Labati@penguinrandomhouse.com** (ejecutiva de cuentas PRH).
- El usuario lo hace con **Reenviar** sobre el mail de RC: asunto `Pedido para distribución - ENVIAR A QUILMES`,
  borra el saludo/firma de RC y el encabezado del reenvío, deja la dirección y "Recibe: Ricardo Cejas…", y pone
  "Hola Mariana. / Te paso un pedido para distribución." … "Besos / os" + firma. Mariana suele preguntar si es firme: sí.
- Con el conector de Gmail, `forward` envía en el acto y no deja cambiar el asunto: en su lugar se baja el adjunto y se
  arma un **borrador** con `create_draft` (mismo texto, `includeSignature`, Excel como referencia `sha256:`). Nunca enviar
  sin el visto bueno del usuario (con su ok, `send_message` con el `draftId`).
- Una vez enviado, poner al mail de RC la etiqueta **Resuelto** (`Label_7027701249900588394`) para saber que ya se pasó.
- 12/11/2026: enviado a Mariana el pedido de RC del 11/11 (`PEDIDO 11112026 PRH.xlsx`); mail de RC marcado Resuelto.

## Pedidos de RC "PEDIDO A FACTURAR - <cliente>" (novedades, no saldos): modelo fijo

- RC manda a mandrake.dis los datos del cliente (razón social, CUIT, IVA, dirección), **Total**, **Ejemplares**,
  **Descuento** y vencimiento (normalmente CONTADO), con un Excel del pedido (los totales siempre coincidieron).
- Criterio del usuario (16/11/2026): **emitir sin preguntar y mandar a RC**. Sucursal **DISTRIBUIDORA** (si :5/:6 están
  en otras sucursales, abrir `:7` "Fierro (Claude 3)"; el usuario se loguea, puede hacerlo desde el celu con AnyDesk).
- Ventas > Facturas de venta > ícono **FG** → Cliente (código + Tab) → **Punto de Venta "14 - Fac. Distribución
  Mayorista"** (Fierro pone FC Electrónica) → Tipo **"Factura con leyenda"** → vencimiento = fecha (contado; lo pone
  solo) → Importe total = Total del mail, IVA 0 → Descripción, una línea:
  `Ejemplares: 8 - Descuento: 40 % - Total: $ 225.120,00` (modelo FG 14-00000455 Bardini).
- Formas de Pago → ícono "Ingresar pago de cuenta corriente" → Aceptar → Aceptar de la factura. Avisos: ARCA "39:
  IMPORTANTE…" (ventana aparte, Aceptar) → ticket de cambio **No** → "¿Desea imprimirla?" **Sí** (abre evince en :7
  con `/tmp/tmpXXXX.pdf`; no se puede cerrar ni matar: bajarlo con `XLowerWindow` vía ctypes).
- Las ventanas de diálogo no se ven en `shot` (sin gestor de ventanas): listarlas con `cu.py ventanas` y usar `shotwin`.
- PDF → `~/fierro-claude/facturas/rc/<Cliente> Factura 14-xxxxxxxx.pdf`. Envío: cargar en `RESPUESTAS` de
  `rc_borradores.py` (id del mail de RC, PDF, texto "Ricardo:\nTe adjunto la factura FG 14-… de <cliente> por $ X.\n
  Abrazo\nOsvaldo") y `python3 -I rc_borradores.py --enviar` (responde en el hilo por SMTP; `--probar` antes).
- Cliente: buscar en Ventas > Clientes por CUIT (con guiones) y por nombre. Si no existe: ícono "Crear un nuevo
  cliente" → Organización (CUIT 30-) o Persona, con cuenta corriente; nombre fantasía, razón social, IVA, CUIT,
  contacto `RC`; domicilio, provincia, localidad, teléfono, mail; Condición Base; Tipo de cliente CLIENTE MAYORISTA;
  grupo GPO.CLIENTES DISTRIBUIDORA. (Regla ARCA de abajo; el 16/11 el usuario autorizó crear sin verificar.)
- 16/11/2026: FG 14-00000461 MATTIA (Mariano Alejandro Mattia, Exento) $225.120, 8 ej.; FG 14-00000462 Le Club
  (cliente nuevo **17750**, LE CLUB de Osvaldo Osorio y Beatriz Leda, CUIT 30-64863692-6, Resp. inscripto, San Martín
  950 Mendoza, **sin verificar en ARCA**) $278.400, 10 ej. Ambas contado, cta. cte., enviadas a RC.
- 27/11/2026: FG 14-00000470 GROV (Groverman Daireaux F, Exento) $1.763.700, 77 ej., contado, enviada a RC.
  Hecha en `:7` (en `:5` había trabajo abierto en La Mandrágora).
- 01/12/2026: FG 14-00000471 **DOCE** (Doce Letras = Benedetti Eduardo Angel, Exento, Salta) $1.005.095, 43 ej., 40 y 45 %,
  **vto 30/12/2026** (no contado: se cambia la fecha de vencimiento), cta. cte., CAE 86485551593651; enviada a RC
  (el `--enviar` pasó tras el "mandalo" del usuario).
  También en `:7`, que hubo que reabrir (Xephyr :7 + `/opt/bin/fierro`) y **pidió la clave**: la cargó el usuario.
- 02/12/2026: FG 14-00000472 **Ludditas** (cliente `11216`, Arenas Cristian Alejandro, Monotributista; buscar por CUIT
  20-30536354-6) $560.340, 21 ej., 40 %, contado (liquidación final feria de Mendoza), cta. cte., CAE 86485779542114;
  enviada a RC. Con la PC conectada por Remote Control (`_host`), en `:7` (Fierro pidió reconectar al servidor: Sí).
- 12/12/2026: FG 14-00000474 Malapalabra $2.001.960, 74 ej., 40 %, contado (CAE 86507491281553); FG 14-00000475 GROV
  $119.700, 5 ej., 40 %, contado (CAE 86507491371010); FG 14-00000476 DOCE $208.450, 10 ej., 45 %, vto 30/12/2026
  (CAE 86507491447739). Todas cta. cte., en `:7`, enviadas a RC. **Nuevo aviso tras el CAE: "¿Desea enviarle al cliente
  la factura por mail?" → No** (botón en 805,425 de :7, igual que el ticket); "imprimirla" → Sí en 905,425.
  Bajar evince: `XLowerWindow` con ctypes (libX11) sobre el id que da `cu.py ventanas`.
- 22/12/2026: FG 14-00000483 GROV (Groverman Daireaux Florencia, Exento) $2.288.520, 98 ej., 40 %, contado, cta. cte., CAE 86519452497904;
  enviada a RC. En `:7` (pidió reconectar: Sí). Tras el CAE: "¿enviar por mail al cliente?" No, ticket No, imprimir Sí.
  Ventanas de diálogo con `ventanas` + `shotwin`. En `rc_borradores.py` dejar en `RESPUESTAS` solo los mails del día (no reenvía, pero evita dudas).
- 29/12/2026: FG 14-00000484 Federico Ariel Gomez Catuogno (`15632`, Monotributista) $3.000.000, 130 ej., 50 %, contado, cta. cte.,
  CAE 86520544915036; enviada a RC. En `:7` (abrió ya logueado en DISTRIBUIDORA).
- `fierro-cli` (skill) **no crea facturas** (`sale bill` solo consulta): sirve para verificar el último número
  (`fierro-cli sale bill search --identifier 14-00000NNN --output json`) antes de emitir.
- Cliente **Persona** (CUIT 20-/27-): el asistente no tiene nombre de fantasía ni contacto (la descripción queda
  "Nombre Apellido"). Pasos: Persona + Con cuenta corriente → nombre, apellido, DNI, IVA, CUIT → dirección → Condición
  Base → límites 0 → Tipo CLIENTE MAYORISTA → grupo GPO.CLIENTES DISTRIBUIDORA → Finish.
- **Vendedor: OSVALDO** en todo cliente nuevo (paso "Datos de distribución"; botón "..." para elegirlo). Pedido del
  usuario, 17/11/2026.
- 17/11/2026: cliente nuevo **17767 KARLOVICH MAXIMILIANO ABEL** (Persona, CUIT 20-34139048-7, DNI 34139048, Resp.
  inscripto según constancia ARCA, Mompox 1710, CP 1134, C.A.B.A.), sin teléfono ni mail.
- 19/11/2026: FG 14-00000464 Malapalabra (`Mala`, Exento, CUIT 30-71677975-7) $1.228.800, 50 ej., 40 %, contado,
  cta. cte., CAE 86473473553462; enviada a RC.
- 19/11/2026 (noche): FG 14-00000465 Manuel Buján (`Runa`, Runa Pacha; ficha Exento aunque RC dice Monotributista)
  $357.597, 16 ej.; FG 14-00000466 Bardini (`Bard`, Fahrenheit Libros) $455.455, 19 ej., 45 %; FG 14-00000467
  Massarino (`MASS`) $191.640, 6 ej. Todas contado, cta. cte., enviadas a RC.
- **El usuario dijo (19/11): "emití y mandá a RC como siempre, no me preguntes más".** Objetivo: Claude hace todo solo.
- **Permisos (01/12/2026)**: en modo **Auto** el clasificador bloqueaba el Aceptar que emite ("Real-World Transactions")
  y el `--enviar`, aun con el ok del usuario; no esquivarlo. El usuario pasó la sesión a **"Aceptar ediciones"**
  (desplegable de modo junto a la caja de texto). Comprobado:
  - Las reglas de `~/fierro-claude/.claude/settings.json` **y de `settings.local.json` no se aplican** a la sesión de la
    nube (probado con reinicio de Claude en la PC: `pdftotext` y `rc_borradores.py` preguntan igual). Solo `python3 -I
    cu.py …` pasa sin preguntar, por un permiso de origen no identificado (quizá un "Permitir siempre" en un aviso).
    Para sumar comandos: que el usuario elija **"Permitir siempre"** cuando aparezca el aviso, si la opción está.
  - Reglas con prefijo de variable (`CU_DISPLAY=:7 python3 …`, `DISPLAY=:7 xwininfo`) **no coinciden nunca**.
  - Una sesión de la nube no puede editar esos archivos: darle al usuario un `cat > … <<'EOF'` para pegar.
  - **Escribir los comandos de a uno y con esas formas exactas** (sin `&&`, sin variables): `python3 -I cu.py --display :7
    click X Y`, `… ventanas` (en vez de xwininfo), `… esperar 2` (en vez de sleep). Probado sin preguntar: `cu.py`.
  - **Pendiente**: ver si el Aceptar que emite pasa sin preguntar (va por `cu.py`). El envío (`rc_borradores.py --enviar`)
    pide aprobación al usuario: avisarle al celular y esperar. Leer el PDF con Read (no `pdftotext`) evita otro aviso.
- **02/12/2026, PC conectada a la sesión de la nube (`_host`)**: en modo Auto se bloquea hasta `cu.py shot`; en "Aceptar
  ediciones" `cu.py` y `ls` dentro del proyecto pasan, pero `cp /tmp/…`, Read/Edit fuera del proyecto y `rc_borradores.py`
  piden aprobación aunque estén en `.claude/settings*.json` del proyecto.
  **15/12/2026: un chat nuevo abierto desde el celu cargó novedades en Fierro de punta a punta** (lo mostró el usuario):
  desde el celu se puede trabajar en Fierro sin estar en la PC.
  **Facturas desde el celu**: también se cargan igual. Compras (PRH, Planeta, Riverside…) no emiten en ARCA: pasan en
  cualquier modo. Ventas (RC): usar modo **"Aceptar ediciones"** (en Auto se frena el Aceptar que emite); el
  `rc_borradores.py --enviar` pide aprobación, que el usuario da tocando el aviso en el celu. La nube **no puede** editar los settings de la PC.
  Se le dio al usuario un comando para sumar las reglas a `~/.claude/settings.json` (usuario) en la PC: **verificar en la
  próxima sesión si ya no pregunta**. El usuario está harto de aprobar cada paso: es prioridad.
  `~/fierro-claude/rc_borradores.py` es enlace a `~/Cloud/fierro/rc_borradores.py` (editar el destino; esa copia de la PC
  está más adelantada que la del repo).
- `rc_borradores.py --enviar` con 3 mails tarda > 2 min: correrlo con timeout largo (no reenvía los ya respondidos).
- **Pedidos pendientes**: un mail de RC sin respuesta en su hilo puede estar ya facturado (a veces se mandó como
  "Fwd: Factura C 0014-…" en otro hilo). Antes de facturar, buscar en Enviados a RC por el nombre del cliente.
  Ej.: pedidos del 28/10 → FG 14-00000445 Malapalabra ($1.721.760) y FG 14-00000446 Fantasía Libros SRL ($495.318),
  enviadas el 30/10.

## Facturas de venta de saldos (Planeta) a clientes de RC

- RC = Ricardo (rcquilmes@hotmail.com), maneja el depósito de Quilmes. Manda remitos (`Remito_Saldos_<cliente>_<fecha>.xlsx`).
- Se factura en la **sucursal DISTRIBUIDORA**: Ventas > Facturas de venta > ícono **FG** "Crear una nueva factura general".
  Cliente (Macao = `Maca`, Cuevas Cristian Matías; Patres = `16455` PATRES MARCELO DARIO, no Odiseya). Al elegir
  cliente Fierro pone "FC Electrónica": **cambiar Punto de Venta a "14 - Fac. Distribución Mayorista"**. Tipo
  "Factura con leyenda", vencimiento +30 días, Importe total = ejemplares × $3.000 (precio en
  `~/Documentos/Saldos PLaneta 05102026/Balance cobranza saldos…xlsx`), IVA 0. Descripción (modelo FG 14-00000428):
  `N libros de saldo según detalle adjunto.` / `Precio unitario: $3000.-` / `Total: $X.-` / `Pago con e-cheq: 30/60/90 días`.
  Formas de Pago → ícono "Ingresar pago de cuenta corriente" → Aceptar. Aceptar → Sí (límite de crédito) → emite en ARCA.
  No imprimir ticket ni factura.
- Acentos: si `type` dice "Carácter sin tecla", correr `DISPLAY=:6 setxkbmap es` y reescribir.
- **PDF**: Fierro lo manda por mail al cliente si tiene correo (queda en Enviados de mandrake.dis). Si no, en la lista
  seleccionar la factura e ícono "Imprimir factura de venta": abre el visor con `/tmp/tmpXXXX.pdf`; copiarlo.
- Guardar en `~/Documentos/Saldos PLaneta 05102026/` como `<Cliente> Factura Saldos <número>.pdf` y mandarlos a RC.
- 3/11/2026: FG 14-00000448 Macao 457 ej $1.371.000 y FG 14-00000449 Patres 462 ej $1.386.000 (remitos del 18/10/2026).
- 11/11/2026: FG 14-00000457 Malapalabra (`Mala`, con mail: Fierro se la mandó sola) 95 ej $285.000, vto 11/12/2026
  (pedido `MALAPALABRA PEDIDO SALDOS 18102026.xlsx`). Con :5 y :6 ocupadas se abrió `:7` ("Fierro (Claude 3)"), ya logueado en DISTRIBUIDORA.
  **El precio era $3.500**: se anuló con NC 14-00000020 ($285.000, Ventas > Notas de Crédito > ícono **CG** "nota de crédito
  general", PV "14 - NC Distribución Mayorista", motivo "Error en factura", cuenta corriente; Fierro pregunta "¿Desea obtener
  el CAE?" → Sí; no la mandó por mail al cliente) y se refacturó FG 14-00000458 $332.500 (95 × $3.500).
- 12-13/11/2026, AM Libros (Mignani): **error mío**: facturé FG 14-00000459 ($1.170.000, 390 ej) a la ficha vieja `MIG`
  (Mignani Adrian, CUIT 20-20544608-8) en vez de crear el cliente nuevo; el usuario había mandado una imagen
  "NUEVA RAZÓN SOCIAL PLANK S.A.S." que no vi. Se anuló con NC 14-00000021 (motivo "Error en factura") y se refacturó
  **FG 14-00000460** al cliente nuevo **17691 PLANCK S.A.S.** (así figura en ARCA, con C; nombre fantasía AM Libros,
  CUIT 30-71920227-2, Resp. inscripto, Garibaldi 61 Mendoza, CTA CTE MAY, CLIENTE MAYORISTA), vto 13/12/2026.
  Al crear un cliente nuevo, Fierro le asigna código numérico (no se puede elegir).
- 17/11/2026: FG 14-00000463 Karlovich (`17767`, MAXIMILIANO ABEL KARLOVICH, Resp. inscripto) 369 ej × **$3.500** =
  $1.291.500, vto 17/12/2026. El remito no trae precio: si no está claro, preguntarlo (Malapalabra y Karlovich: $3.500).
- 21/11/2026: FG 14-00000468 Bardini (`Bard`, Fahrenheit Libros, CUIT 20-17569391-3, sin mail) 345 ej × $3.000 =
  $1.035.000, vto 21/12/2026, e-cheq 30/60/90. Vino como escaneo del remito Planeta 0027-00001389 (353 ej.) + nota de
  faltante Interbook 144363 (−8: Jurame que nunca 5, Automatizados 3). Detalle sin precio con el formato de
  `Remito_Saldos_<cliente><dd-mm-aa>.xlsx` (copiando el de Karlovich), mandado a RC junto con el PDF con
  `rc_borradores.py --enviar` (mail nuevo; ahora adjunta también xlsx).
- **Mariano Arzadun = cliente `QUA` EDITORIAL QUADRATA** (De Incunable S.R.L., CUIT 30-70916684-7, Exento; él es el
  contacto, no tiene ficha propia). Saldos a **$1.800**, e-cheq 90/120/150/180. 10/12/2026: FG 14-00000473, 600 ej. de la
  FB Planeta 0032-8666 (remito 1388) = $1.080.000, cuotas desde el 20/10/2026 (vto 18/01/2027, las 4 fechas en la
  descripción), CAE 86507231582400; enviada a RC con el detalle `Remito Arzadun 29-10-26.xlsx`. La FG 14-00000439
  (06/10, $14.112.000, 7840 ej.) se la mandó el usuario directo a Mariano.
- **Antes de crear un cliente o proveedor, verificar en ARCA** (Constancia de inscripción,
  seti.afip.gob.ar/padron-puc-constancia-internet; pide CAPTCHA: lo resuelve el usuario en el navegador integrado)
  la razón social y la condición de IVA ("IVA" en impuestos registrados = Resp. inscripto; "IVA EXENTO" = Exento).
  Si el usuario dice "creá este cliente", crear uno nuevo aunque haya una ficha parecida; si hay dudas, preguntar.
- Para tener el PDF de una FG o NC: contestar **Sí** a "¿Desea imprimirla?" → abre evince con `/tmp/tmpXXXX.pdf`.
- **Envío automático de facturas por mail desactivado en DISTRIBUIDORA** (11/11/2026): Sistema > Parámetros, `SaleBillAutomaticMail`
  = False con Sucursal DISTRIBUIDORA (hecho con **Crear**; Modificar sobre la fila general no deja editar). Todo va a RC.
- ARCA avisa que desde el **01/12/2026** rechaza comprobantes sin "Condición frente al IVA del receptor": revisar
  que Fierro lo envíe antes de esa fecha.

## Comprobantes de Planeta (comfiar) en DISTRIBUIDORA

- Llegan a mandrake.dis desde acliente.eplaneta@la.comfiar.com.ar ("Aviso de emisión del comprobante (Factura B / Nota de
  Crédito B) Nro …"). Link "DESCARGAR" → `planeta_comprobantes.py` (IMAP, lo corre el usuario) o, con el conector de
  Gmail, sacar los links y bajar con `bajar_pdf()` del mismo script. PDFs y `resumen.csv` en `facturas/planeta/`.
- **Solo cuenta 1006187** (DISTRIBUIDORA; la 1005707 es la otra). El punto de venta (0028/0032) no indica la cuenta:
  mirar "001006187 SHCOLER…" en cada PDF.
- Facturas → Facturas de compra > ícono **FG**: proveedor `PLA` + Tab, letra B, tipo "Factura general", número (de a un
  dígito, como en PRH), fecha, vencimiento del PDF, importe total, IVA 0, descripción `dd/mm/aaaa vto Nej. importe`
  (modelo FG B 00028-00045711). Aceptar → Sí.
- Notas de crédito → Compras > Créditos > ícono **NG** "nota de crédito general (sin ejemplares)": `PLA` + Tab, motivo
  "Faltantes" ("NOTA DE CRÉDITO POR FALTANTE") o "Error de facturación", letra B, número, fecha, importe, descripción
  `dd/mm/aaaa Nej. importe FB 0028-xxxxx`. Aceptar → Sí.
- 4/11/2026: cargadas 23 FG (07/09 a 29/10, 0028-45692 … 0028-46258) y 10 NG (hasta 0032-5473, diferencia de precios
  → motivo "Error de facturación"), más FG 0032-8410 (16/07, saldos, $19.600.000, vto 1ª cuota 15/11). Detalle en `facturas/planeta/Cargado DIS 04-11-2026.xlsx`.
- 13/11/2026: FG 0028-46350, 46375, 46473 y NG 0032-5503, 0028-10240 (faltantes) en `Cargado DIS 13-11-2026.csv`.
- **No hace falta sesión en DISTRIBUIDORA**: en la FG se elige **Sucursal DISTRIBUIDORA** antes del proveedor (indicación del
  usuario, 24/11/2026). Declaraciones de ventas (DV): aclarar en la descripción que es **baja de consignación**, p. ej.
  `Baja de consignación - Declaración de ventas junio 2026 (DV0626). 24 ej. 376.300,00 06/07/2026 15/08/2026`
  (FG B 0028-45072, cargada el 24/11/2026; venc. 15/08/2026, quedó pendiente).
- 20/11/2026: NG 0028-10241 (13/11, $253.755,20, "Error de facturación", precio octubre de la FB 0028-46375) y NG 0032-5545 (18/11, $10.400, 8 ej., faltantes de la FB 0032-8667). Sin cargar: FG 0028-46505 (16/11, $1.022.150, 37 ej., remito 20-000186854).
- **Resumen de cuenta y pago mensual**: Mariano Fucile (fucilemariano@yahoo.com.ar) manda cerca del día 13 "Resumen de cuenta
  Planeta" con dos PDF `Resumen<mm-aa>.PDF` (uno por cuenta; el de 1006187 dice "(DISTRIBUIDORA)"). Se paga el día 15.
  Verificar que todo lo del mes esté cargado (Facturas de compra y Créditos, PLA, sucursal DISTRIBUIDORA) y armar la OP:
  Compras > Órdenes de Pago/Recibos > ícono **OP**, proveedor `PLA` + **Enter** (Tab no lo toma). La lista de débitos trae
  todas las sucursales; seleccionar una fila y **Agregar** (la siguiente queda seleccionada). Dejarla abierta si el usuario no da
  la forma de pago.
- 20/11/2026: faltaban FG 0028-45479, 45537, 45547, 45563 y NG 9920, 9943, 9980, 10001 (agosto) → cargadas
  (`Cargado DIS 20-11-2026.csv`). OP 4949 (vto. noviembre, $6.472.000) guardada **sin asignar pagos** (Fierro lo permite: estado
  "Sin asignar pagos"). Cuando el usuario paga: Órdenes de pago/Recibos > buscar la OP > ícono **$** "Asignar la forma de pago a la Orden de Pago".
- 25/11/2026 (contra el resumen 1006187 del 13/11): faltaban las FG de saldos 0032 de julio, que no tenían cargadas sus cuotas →
  cargadas FG B 0032-8412 (20/07, $637.000, 490 ej., remito 22-000001336), 8413 ($627.900, 483 ej., rem. 1337), 8414 ($897.000,
  690 ej., rem. 1338), 8561 (24/07, $995.800, 766 ej., rem. 1344), 8562 ($1.296.100, 997 ej., rem. 1345), todas vto 15/11 y
  descripción "saldos, cuotas 15/11 15/12 15/01 15/02", y NG 0032-5160 (14/08, $421.200, 324 ej., Faltantes de la FB 8562).
  PDFs en `facturas/planeta/dis_2511/`. La FG 0028-46505 (16/11) no figura en ese resumen.
- 01/12/2026 (resumen 6187 del 1/12, `~/Descargas/UMSF6A (33).PDF`): cargadas FG B 0028-46505, 46527, 46558, 46559, 46584
  y NG B 0032-5114, 5159, 5183, 5244, 5260 (faltantes de ago/sep sobre FB 8412/8414/8413/8561/8410; PDFs en `facturas/planeta/dis_0112/`,
  detalle en `Cargado DIS 01-12-2026.csv`). **RC 1332** de Planeta (28/09, $7.000.000 en dos e-cheques Galicia de $3,5 M, "cancela vto.
  noviembre y a cuenta diciembre") **no está en Fierro**: con él Planeta canceló la cuota de noviembre de los saldos 0032 (8410 4,9 M, 8412,
  8413, 8414, 8561, 8562 = $6.013.450) y le quedan $986.550 a cuenta. RC 1403+1407 ($6.563.000) = OP 4949 ($6.472.000) + $91.000 que
  Planeta tiene a favor (los cheques de la OP 4949 suman $4.882.000 en Fierro y $4.973.000 en el RC 1403).
  **OP 4985 de conciliación 6187** armada y **sin guardar** en :7: FG 45072 (376.300), cuotas nov. de 8410/8412/8413/8414/8561/8562
  (parciales, 6.013.450) y créditos OP 4339 (58.259,60), OP 4698 (18.500), OP 4897 (3.101.550). Importe $3.211.440,40. Fuera: FG 8577 (ver arriba).
  **OP 4897 = RC 1330** de Planeta (22/09, 6187, mismos e-cheques 51 y 6600075 + transferencia 2.085.550), "cancela vencimiento agosto":
  Planeta ya la imputó (entre otras, a la FG 45072). Otros recibos 6187 sin OP en DISTRIBUIDORA: RC 1334 (28/09, $3.035.150, a cuenta sept.)
  y RC 1338 (29/09, $2.527.050, cancela sept.; igual a la transferencia de la OP 4915, cargada en LIBRERIA). PDFs en `facturas/planeta/recibos/`.
  **Facturas 6187 de mayo-junio 2026 que no estaban en Fierro**, cargadas el 01/12/2026 como FG B en DISTRIBUIDORA (pendientes; PDFs en `facturas/planeta/jun2026/`, detalle en `Cargado DIS 01-12-2026 jun.csv`):
  vto 15/07: 0028-44719 ($498.750), 44844 ($174.500); vto agosto: 44702 ($1.346.900), 44704 ($966.000), 44867 ($149.500,
  vto 24/08) → pagadas con RC 1330/OP 4897; vto 15/09: 44712 ($670.500), 44848 ($1.605.550), 44868 ($759.100), 44945
  ($1.654.400), 44953 ($436.800) = $5.126.350 → pagadas con RC 1334 + 1338 ($5.562.200; $435.850 sin explicar). La 44795
  (6187, $282.500) está cargada por error en LIBRERIA (FC C 00000-00044795, Cancelada). La 44874 es de la 5707 (bien).

- **15/12/2026 (resúmenes al 14-15/12 de las dos cuentas)**: revisado todo con `fierro-cli buy bill/credit search <número>
  --with-object` (da sucursal, tipo y letra; mucho más rápido que la pantalla). Cargadas en `:7` (DISTRIBUIDORA) FG B 0028-46666,
  46732, 46772 (DV1126, no había entrado por SINLI), 46796, 46864 y **46936** (no figuraba en los resúmenes; el PDF dice
  001006187) = $8.912.350. Todo lo demás de la lista ya estaba. Sin cargar (LIBRERIA): **46885** (11/12, firme, $1.508.650,
  77 ej., sin remito en Fierro) y **46925** (14/12, DV1126, $3.485.600, no llegó por SINLI). Informe y CSV en
  `facturas/planeta/` (`Informe Planeta 15-12-2026.md`, `Cargado DIS 15-12-2026.csv`), PDFs en `dis_1512/` y `lib_1512/`.
  Los links de comfiar se sacan con `get_thread` FULL_CONTENT y se bajan con `bajar_pdf()` del script (anduvo sin IMAP).
  Si `type` dice "Carácter sin tecla" en `:7`: `DISPLAY=:7 setxkbmap es`.
- **OP del 15/12/2026** (resúmenes `resumenes/Resumen12-26 *.pdf`, mail de Mariano Fucile del 15/12), las dos **sin asignar
  pagos**, detalle en `facturas/planeta/OP Planeta 15-12-2026.md`: **OP 4996 DISTRIBUIDORA $24.023.510** (vencido 6187
  $23.785.610 con 46129 parcial −91.000 por RC 1407 y cuota dic. de 8410 parcial −759.700 por RC 1332, que no están en
  Fierro; + cuotas nov/dic de la FG 8577 $237.900) y **OP 4997 LIBRERIA $9.508.595** (46234, 46338, 46456, 8597 a saldo
  Fierro; cuota dic. 8411/8415; NG 5475 parcial −946.675). Planeta pide para la 5707 $9.963.395: diferencia = 8577 (en la
  4996) + CD 523 156.600 + CD 511 4.500 + 55.800 (FB 8445 y RC 1416 imputados distinto). Siguen pendientes en DIS las FG de
  mayo-junio (44702…44953) que Planeta da por pagadas (conciliación aparte).
- **OP Planeta DISTRIBUIDORA de diciembre (23/12/2026)**: OP 5011 guardada "Sin asignar pagos" por $11.365.335 (FG 45692 parcial $1.312.800, 45783, 45788, 45840, 45854, 45908, 46350 y NC 10035, 10049, 10051, 10069), sin 46051 ni 46129 (el usuario las excluyó; vto de 46129 en Planeta 28/12). Los 7 cheques de terceros ($2.805.000) están en la OP 5010, cerrada con recibo 0005-00001445 y aplicada a FG 45692 parcial $2.805.000 (la OP 5000 original aplicaba a facturas de enero: se eliminó y rehízo). Total reclamado por Planeta: $14.170.335 sin 46051/46129 ($18.453.535 con ellas). Una OP cerrada no se edita: eliminar (ícono 331,46) y rehacer. Cerrar OP: ícono 369,46, campo recibo 0005-00001445 se tipea como 12 dígitos seguidos.
- **Armar OP por pantalla**: `fierro-cli buy bill/credit search --filter provider_code=PLA --filter status=0 --columns
  number,date,amount,balance,sucursal` da los saldos. En la OP, `op_sel.py NUM` (OCR) selecciona la fila y después Agregar
  (1197,442) o Pago parcial (1093,442) → ctrl+a, importe, Aceptar (770,388). Controlar el **Importe** (866-980,640) después
  de cada fila: una vez se agregaron filas equivocadas por ir rápido. Pago parcial también sirve para **NC parciales**.
  Si aparece "Se ha producido un error en la aplicación" (sin botón cerrar): `cerrar_ventana.py 0xID` (id de `cu.py -d :7
  ventanas`); no mandar el error. Verificar al final con `fierro-cli buy pay-doc search --filter date=… --with-object`.

## Facturas de Planeta (SINLI) en LIBRERIA

- Cuenta Planeta **1005707** = sucursal **LIBRERIA** (el usuario inicia sesión ahí). Las declaraciones de ventas
  ("DECLARACION DE VENTAS <mes>") son **Baja Consignación**.
- Se cargan por **SINLI**: Compras > Facturas > ícono **FC** "Ingresar una nueva factura" → Proveedor `PLA` + Tab →
  se abre "Selección de mensajes" (bandeja SINLI) → elegir la factura → Aceptar. Fierro completa tipo, número,
  fechas y renglones.
- Avisos "¿Desea cambiar el precio … LISTA MOSTRADOR?" uno por libro: **nunca bajar precios** → "No" si el nuevo es
  menor (script OCR con tesseract en capturas, recorte 467 261 873 372, botón No en 719 408); si sube, consultar.
- Corregir a mano: letra **B** (en el combo está arriba de la C, hay que subir con scroll) y punto de venta del
  número (`00028`, de a un dígito). Formas de Pago → "Ingresar pago de cuenta corriente" → Aceptar.
- Aceptar → Sí (guardar) → Sí (marcar el mensaje como procesado).
- "Liquidación por conciliación" = libros que Planeta pidió en devolución y no devolvimos (no aparecieron o nos los
  quedamos). Fierro avisa "ítems no asignados a remitos… creará un crédito" y "precio distinto al del pedido de baja":
  contestar **Sí** (criterio del usuario; puede haber errores nuestros). Crédito generado: no imprimir.
- **Facturas en firme (y saldos 0032) no vienen por SINLI. Regla del usuario: una factura se carga solo sobre un
  remito ya ingresado.** Antes de cargarla, buscar en Compras > Remitos el remito que figura en el PDF. Si no está, la
  mercadería no llegó o hubo un error de recepción (se ve en el stock negativo de esos libros): **no cargar la
  factura**, avisar qué remito falta. Nunca contestar "Sí" al aviso "ítems no asignados a remitos… creará un crédito".
  Error del 11/11/2026: se cargó FC B 00032-00008674 sin su remito 22-000001396 → crédito CD 524 por el total;
  se borraron las dos (al eliminar la factura, Fierro borra también el crédito relacionado).
- **Excepción, solo si el usuario lo indica**: si el remito no llegó al sistema, cargar la factura como **Factura
  Remito (FR)**, que ingresa el stock. Compras > Facturas > ícono **FR**, con Sucursal y Depósito LIBRERIA, el
  número del remito y los renglones importados del CSV. Fierro pregunta si se agrega a un paquete de DISTRIBUIDORA:
  contestar **No**. Precios: siempre No.
- **Saldos 0032 con faltantes** (frecuentes): Planeta manda una NC "NOTA DE CRÉDITO POR FALTANTE" que menciona la
  FB 0032-xxxx. Se carga en Compras > Créditos > **NC** "Nueva nota de crédito":
  - Proveedor `PLA`, Sucursal LIBRERIA, Motivo **Faltantes**, letra B, fecha de la NC.
  - Número: tipear el primer tramo de a un dígito, `Right` para pasar al segundo y escribir los **8 dígitos**
    (`0 0 0 0 5 5 0 0`), porque el segundo tramo sobrescribe.
  - Agregar el libro **a mano** (Código + Agregar), sin usar "Agregar factura", que trae todos los renglones. Fierro
    lo asigna solo a la factura pendiente (punto verde en la columna FC).
  - Aceptar. Responder **Sí** a "ítems que no reemplazan créditos previos" y **No** a "¿bloqueada para pagos?";
    luego Sí para guardar.
  - El 11/11/2026 se cargaron así FR B 00032-00008674 (remito 22-000001396, 19/10, $410.800, 316 ej.) y
    NC B 00032-00005500 (04/11, 1 ej. 9789504964629, $1.300). La factura quedó con saldo $409.500.
- Importar renglones desde CSV (factura o remito): Ventana Activa > Importar documento desde CSV (formato Excel,
  línea 2, Cantidad col. 2, Código col. 1 ISBN, Precio col. 3, Descuento col. 4, separador decimal "."; CSV armado
  desde el PDF con `pdftotext`).
- Pendiente (13/11/2026): FC B 00028-00046456 (12/11, $5.980.245, 286 ej.), declaración de ventas del PB 8684 (rotulada
  "DV0926" igual que la 46099, pero es otra). Esperar el mensaje SINLI y cargarla en LIBRERIA.
- 11/11/2026: FC B 00028-00046338 (05/11, $1.172.500, SINLI). 0028-46331 y 46382 quedaron sin cargar hasta que entraron
  sus remitos (ver abajo).
- **Factura en firme sobre remito ya ingresado** (30/11/2026): Compras > Facturas > ícono FC, **Sucursal LIBRERIA**, `PLA` + Tab
  → bandeja SINLI → **Cancelar** (las firmes no vienen) → Tipo **Firme** (recién ahí se habilita) → Ventana Activa > **Agregar
  remito** (Ctrl+R) → **doble clic** en el remito (el botón Aceptar no responde). Trae renglones, precios y 50 % del remito.
  **Comparar el total con el PDF**: el remito puede traer precios viejos; corregir el Precio en la celda (doble clic, Ctrl+A,
  valor, Enter) y al aviso de LISTA MOSTRADOR contestar No (subas: consultar). Después letra B, número, fecha y vencimiento del
  PDF, Formas de Pago → cuenta corriente, Aceptar → Sí. El remito queda "Cerrado".
  Así se cargaron FC B 00028-00046382 (06/11, vto 15/01/2027, $177.300, 4 ej., RE 186584) y FC B 00028-00046331 (04/11, vto
  15/01/2027, $2.668.050, 99 ej., 73 renglones, RE 186290, depósito Sucursal3). En la 46331 el remito traía No hay padres
  perfectos a $36.900 (factura $40.900) y El hombre que nunca existió a $42.900 (factura $45.900): corregidos en la factura;
  con el ok del usuario se subió la LISTA MOSTRADOR a $40.900 y $45.900 (importación desde archivo,
  `importaciones/precios_lm_46331_30-11-26.csv`).
- 5/11/2026: FC B 00028-00046099 (13/10, $4.697.445,00, 242 ej.) y FC B 00028-00046234 (28/10, $2.274.600,00,
  108 ej., generó crédito CD 523, saldo $2.118.000). La 00028-00045701 ya estaba.
- **Resumen de cuenta 1005707 y OP** (mismo mail de Mariano Fucile que el de DIS; el PDF sin "(DISTRIBUIDORA)"). Tiene dos
  partes: LIB.TRADICIONAL (cierre 15) y NUEVOS NEGOCIOS (saldos 0032, **en cuotas**, cierre 20: la misma factura se repite
  en cada período; se paga con **Pago parcial** por la suma de las cuotas vencidas). OP con Sucursal LIBRERIA, `PLA` + Enter.
  Para encontrar filas en la lista de débitos: clic en una fila y bajar con Down (la rueda saltea filas).
  25/11/2026: OP 4970 (borrada y rehecha como **OP 4971**, ver abajo) sin asignar pagos, $7.266.495 (FC 46099 4.697.445; FR 8411 parcial 1.956.250; FR 8415 parcial
  397.800; FC 8445 225.000; NG 5487 −10.000). El resumen pedía $7.298.195: faltan en Fierro FC 32-8577 y NC 28-10181,
  32-5474, 32-5475, 32-5488, 32-5489; la 8445 tiene aplicado nuestro CD 513 ($90.000) que Planeta no reconoce.
  Ese día se cargaron (Sucursal LIBRERIA, `PLA` + Tab): **NC con sus libros** (ícono NC, a mano; el usuario pidió que en
  LIBRERIA las NC vayan **tal como vienen**, no como NG): 28-10181 (22/10, $27.350, devolución 155862; Fierro la vinculó a
  nuestro CD 520), 32-5488 ($12.500, 5 ej.) y 32-5489 ($2.500, 1 ej.) (03/11, "Derecho devolución" a $2.500; se les quitó la
  autoasignación al CD 523, que es otra cosa). Como **NG** (no traen libros, "DIFERENCIA DE PRECIO"): 32-5474 (29/10,
  $122.400, FB 8445) y 32-5475 (29/10, $1.804.800, FB 8411). PDFs en `facturas/planeta/lib_2511/`. **FC 32-8577**
  (24/07, $475.800, 366 ej., saldos, remito 22-000001361): **no falta**. Planeta la facturó por error a la cuenta 5707
  (LIBRERIA) siendo de DISTRIBUIDORA; criterio acordado: está cargada como **FG B 00032-00008577 en sucursal DISTRIBUIDORA**
  (pendiente) y se cuenta como deuda de la 6187, aunque figure en el resumen de la 5707. No pagarla en la OP de LIBRERIA ni
  reclamar su remito. Una OP guardada no se puede modificar (solo eliminar y rehacer).
  **OP 4971** (25/11, sin asignar pagos, **$7.123.445**): la 4970 + NC 10181 (saldo $5.650: el resto ya compensó nuestros
  CD 520 y 516), NG 5474, NC 5488 y 5489. Contra los $7.298.195 del resumen faltan $174.750 = cuota FC 8577 118.950 +
  CD 513 90.000 − parte de la 10181 ya usada 21.700 − RC 1380 12.500.
  La 4971 se reemplazó por **OP 4980** (27/11, $7.123.445, transferencia Galicia): FC 46099, FR 8411 1.956.250, FR 8415
  **198.900**, FC 8445 225.000, NG 5487, NG 5474 y $178.250 a cuenta (sin NC 10181/5488/5489). Resumen del 30/11
  (`~/Descargas/UMSF6A (32).PDF`): Planeta lo tomó como RC 1416 y lo aplicó a 46099 + cuotas oct y nov de 8411/8415 +
  $111.800 de diciembre (cuadra con 7.123.445 usando la NC 10181). Sigue reclamando 8445 $315.000 (la cuota de la 8577 se paga por DISTRIBUIDORA, ver arriba). Nuevas: FC 28-46550
  (24/11, $62.350) y 28-46608 (27/11, $213.550).
  30/11/2026: cargadas por SINLI (sesión en La Mandrágora, **Sucursal LIBRERIA** elegida en la FC antes de `PLA` + Tab;
  funciona igual que logueado en LIBRERIA) FC B 28-46550 (24/11, vto 15/01/2027, $62.350, 3 ej., "liquidación por pérdida de
  derechos") y FC B 28-46608 (27/11, vto 15/03/2027, $213.550, 9 ej., "material solicitado en devolución no devuelto"), tipo Baja
  Consignación, cuenta corriente; precios: No a las 5 bajas. No hubo aviso de "ítems no asignados". PDFs en
  `facturas/planeta/lib_3011/`. Paquete **"Libros de facturas de baja ingresadas el 30-11-26"** (Pasaje a firme, 8 líneas,
  12 ej., PVP $551.800) importado de `importaciones/paquete_bajas_30-11-26.csv`.
- **OP 4983 de conciliación 5707** (30/11/2026, LIBRERIA, armada y **sin guardar**, para que el usuario la cierre con otros
  pagos): lo pendiente en Fierro pero saldado según el resumen del 30/11. Débitos FC C 39941, 41234, 41281, 7550, 7623, 42013,
  42581, 7866, 44795, FG C 45336 y FR 8415 parcial 198.900; créditos OP 4625, 4677, 4715, 4980 (178.250), NC 10181, 5488,
  5489. Importe $3.713.545,03. Fuera: lo que Planeta sigue reclamando (8597, 8411, 46234, 46338, 46331, 46382, 46456, 46550,
  46608, NG 5475) y todo lo de DISTRIBUIDORA (OP 4339, 4698, 4897; se concilia aparte).
- **Corregir el número de un crédito guardado**: Compras > Créditos, seleccionarlo y Ventana Activa > **Modificar número de
  crédito** (Ctrl+J); escribir `00032-00005168` y Aceptar. Mantiene los vínculos (CD, CR, asignación a facturas). 30/11/2026:
  la NC B 0032-5168 (19/08, $120.000, 48 ej., faltantes de la FB 8411) estaba cargada como "NC B 00032-00008411" (el número
  de "Comprobantes asociados"); corregida. Sigue vinculada a CD 507 y CR 664.

## Remitos de consignación de Planeta, PRH y Santillana: LIBRERIA → La Mandrágora

Procedimiento reiterado para los remitos de consignación de **Planeta (`PLA`), Penguin Random House (`SUD`, EDITORIAL
SUDAMERICANA) y Santillana** (hay dos: `san` EDICIONES SANTILLANA S.A. y `gs` GRUPO SANTILLANA; usar el que traiga el
mensaje SINLI o confirmar con el usuario). Pedido del usuario, 10/11/2026. Todo se hace **con sesión en La Mandrágora**,
eligiendo Sucursal y Depósito en cada remito (no hace falta loguearse en LIBRERIA):

1. **Remito del proveedor en LIBRERIA**: Compras > Remitos > Ctrl+N. **Primero** Sucursal `LIBRERIA` y Depósito
   `LIBRERIA`, después el código del proveedor + Tab → bandeja SINLI (si el mensaje ya está procesado, Cancelar y cargar a
   mano). Tipo Consignación, número (de a un dígito por tramo), fecha del remito, renglones.
   Error a evitar: cargarlo en La Mandrágora/Sucursal3 (no se puede cambiar sucursal ni depósito después; solo
   eliminar el remito y recargarlo).
2. **Reconsignación**: Ventas > Remitos > ícono RE "Ingresar un remito". Cliente **`mandrag`** MANDRAKE LIBROS (COOP)
   (buscar con la lupa; no el 315), Tipo Consignación, Sucursal y Depósito `LIBRERIA`, mismos libros y cantidades.
   Aceptar → Sí → "¿Desea imprimirlo?" **No**. Fierro numera solo (ej. RE 1-1855).
3. **Recepción en La Mandrágora**: Compras > Remitos > Ctrl+N, Proveedor **`OS`** (Mandrake Libros), Sucursal
   La Mandrágora / Depósito Sucursal3, Tipo Consignación, **número = el del remito de venta de LIBRERIA**
   (1-1855 → `00001-00001855`), fecha del paso 2, mismos renglones. Aviso "proveedor principal distinto" → Sí. Aceptar → Sí.
- En los remitos de compra, **Enter en Cantidad agrega el renglón y abre "¿guardar?"**: usar el botón Agregar.
- 10/11/2026: RE 00014-00186011 (Planeta, 27/10, 50 ej. 9786310200217 LA HORA ANTES DEL ALBA) recargado en LIBRERIA →
  RE venta 1-1855 a mandrag → RE compra 00001-00001855 de OS en La Mandrágora.
- 03/12/2026: RE 00030-00706853 (PRH/`SUD`, 28/11, LIBRERIA, 327 ej., 20 renglones, libros de Lyna) → RE venta 1-1861 a
  mandrag → RE compra 00001-00001861 de OS en La Mandrágora. Renglones importados en los dos remitos con Ventana Activa >
  Importar documento desde CSV (Excel, línea 2, Código col. 1 ISBN, Cantidad col. 2), `importaciones/reconsig_prh_706853.csv`.

## Libros duplicados (mismo ISBN y mismo carácter)

- Fierro no tiene reporte de duplicados. El usuario **no quiere exportaciones que queden fuera del sistema**: se usa
  Catálogo > Reportes > Reportes de catálogo > Exportaciones de stock > **"Exportación de catálogo con IDs de libros"**
  con salida **"Programa externo"**: deja `/tmp/tmpXXXX.csv` (ISBN, Código de Barras, Código interno, Carácter,
  Id. del libro, Fecha de alta…), se lee en memoria y se borra enseguida. Después Fierro pide un programa para abrirlo:
  Aceptar → `fit` del selector → Cancelar.
- Todo el catálogo o todo LINEA de una vez: el servidor corta ("Imposible conectar con el servidor"). El filtro usa
  **un solo panel** (no combina carácter + fecha) y el Código es igualdad exacta (sin comodines). Método: panel
  "General extendido" por **año de alta** (~12.000 fichas/año, ~10 min c/u), juntar todo y agrupar por ISBN-13 + carácter.
- **3/11/2026: paquete "Libros duplicados 03-11-2026"** (tipo Modificar datos, sucursal DISTRIBUIDORA, porque :5
  estaba ocupada): 255.085 fichas revisadas → 3.479 ISBN+carácter duplicados, **7.328 fichas** (cant. 1 c/u).
  Por carácter: LINEA 2.983 ISBN, OFERTA! 194, USADO 185, OUTLET 114, outlet 1/2 2, REVISTA SALDO 1. Hay colecciones
  que comparten ISBN (Hades ×78, serie Gredos, 9788494339608 con 16 títulos de animales): no son errores de carga.
- Armado: CSV temporal → Ventana Activa > Importar documento desde CSV (Personalizado, desde línea 2, Código col. 1
  con radio **"Código interno"**, Cantidad col. 4) y borrarlo. Las fichas con código interno compartido o sin código
  fallan ("Más de un libro tiene el código…"): se agregan a mano escribiendo el ISBN en Código + Enter, eligiendo la
  ficha en "Selección de libros" (el detalle muestra el código interno). Aunque se seleccionen varias, Aceptar agrega
  **solo una**: repetir por ficha. Al guardar, Fierro exige elegir un tipo de paquete.

## Facturas de Riverside (RIV) en La Mandrágora

- Llega un resumen "Pendientes de imputación de ventas" (PDF de Riverside Agency): FVF = factura en firme, FVC = de
  consignación (en Fierro: tipo **Baja Consignación**). Todo se carga en La Mandrágora y viene por **SINLI**.
- Compras > Facturas > ícono **FC**, proveedor `RIV` + Tab → bandeja SINLI → elegir "Factura B0027000xxxxx" → Aceptar.
  Fierro trae los renglones de a poco: esperar a que termine y comparar el total con el resumen.
- Precios de LISTA MOSTRADOR: **No a las bajas, Sí a las subas** (criterio del usuario, 24/11/2026).
- Revisar que todos los renglones tengan RE verde (y PB verde en las de consignación). Corregir **letra B** (SINLI pone C)
  y **vencimiento = el del resumen**. Formas de Pago → "Ingresar pago de cuenta corriente". Aceptar → aviso de precio
  distinto al del pedido de baja: Sí → guardar: Sí → marcar mensaje procesado: Sí.
- 24/11/2026: cargadas FC B 0027-32003, 32127, 32204, 32380, 32383, 32502, 32731 (firme) y 32563, 32704 (baja consig.).
  En SINLI quedan sin cargar 32097 (22/09), 32479 (03/11) y 32713 (12/11), que no figuran en el resumen.

## Feria Avellaneda = proveedor Almar (`alm`), La Mandrágora

- LIBROS ALMAR SRL (CUIT 30-71785379-9) manda "Resumen de cuenta" en xls con dos solapas: cuenta 3282 COOP LA MANDRAGORA
  (remito de consignación 0001-00001478 = en Fierro **RE 05000-00260725**, 26/07/2025, 743 ej.) y cuenta 1225824 OSVALDO
  SHCOLER (remito 0001-00001533, **no está en Fierro**). Libros infantiles a $2.000/3.500/4.000/4.900 con 20 % de descuento.
- Facturas = **Baja Consignación** en La Mandrágora: Compras > Facturas > FC, `alm` + Tab, tipo Baja Consignación, renglones
  importados del CSV (`almar_parse.py <pdf>` saca los renglones; el PDF trae original/duplicado/triplicado), letra B,
  número, fecha y vencimiento = fecha de la factura, cuenta corriente. Precios: **Nunca** (bajan de $5.000 a $2.000).
  Avisos: "pasaje a firme" → Continuar/Crear paquete; precio distinto al del pedido de baja → Sí.
- 01/12/2026: cargada FC B 00004-00002036 ($62.960, 31 ej.; 1 Tres cerditos pasó a firme). La 5095 (07/08/2026, $669.280,
  338 ej.) facturaba 13 Dina en la ciudad (9786078524815) y el remito tenía 12 pendientes: con el OK del usuario ("la
  diferencia es menor") se contestó **Sí** al aviso de crédito → guardada, CD 528 $1.600 "Error de facturación", saldo
  $667.680; paquete "FC B 00004-00005095 (Prov: alm)…" (Pasaje a firme, 78 ej., 19 renglones). "Crear paquete" crea el
  paquete aunque después se cancele el guardado (quedó uno duplicado). Sin cargar (no hay remito 1533): 1965, 1979,
  2032 y 5096 de la cuenta Osvaldo Shcoler ($1.016.320).
- Pagos: OP 4429 (FC 1957), OP 4590 (FC 2006 + 1978) y **OP 4919** ($1.000.000, transferencia MP 01/10/2026) que estaba
  "A cuenta". Se aplicó con la **OP 4985** de compensación (01/12/2026, importe $0, sin forma de pago): débitos 2031, 2036,
  2052, 2050, 5031 y 5095 parcial $617.360, crédito OP 4919. Queda pendiente la 5095 por **$50.320** (cuenta Coop).
  Para aplicar un pago "a cuenta": nueva OP, agregar la OP vieja de la lista de débitos junto con las facturas.

## Facturas de Santillana (Business@Mail) en LIBRERIA

- Llegan a mandrake.dis como "Documentos pendientes de leer de Ediciones Santillana S.A. (AR.20137882214.000)" desde
  notificaciones@businessmail.net. El link del mail entra directo al portal Edicom (ediwin.edicomgroup.com, carpeta
  Recibidos), sin clave: el parámetro `pa` del link es el token (`tokena`).
- Lista: POST `/api/documents/getDocumentsHeaders?page=0&size=100&folder=24765863` (REFERENCIA = `06` FC B / `08` NC B +
  `0019` + número; `xdoc.BM_ESTADO` NOT = sin leer). PDF: POST `/api/documents/print/export` con `{list:[{id:UUID,report:
  {name:'PRISA_ARG/SANTILLANA/LISTADO_XML_COMPROBANTE_AFIP_NEW_LANZADOR',xpath:'ASPBM01/EDIWIN/DOMINIOS/BUSINESSMAIL/
  INFORMES/PRISA_ARG/SANTILLANA/'}}],config:{filename:'@REFERENCIA',imprimirAgrupado:2,reportGeneration:'download',
  enabled:true},volumeId:'100',securityAccessCode:null,base64:true}` → `content` en base64.
- **Descargas desde el navegador integrado abren un "Guardar como" en el escritorio del usuario** (cu.py no puede clicar
  fuera de Fierro): bajar todo junto (un ZIP) o, mejor, pedir los PDF por la API y guardarlos directo en
  `facturas/santillana/`.
- Son **liquidaciones de consignación** → Compras > Facturas > FC, **Sucursal LIBRERIA** primero, `san` + Tab (no vienen
  por SINLI), tipo **Baja Consignación**, letra B, número `00019-…`, fecha y vencimiento (= fecha + 10) del PDF, cuenta
  corriente. Modelo: FC B 00019-00118106.
- Renglones: el código de artículo de Santillana (8 dígitos, 61…) está como **código de proveedor** en la ficha
  (`book search --filter provider_code=61071774`); los que no, buscarlos en los remitos de consignación de `san`.
  CSV ISBN/Cant/Precio/Descuento → Importar documento desde CSV (Excel, línea 2, Cantidad 2, Código 1 ISBN, Precio 3,
  Descuento 4, decimal "."). Precios de LISTA MOSTRADOR: **Nunca** (los de la factura son viejos).
- ISBN con ficha LINEA y gemela USADO (no son duplicadas: distinto carácter): el importador las rechaza. Apagar
  **Ventana Activa > Buscar usados** (ícono U, Ctrl+Alt+U) en la factura y agregarlas a mano (ISBN + Enter toma la LINEA).
- Aviso "precio distinto al liquidado en el pedido de baja" → Sí. **Solo cargar si todos los renglones tienen RE verde**
  (remito ingresado); si no, cancelar y avisar.
- 09/12/2026: cargadas FC B 00019-00118489 ($271.433,50), 118525 ($219.625), 118606 ($75.140), 118799 ($193.775), 118851
  ($182.875), 119024 ($816.400), 119169 ($451.490). **Sin cargar 00019-00119442** (26/11/2026, $2.942.225, 155 ej.,
  vto 06/12/2026): sus remitos Santillana 2140608225–2140608237 no están en Fierro (el último remito `san` es
  00001-00316959 del 08/07/2026). PDFs y CSV en `facturas/santillana/`.

## Imprenta de ediciones propias (GRAFICA LAF)

- Criterio del usuario (12/11/2026): las facturas de imprenta van como **proveedor normal** en Compras > Facturas >
  ícono **FG** (Factura general), **no** en Caja y Bancos > Gastos.
- Proveedor **761 GRAFICA LAF** (GRAFICA LAF SRL, CUIT 30-68844590-2, Resp. inscripto, Prov. de servicios, Contado).
  Alta: Compras > Proveedores > "Crear un nuevo proveedor" (asistente; no tiene campos de IIBB ni inicio de actividades;
  la localidad Villa Lynch no existe: se puso San Martin y "Monteagudo 741 - Villa Lynch" en el domicilio).
- Pago en la misma FG: Formas de Pago → ícono "Ingresar pago con transferencia bancaria" → cuenta "Mercado Pago -
  Cuenta 100210515119669", fecha de la transferencia.
- 12/11/2026: FG B 00002-00001824 (12/11, $2.136.000, 500 ej. de 1984 y Noches blancas), pagada por transferencia MP
  el 12/11, La Mandrágora.
- 22/12/2026: **FR** B 00002-00001833 (18/12, $675.800, 500 ej.: 300 *Indigno de ser humano* ficha 599619 a $1.438 y 200
  *Rebelión en la granja* ficha 593593 a $1.222; ediciones de **Edicol**), La Mandrágora/Sucursal3, tipo Firme, sin remito (a
  pedido del usuario, ingresa stock). Recibo 0001-00006328: pagada por transferencia Galicia el 09/12. Las dos cuentas Galicia
  dan "la compañía de la cuenta no corresponde a la sucursal": con el OK del usuario se registró con **Mercado Pago** fecha 09/12.
  Proveedor LAF (código `LAF`; `761` no sirve para tipear). Precios de lista: No.

## Gastos de Ochoa (electricista)

- Factura C por mail (`ototus@hotmail.com`) → **Caja y Bancos > Gastos** (ícono GA): proveedor 766, tipo Mantenimiento,
  descripción "Trabajos de mantenimiento eléctrico etapa N", pago "otras formas de pago" → **"Otros pagos"** (viene
  "Ajuste de Cta Cte"; guardado no se puede cambiar). Después, etiqueta Resuelto al mail (y sacar OSVALDO si la tiene).
- Cargadas etapas 1 a 4: FC C 00001-00000415, 416, 418 y 419 (31/12/2026, $1.750.000, gasto 433895).

## Segunda pantalla

Si otra sesión está usando `:5`, se puede abrir `:6` (Xephyr con título "Fierro (Claude 2)" + `/opt/bin/fierro`) y
manejarla con `CU_DISPLAY=:6 python3 -I cu.py …`. El usuario tiene que iniciar sesión ahí. Si las teclas no entran o
el menú muestra letras subrayadas, quedó **Alt trabada**: soltarla con XTest (keycode 64, presionar y soltar).

## Comisiones mensuales (cron de la PC)
- `comisiones_mensual.sh` (crontab `0 1 10 * *`) corre **`comisiones.py`** (desde 10/12/2026; antes `claude -p`): dos
  reportes de fierro-cli (`saleBills`, vista `resumedSaleBillsByDay`, total de comprobantes neto de NC), sin Claude ni
  pantalla → `comisiones/comisiones_<mes>.xlsx`, `RESUMEN_comisiones_<mes>.md` y los TXT. Manual: `./comisiones_mensual.sh 2026-11`.
- **Criterio (usuario, 10/12/2026)**:
  - **Male**: 1 % de lo facturado con su **usuario** `Malena Richiger` (no es vendedora en Fierro), todos los puntos, menos sus NC.
  - **Lautaro**: 1 % del **total del mostrador** del mes: puntos de venta 26 FC Electronica Mostrador (COOP), 28 FC
    Electronica Mayorista (COOP) y 30 Interno cooperativa, menos NC 27 y 29. **Sin plus de encargado.** "FC ELECTRONICA
    COOP" (19) es Mercado Libre/web: no entra.
  - Noviembre 2026: Male $110.066,86 (base $11.006.686,44); Lautaro $292.703,50 (base $29.270.349,95). El cálculo viejo
    está en `comisiones/anteriores/`.
- El aviso de las 9 (tarea en la nube "Aviso de comisiones Lautaro y Male") el 10/12/2026 **no pudo leer la PC**: pidió acceso
  a la carpeta `~/Cloud/fierro` y nadie lo aprobó en la app de Claude de la PC.

## Novedades de los mails (etiqueta "NOVEDADES PARA CARGAR EN SISTEMA")

- Flujo y reglas: `~/fierro-claude/novedades/PROCEDIMIENTO.md`; mails con `python3 -I gmail_novedades.py listar|bajar|resolver`.
  Cada lote en `novedades/<fecha>/` (armar.py, NOTAS.md) → `importaciones/novedades_<fecha>.csv` → Catálogo > Importación
  masiva de libros (en :5).
- 15/12/2026: 30 altas (ids 606648–606677): Julia 1 (El diálogo público) y **Edelvives (`EDE`) 29** (filas "NOVEDAD 2027" de
  la planilla). **Pendiente: cambio de precios de literatura de Edelvives** (planilla `PLANILLA DE PRECIOS DICIEMBRE 2026.xlsx`,
  rige desde el 18/12; ese mail quedó sin Resuelto). Kit Brújula 1-7 y el Maxipuzle quedaron sin datos técnicos (no están en la web).

## Carpetas

- `exportaciones/` CSV que salen de Fierro · `pedidos/` resultados (`anteriores/` versiones viejas)
- `capturas/` capturas de trabajo (descartables) · `logs/` logs de Xephyr y Fierro

## Paquetes "falta liquidar" de Planeta (consignación vendida y no liquidada)

- Base: sábana Planeta 1/12 (paquetes 24696 "hasta junio" 781 ej. y 24697 "desde julio" 48 ej.). Reparto por fecha de **alta/novedad** del libro (ficha anterior a 07/2026 = hasta junio).
- **16/12/2026, rehechos** (a pedido del usuario): base − los 160 ej. del PB 8767 (ya liquidados, mandado el 11/12) + vendido en La Mandrágora del 08/12 al 15/12 (55 ej., 44 libros; 24 no estaban en la sábana).
  Paquetes nuevos **24796** hasta junio (347 reng., 702 ej.) y **24797** desde julio (14 reng., 22 ej.), tipo Apertura de caja. Los viejos 24696/24697 quedan sin borrar (no se puede por CLI).
- `planeta_baja_periodo.py <desde> <hasta> <dia_post_desde> <dia_post_hasta> <salida.json>`: baja = min(S+V,C) − min(S,C) (S = stock actual + ventas de los días posteriores al corte, V = ventas del período, C = consignado PLA; sin USADO). Validado: 07/11–07/12 da 160 ej. (= PB 8767).
- Pendiente de revisar: los 24 libros nuevos pueden venir de remitos que la sábana del 1/12 no traía (20/11 y 27/11).

## Devoluciones a Planeta (pedido de Fucile)

- Mail "Grupo Planeta: títulos a devolver o liquidar" (Mariano Fucile, 17/12/2026): lista COD (código de proveedor Planeta) + cantidad;
  si no se devuelven, el 01/02/2027 se facturan sin derecho a devolución. Buscar el libro con `book search --filter provider_code=<COD>`.
- Paquete tipo **2 (Devolución)** con `packet create`, PVP lista 5. **24852** "Devolución Planeta 17-12-2026 (pedido Fucile)":
  Alumbra la luna, Astrología para reencantar el mundo, El mundo de los latentes, 2 ej. c/u (stock La Mandrágora 3, 2, 2).

## Otros datos

- PC: Ubuntu 24.04, sesión X11 (escritorio del usuario en `:1`). Python 3.12 del sistema sin librerías extra: `cu.py` y `reposicion.py` no usan dependencias externas (Excel vía LibreOffice `soffice`).
- Ya se importan a Fierro CSV de novedades (ej. `~/Descargas/Novedades_Octubre_2026_Fierro.csv`); ese archivo tiene títulos con comas sin comillas → columnas corridas.
- El usuario a veces trabaja a distancia (Remote Control): enviarle los resultados con SendUserFile.

## Control de resúmenes de proveedores (etiqueta Gmail "Resumen de Cuenta Proveedor", Label_40)
- 18/12/2026: ver `resumenes/Control resúmenes 18-12-2026.md`. **Cargadas el 18/12** (La Mandrágora, Baja Consignación, cuenta corriente): RIV FB 27-32973 ($1.803.060, SINLI mensaje 8597, 88 ej.; precios de lista: No a las bajas), GAR FC C 11-17517 ($111.840, 8 ej., 40 %) y prom FC C 12-2441 ($39.260, 2 ej., 35 %). Gárgola y Prometeo **no vienen por SINLI**: cabecera a mano + CSV (Excel, línea 2; Cantidad 2, Código/ISBN 1, Precio 3, Desc. 4, decimal ".") en `importaciones/`. Con Gárgola se aplicó el criterio de Riverside (No a bajas), no confirmado por el usuario. Pedidas por mail a Prometeo (FC 12-63 y 12-2297) y Riverside (CVF 27-2307). Pendiente: cargarlas cuando lleguen y revisar RIV 32927. `fierro-cli buy bill search --filter provider_code=XXX --output json` lista (paginar con --offset).
- **Regla permanente (18/12/2026)**: en cada control de resúmenes, a los hilos de la etiqueta "Resumen de Cuenta Proveedor" (Label_40) cuyas facturas del próximo vencimiento ya están cargadas en Fierro se les pone la etiqueta **"Resumen conciliado para cancelar"** (Label_28) **y se les quita "Resumen de Cuenta Proveedor"** (la reemplaza; pedido del usuario 18/12). Si falta alguna factura (o NC) del resumen, no se etiqueta. Hilo con dos proveedores (Ciraolo: Corregidor + Prometeo) se etiqueta solo cuando ambos están completos. Etiquetados el 18/12: Gárgola, Grupal, Siglo XXI, Carbono (carb, FC 6-10429 $417.300, ya estaba cargada). Sin etiquetar: Riverside (falta NC 2307, revisar FB 32927), Prometeo y Ciraolo (faltan FC 63 y 2297).
- **Resumen de Gonzalo Navarro** (representante de AI, Albatros, Colihue, El Ateneo, GC, Grupal, Imaginador, Kier, V&R; un solo mail "RESUMEN DE CUENTAS" con un PDF, 19/12/2026): ver `resumenes/Control Navarro 19-12-2026.md`. Códigos Fierro: ASU, ALB, COL, ATE, hel (GC), GRU, IMA, KIER, VR. Faltan 9 facturas (COL 21901, ATE 40868, GRU 74854, IMA 15708, KIER 3223 y 3347, VR B 19586/19970/19979); pedidas por mail a Navarro el 19/12 (excepto la Kier 3347, cuyo PDF llegó el 10/12 y está en `facturas/proveedores_1912/`). Como es un solo hilo para todas las editoriales, **no se etiqueta como conciliado** hasta que estén todas. Pendiente: cargarlas cuando lleguen. **KIER FC C 0011-00003347 cargada el 19/12** (Baja Consignación, vto 31/12, $40.950, 1 ej. al 35 %, CSV `importaciones/kier_3347.csv`, sin SINLI; id 432224); sin avisos de precio. Fierro pidió reconectar al abrir la factura: Sí.
- **Regla permanente (usuario, 19/12/2026)**: el proceso de control de resúmenes **siempre incluye cargar en Fierro las facturas faltantes** que lleguen (no solo informar). Se pide al proveedor lo que no está y se carga apenas llega.
- **Campo Número en `cu.py`**: no usar Ctrl+A ni `type` de varios dígitos (da "Se ha producido un error en la aplicación"); `Home` + `key` dígito por dígito, clic en el 2.º tramo. Cerrar el diálogo de error sin enviar: copia de `cerrar_ventana.py` con `:5` en lugar de `:7` (el original está fijo en `:7`).
- **Regla de carga (usuario, 21/12/2026)**: bajar y cargar una factura **solo si el remito correspondiente está cargado en Fierro**, o, si es una **baja de consignación**, si cada libro tiene un **remito de consignación con saldo** donde asignarse. No se pregunta "¿contesto Sí al crédito?": si falta remito/saldo, no se carga y se informa qué libro. Verificar antes con `fierro-cli buy remit search --filter book=<id interno>` + `buy remit get <id>` (por renglón: cantidad remitida − `assignedBills` − `assignedReturns`).
- **21/12/2026 Prometeo** (respondió Lorenzo, PDF en `facturas/proveedores_2112/`): FC 12-1557 = $145.470 (igual a Fierro; el resumen de Ciraolo con $145.970 era error). **FC 12-63 ($85.085) y FC 12-2297 ($70.850) NO cargadas**: en la 63, *Historia pública de América Latina* (remito 00006-00013443 ya facturado 1/1); en la 2297, *El político y el científico* y *La política en escena* (sus remitos pendientes ya están facturados/devueltos). Hilo de Ciraolo (1a27999a399c1f01) sigue sin etiqueta conciliado. CSV listos: `importaciones/prom_63.csv`, `prom_2297.csv`.
- **Riverside NC CVF B 0027-00002307** (−$144.485, 4 libros, 45 %, obs. SO0011540 - 84054324): no corresponde a ninguna factura firme en Fierro; Flavia respondió el 18/12 sin adjuntar nada. NC preparada en Fierro **sin guardar**; PDF en `facturas/proveedores_1912/`. Pendiente decidir si se consulta a Flavia (ctasctes@riverside-agency.com.ar).
- **Regla permanente (usuario, 21/12/2026)**: en la conciliación de cuentas corrientes de proveedores, cuando una factura no se puede cargar porque a algún libro no le queda remito de consignación con saldo (o falta el remito), **se pide al proveedor el Kardex** (movimiento de consignación) de esos títulos, por mail en el mismo hilo, citando factura, título e ISBN. Hecho con Prometeo el 21/12 (FC 63 y 2297). Al llegar el Kardex, cargar la factura si permite asignar.
- **Big Sur (PEYHACHE S.A., proveedor `BIG`, remitentes recordatorios@duemint.com y no-responder@big-sur.net)**: las facturas llegan como PDF de no-responder@big-sur.net; "Firme" va sobre su remito y "Descargo de consignación" es Baja Consignación (CSV en `importaciones/big_*.csv`, sin SINLI). **21/12/2026 cargadas** FC B 0005-00014935 ($1.566.780, firme, sobre RE 00007-00032075; *El nudo materno* tiene 3 fichas y se agrega a mano), 0005-00014940 ($1.121.940) y 0012-00000629 ($791.580). Precios de lista: No a las bajas. Con "Agregar remito" la factura toma precios de lista: es mejor importar el CSV. En Fierro siguen Pendientes 0012-00000336, 0005-00014176 y 0005-00014591, que Big Sur ya no reclama (revisar pagos).
- **OCR de avisos de precio**: ampliar el recorte 3× antes de tesseract (si no, lee mal el segundo importe).
- **22/12/2026 conciliación PRH** (estado de cuenta 21/12 de las cuentas 2013788221/2113788221, `resumenes/Conciliacion PRH 22-12-2026.md`): cargadas FC B 00016-00083467 (firme, LIBRERIA, por SINLI 8614; letra A→B; el PDF dice remito 00030-00709368) y FG B 00016-00083457 (Quilmes, DISTRIBUIDORA, $2.535.187, 126 ej.). Pendientes: 83171 (sin cargar a propósito), FC 83542 (SINLI 8689, no está en el estado), 82548 que PRH aún muestra impaga (OP 4993 sin pago asignado). Al abrir la FC desde la barra, **mirar primero qué barra de íconos hay** (FC está en 294,45 solo en la pestaña Facturas de compra).
- **PRH FC 83171** ($16.409.596,05, 03/12, "O. Compra: LIQ oct" = baja de consignación, LIBRERIA): NO cargada. El 22/12 el saldo de consignación (remitos Pendiente de SUC2, `provider_ref=SUD`) no alcanza para 94 títulos / 159 ej. (`resumenes/83171 titulos sin saldo de consignacion.csv`; el CSV del 14/12 listaba solo 28, no se resolvió la diferencia). Kardex pedido a Mariana Labati (hilo "ND y Sabana", 22/12). Al llegar: asignar y cargar con "Baja Consignación" por CSV, luego etiquetar el estado de cuenta (hilo 1a295b85ee214079) como conciliado.
- **30/12/2026 reclamo de Santillana** (cliente 29226, cobranza@santillana.com, hilo 1a2c84fc1f919cb9): único vencido FC B 00019-00119442 ($2.942.225, liquidación de consignación). **Sigue sin cargar**: en remitos `san`/`gs` Pendiente hay saldo para 94 de 155 ej.; faltan 61 en 34 títulos (`resumenes/119442 titulos sin saldo de consignacion.csv`), y ninguno de sus remitos 2140… está en Fierro. El 30/12 se pidió a lalvarez@santillana.com (cc cobranza y calvarellos) copia de los 21 remitos y el Kardex. Al llegar: cargar remitos (ver sección de remitos) o asignar, cargar la FC (CSV `facturas/santillana/santi_119442.csv` + renglones de `santi_119442.man`, ISBN:cant:precio:dto) y avisar para pagar. El 09/12 Santillana respondió "CUENTA BLOQUEADA" a un pedido de reposición.

## Paquete de reservas de Mercado Libre

- Pedido del usuario (22/12/2026): paquete con las reservas **pendientes** de Mercado Libre, 1 ej. por reserva, con el precio de la reserva.
- `fierro-cli sale reservation search --filter source=2 --filter item_status=0 --limit 200 --output json` (source 2 = Mercado Libre, estado 0 = Pendiente);
  `sale reservation get <id>` da libro (`items[].product.id`) y `price`. Paquete tipo **6 (Grupos)** con `packet create --file` (JSON `{name, type, items:[{product, quantity, price}]}`).
- **Nombre con fecha y hora** (a veces se hacen varios en un día): `Reservas Mercado Libre pendientes dd-mm-aaaa HH:MM`.
- `packet create` no renombra ni borra: si hay que corregir, lo hace el usuario en Compras > Paquetes. Primero: **24901** (22/12/2026, 4 títulos).
