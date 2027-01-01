# Actualización de precios 2027-01 (corrida automática 31/12/2026, 21:56)

## Estado: **NO SE HIZO NADA — Gmail sin acceso**
- `token.json` venció otra vez: `invalid_grant: Bad Request` al primer pedido a la API (se había reautorizado el 1/12/2026).
  No hay otro acceso a Gmail en esta corrida (sin conector), así que no se pudo ver qué mails tienen
  "PRECIOS PARA ACTUALIZAR" ni bajar adjuntos.
- No se cargó nada en Fierro, no se cambió ninguna etiqueta, no se mandó el mail de promociones.
  No se armaron PROMOCIONES ni PENDIENTES (no hay datos). No existía RESPUESTAS_2027-01.md (paso 11: nada que aplicar).
- Tampoco se cargó la Periférica de enero (no depende del mail, pero se deja para la corrida completa, así no se carga
  una sola lista a ciegas).

## Pendiente para Osvaldo
- **Reautorizar Gmail**: en la PC Linux, `cd ~/Cloud/precios-mandrake && rm token.json && python3 bajar_adjuntos.py`
  y hacer el login con **mandrake.dis@gmail.com**. Después correr `./precios_mensual.sh forzar` (o pedirlo en una sesión).
- Causa probable: la app OAuth `mandrake-precios` está en modo "Prueba" en Google Cloud, y ahí los tokens se revocan
  a los 7 días. Para que no vuelva a pasar: Google Cloud Console > APIs y servicios > Pantalla de consentimiento OAuth >
  "Publicar aplicación" (pasarla a Producción). No se verificó el modo; es la causa típica de este error.
