# metronomo

PWA de metrónomo configurable. HTML + JS puro, sin dependencias ni build (misma estructura que `pomodoro/`).

## Archivos
- `index.html`: toda la app (estilos, lógica y sonidos sintetizados con Web Audio).
- `manifest.json`, `icon.svg`, `sw.js`: instalación como app y funcionamiento offline.

## Funciones (elegidas por el usuario: uso general, 30–300 BPM)
- Velocidad: número grande, deslizador, botones ±1/±5, flechas del teclado y nombre italiano (Allegro, etc.).
- Tap tempo: promedia los últimos 6 toques; se reinicia si pasan más de 2 s (tecla T).
- Compás 1–12 / 2, 4 u 8. Cada tiempo es un círculo que se toca: acento → normal → silencio.
  En 6/8, 9/8 y 12/8 acentúa cada 3 por defecto. El BPM se refiere a la figura del denominador.
- Subdivisiones: ninguna, corcheas, tresillos, semicorcheas (con volumen propio).
- Sonidos: madera, click, beep, cencerro; volumen; destello visual opcional.
- Entrenador: sube X BPM cada N compases hasta un tope.
- Temporizador de práctica: se detiene solo a los N minutos.
- Configuraciones guardadas (nombre + cargar/borrar). Barra espaciadora = iniciar/detener.

## Detalles técnicos
- Programación con "lookahead" (golpes agendados en el reloj de audio, 120 ms adelante);
  el tick corre en un Web Worker para no frenarse con la pestaña en segundo plano.
- Pide Wake Lock para que no se apague la pantalla mientras suena.
- `localStorage`: claves `metro.cfg` y `metro.presets`.
- Necesita HTTPS o localhost para instalarse (service worker).

## Estado
- Probado con Playwright (Chromium): cantidad y orden de golpes con acentos y subdivisión,
  tap tempo, entrenador, ciclo de acentos, presets y persistencia al recargar; sin errores.
- El usuario confirmó que suena en su celular (Android). Precisión rítmica no medida.
- Deploy de GitHub Pages: "success"; la URL pública no se pudo abrir desde la sesión (proxy).

## Dónde se usa
- **Público (para terceros, sin barra de Claude):** https://osval99.github.io/Metronomo/
  Servido por GitHub Pages desde el repo público `osval99/Metronomo` (con M mayúscula: la URL de Pages distingue mayúsculas) (rama `main`, raíz),
  que contiene una copia de `index.html`, `manifest.json`, `sw.js`, `icon.svg` + README.
  Se usó un repo aparte para no exponer el resto de `Cloud` por Pages.
  Al cambiar la app aquí, copiar los archivos a ese repo y hacer push a `main` (Pages se redespliega solo).
  Activar/cambiar Pages lo tiene que hacer el usuario (Settings → Pages): el proxy de la sesión
  bloquea esa API y también github.io (no se puede ver la página desde la nube; sí ver el
  estado del deploy con `gh api repos/osval99/metronomo/actions/runs`).
- **Privado en Claude:** https://claude.ai/artifact/2LQFtuSznC7vBChENxa2Q5 (muestra la barra de claude.ai;
  copia sin service worker ni manifest). Al cambiar `index.html`, volver a publicar esa URL.
- Local: `python -m http.server 8000` DENTRO de la carpeta `metronomo` y abrir http://localhost:8000.

## Estado
- Probado con Playwright (Chromium): cantidad y orden de golpes con acentos y subdivisión,
  tap tempo, entrenador, ciclo de acentos, presets y persistencia al recargar; sin errores.
- El usuario confirmó que suena en su celular (Android). Precisión rítmica no medida.
- Deploy de GitHub Pages: "success"; la URL pública no se pudo abrir desde la sesión (proxy).

## Dónde se usa
- Publicada como página (artifact privado) en https://claude.ai/artifact/2LQFtuSznC7vBChENxa2Q5
  — se abre directo en PC o celular. Es una copia de `index.html` sin service worker ni manifest
  (no hacen falta ahí). Al cambiar `index.html`, volver a publicar esa misma URL.
- Opción local: `python -m http.server 8000` DENTRO de la carpeta `metronomo` y abrir http://localhost:8000.
