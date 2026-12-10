# afinador

PWA de afinador por micrófono, pensada sobre todo para guitarra en afinación estándar.
HTML + JS puro, sin dependencias ni build (misma estructura que `metronomo/` y `pomodoro/`).

## Archivos
- `index.html`: toda la app (estilos, detección de altura, interfaz y tono de referencia).
- `manifest.json`, `icon.svg`, `sw.js`: instalación como app y funcionamiento offline.

## Funciones (elegidas por el usuario)
- Modo Guitarra (60–2100 Hz): si la nota está a ≤50 cents de una cuerda al aire (E2 A2 D3 G3 B3 E4)
  compara con esa cuerda; si no (armónicos, notas pisadas) muestra la nota cromática, y si está a
  ≤3 semitonos de una cuerda avisa "Lejos de la Nª: tensá/aflojá bastante". Marca ✓ la cuerda
  que se mantuvo afinada 0,6 s. Tocar un botón de cuerda hace sonar su nota 3 s (tono de referencia).
- Modo Cromático: cualquier nota de 40 a 4200 Hz; botón "Tocar nota" repite la última detectada.
- La4 ajustable 430–450 Hz (440 por defecto). Nombres Do Re Mi o C D E.
- Aguja ±50 cents, cents con un decimal, Hz medidos y objetivo; verde = ±2 cents, naranja ≤10.
- Indicaciones "tensá / aflojá". `localStorage`: clave `afin.cfg`.

## Detalles técnicos
- Algoritmo YIN (umbral 0,12) con interpolación parabólica, ventana de 4096 muestras,
  análisis cada 60 ms, mediana de las últimas 7 lecturas (se reinicia si salta >60 cents).
- Micrófono sin cancelación de eco, supresión de ruido ni control de ganancia; filtro pasa-altos 35 Hz.
- Mientras suena el tono de referencia no analiza (para no escucharse a sí mismo).
- Wake Lock para que no se apague la pantalla.
- El código del detector está entre `/*DETECT-START*/` y `/*DETECT-END*/` para probarlo con Node.

## Estado
- Probado en Node con señales sintéticas tipo cuerda (6 cuerdas × ±30 cents): error máx. 0,25 cents.
- Probado con Playwright y micrófono simulado (La2 +5 cents): muestra La2 +5,0, cuerda 5ª;
  cromático, nombres en inglés y La=442 (−2,9 cents) correctos; sin errores de consola.
- Dic 2026: el usuario reportó que no tomaba armónicos agudos. Causa: en modo Guitarra el límite
  era 1200 Hz (el armónico del traste 5 de la 1ª da 1318 Hz y se leía una octava abajo) y todo se
  forzaba a la cuerda al aire más cercana. Arreglado y probado con señales simuladas de armónicos
  (×2 a ×6 de la 1ª cuerda) y en navegador con micrófono simulado. Falta confirmación en el celu.
- Funciona en el celu del usuario (Android, Chrome) tras habilitar el permiso del micrófono.

## Dónde se usa
- El micrófono exige HTTPS (o localhost). Los artifacts de claude.ai bloquean el micrófono.
- Publicado con GitHub Pages (el repo es público y Pages ya está activado):
  https://osval99.github.io/Cloud/afinador/ — se actualiza solo al mergear a `add-readme`.
  La URL no se pudo abrir desde la sesión en la nube (red bloqueada); confirmar en el celu.
- Netlify descartado: el usuario no pudo crear cuenta.
- Al cambiar archivos, subir la versión de caché en `sw.js` (ahora `afinador-v3`).
- PC sin internet: `python -m http.server 8000` DENTRO de `afinador` y abrir http://localhost:8000.
