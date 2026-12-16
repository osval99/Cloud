---
name: reposicion
description: Arma el pedido de reposición de libros de La Mandrágora desde Fierro (ventas de 3, 6 y 12 meses ponderadas, días con stock, solo carácter LINEA), con fierro-cli, deja un paquete y, con el visto bueno del usuario, lo pasa a pedido. Usar cuando el usuario pida reponer, armar pedidos de reposición o "/reposicion".
---

# Pedido de reposición (La Mandrágora, LINEA)

Seguir CLAUDE.md (reglas, secciones "fierro-cli y Cruz" y "Reposición de libros", que tiene las **reglas vigentes de cálculo**: ventanas 3/6/12 meses 50/30/20 × confianza, redondeo al más cercano, piso de 2 sin stock, 1 si hubo una sola operación, pocos días con stock → 2 si se vendió dentro de los 30 días del ingreso y si no 1, y **lo consignado no es stock ni se descuenta**). Argumentos opcionales del usuario:
proveedor(es) (código Fierro, ej. `san`), fecha "hasta" (por defecto hoy), cobertura (90) y demora (10).

## 1. Calcular con fierro-cli (sin pantalla)

```
python3 -I reposicion_cli.py --desde dd/mm/aaaa --hasta dd/mm/aaaa [--proveedor san] [--paquete]
```

- Desde = mismo día 3 meses antes (el script trae solo las ventanas de 6 y 12 meses). Si el proveedor no se sabe: `fierro-cli provider search <nombre> --output json`
  (correr desde `/tmp`). Sin `--proveedor` trae toda la librería (más lento: cuenta operaciones de cada libro con 2+ ventas).
- Si fierro-cli dice que falta sesión o la clave es inválida: pedirle al usuario `/opt/bin/fierro-cli config login`
  (nunca escribir la clave).
- El script: trae libros LINEA vendidos en La Mandrágora, cuenta **operaciones** (días distintos con venta), descuenta
  solo lo pendiente de pedidos **enviados** (nota "Enviado el…") de los últimos 30 días y **sin ninguna entrega**, aplica **mínimo 2 si no hay stock**, corre `reposicion.py` y deja
  `pedidos/reposicion_<prov>_<fecha>_detalle.xlsx` y `…_resumen.xlsx`. Con `--paquete` crea el paquete
  "Reposición <prov> <fecha>" (tipo Grupos). Los paquetes se crean sin preguntar.

Revisar los títulos con más ejemplares, la columna "Tendencia" y la columna "Revisar" (stock negativo, sin días con stock, pocos días con stock,
proveedor dado de baja). Si hace falta ver una venta: `fierro-cli stock movement search --filter book=<id>
--filter sucursal=SUC3 --filter date=aaaa-mm-dd..aaaa-mm-dd --output json`.

## 2. Entregar

Enviar `…_detalle.xlsx` (y `…_resumen.xlsx` si hay varios proveedores) con SendUserFile. En el mensaje: período, títulos,
ejemplares, importe a PVP, nombre del paquete (el número no se ve en pantalla) y lo que conviene revisar.

## 3. Pasar el paquete a pedido (solo con el OK del usuario)

1. Pantalla virtual (`:5`, o `:6` si está ocupada) con sesión del usuario. Compras > Pedidos > Pedidos > `ctrl+n`.
2. Proveedor + Tab. Tipo **Consignación** o Firme, según lo que diga el usuario.
3. **Sucursal: LIBRERIA si el proveedor es Planeta (`PLA`), PRH (`SUD`) o Santillana (`san`/`gs`)** (se reconsignan a
   La Mandrágora); el resto, La Mandrágora.
4. Ventana Activa > **Agregar paquete**: tildar "Los últimos días", escribir el nombre, Buscar, elegir el paquete, Aceptar →
   **"Solo cantidades"** (Fierro pone precios y descuentos del proveedor). Los diálogos no salen en `shot`: `cu.py ventanas` + `shotwin`.
5. Verificar Cantidad y Total contra el cálculo. **No guardar sin el visto bueno.** Con el OK: Aceptar → aviso de pedidos
   pendientes viejos: Sí → "¿guardar?": Sí → "¿imprimirlo?": No. Verificar con `fierro-cli buy order search --identifier <n>`.

Ejemplo: 09/12/2026, Santillana, 20 títulos / 52 ej. / $1.442.200 → pedido **3662** (consignación, LIBRERIA).
