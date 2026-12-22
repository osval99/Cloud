Comisiones 2026-11: Male $110.066,86 – Lautaro $231.481,74

Período: 01/11/2026 a 30/11/2026 (fecha de venta de Fierro), comprobantes no anulados. Datos sacados con fierro-cli
el 10/12/2026 (solo consultas). Detalle en `comisiones_2026-11.xlsx`, que tiene las solapas "Desglose por punto de venta"
y "Detalle comprobantes".

| Vendedor | Ventas | NC | Base | % | Comisión propia | Plus encargado | Total a cobrar |
|---|---:|---:|---:|---:|---:|---:|---:|
| Male (Malena Richiger) | $ 11.006.686,44 | $ 0,00 | $ 11.006.686,44 | 1 % | $ 110.066,86 | — | **$ 110.066,86** |
| Lautaro (Lautaro Gomez) | $ 13.089.382,36 | $ 947.894,20 | $ 12.141.488,16 | 1 % | $ 121.414,88 | $ 110.066,86 | **$ 231.481,74** |

Total de Lautaro = $ 121.414,88 de comisión propia + $ 110.066,86 de plus por encargado (igual a lo que cobra Male).

## Dudas (para que las decida Osvaldo)

1. **Vendedor = usuario que cargó el comprobante.** En Fierro, Male y Lautaro **no figuran como vendedores**. El reporte
   "Facturas de venta por vendedor" pone casi todo en "SIN VENDEDOR" (`reporte_ventas_por_vendedor_2026-11.txt`).
   Por eso tomé el **usuario** que cargó cada factura o NC: "Malena Richiger" (364 FC) y "Lautaro Gomez" (382 FC y 2 NC).
   Confirmar que ese es el criterio.
2. **Facturas mayoristas (punto de venta 0003 "FC Electrónica Mayorista")**: las cargaron ellos, pero son ventas a
   librerías y clientes. Están **incluidas** en el cálculo de arriba.
   - Male: $ 570.845,00 (de esos, $ 134.100 con vendedor "Depósito": FC 0003-1188, Javier Silva).
   - Lautaro: $ 2.574.070,75. Incluye FC 0003-1178 a Trobriand por $ 1.189.194 y $ 672.699,25 con vendedor "Depósito"
     (FC 0003-1160, 1161, 1168, 1172, 1181 y 1186, a El Aleph, Macedonio y Javier Silva).
   - Si van **solo mostrador e interno**, Male cobra $ 104.358,41 (base $ 10.435.841,44). Lautaro cobra $ 104.614,13 propia
     (base $ 10.515.311,61 − NC $ 53.899 = $ 10.461.412,61) + $ 104.358,41 de plus = **$ 208.972,54**.
3. **NC de Lautaro**:
   - NC 0003-00000013 (30/11, $ 893.995,20, Trobriand) es sobre la FC 0003-1178 mayorista del 16/11.
   - NC 0002-00000075 (13/11, $ 53.899, Consumidor Final, sin factura asociada). Hay dos FC mayoristas iguales de
     $ 53.899 a Consumidor Final (0003-1175 y 1176): puede ser una factura duplicada y anulada con esa NC.
4. **"Interno cooperativa"** (Male $ 952.954,03 en 83 FC, Lautaro $ 28.500 en 4 FC): son facturas del punto de venta
   interno. Están incluidas; confirmar si comisionan.
5. **IVA**: los importes son totales de los comprobantes, tal como los guarda Fierro (los libros están exentos). No separé
   IVA de otros artículos.
6. **Fecha**: se usó la "fecha de venta" de Fierro (jornada según el cierre diario), no la fecha calendario. Las NC del
   mes de otros usuarios sobre facturas de octubre no afectan a Male ni a Lautaro.
7. Se usó fierro-cli en lugar de la pantalla :5. El reporte "por vendedor" de Fierro suma pagos ($ 113.896.491,50 en
   total), mientras que acá se sumaron importes de comprobantes. El total de las 1.566 FC del mes da $ 116.734.584,70.
