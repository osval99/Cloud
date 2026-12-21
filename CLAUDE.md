# Cloud — Osvaldo Scholer

Repositorio personal con varios proyectos independientes, uno por carpeta.
Cada carpeta puede tener su propio `CLAUDE.md` con el detalle; leerlo antes de trabajar en ella.

## Preferencias de trabajo
- Responder siempre en español.
- Explicaciones breves y precisas.
- Nunca inventar resultados: si algo no se verificó o falló, decirlo.
- Si no se conoce una respuesta, buscar en fuentes confiables de internet.
- Ante una tarea nueva, hacer primero las preguntas necesarias para realizarla bien.
- Al terminar un trabajo, enviar notificación a la app del celular.
- **Firmar siempre los mails con su nombre de pila, "Osvaldo"**; nunca "Mandrake Distribuidora" ni otra firma de empresa.
- **En CADA mensaje que nombra un archivo** (PENDIENTES, RAROS, SALDOS, listas…) adjuntarlo con SendUserFile, aunque
  sea un cierre corto o ya se haya mandado antes. Un link markdown solo no alcanza. Nunca imágenes, capturas ni
  tablas en el chat para mostrar un archivo: siempre el archivo original. (Lo pidió varias veces; no hacérselo repetir.)

## Mantener el contexto al día
Al terminar cada tarea, antes del commit final:
- Actualizar el `CLAUDE.md` de la carpeta trabajada con lo nuevo: decisiones tomadas,
  estado actual, pendientes y datos que hagan falta en la próxima sesión.
- Si la carpeta no tiene `CLAUDE.md`, crearlo.
- Si cambia algo general (un proyecto nuevo, una preferencia), actualizar este archivo.
- Borrar lo que quedó obsoleto; no acumular historial.
- Subir el cambio junto con el trabajo y abrir el PR contra `add-readme` (la rama principal).
- Terminar siempre la sesión con un recordatorio, en el chat y en la notificación al celular:
  `Recordá mergear el PR: <link al PR>`.

## Proyectos
| Carpeta | Descripción |
|---------|-------------|
| `afinador/` | PWA de afinador por micrófono (guitarra estándar + cromático, La ajustable, tono de referencia) |
| `bot-whatsapp/` | Bot de WhatsApp de La Mandrágora: precio, stock, horarios y asesoramiento con Google Books (en diseño) |
| `busqueda-ssd/` | Búsqueda periódica del SSD externo más barato en Mercado Libre (top 10 + Excel) |
| `datos-tecnicos-libros/` | Buscar datos técnicos de libros a partir de ISBNs (en definición) |
| `escaner-fierro/` | PWA que escanea códigos de barra y los pasa a Fierro |
| `fierro/` | Manejo del ERP Fierro por pantalla (`cu.py`, reposición, facturas de compra); se usa desde `~/fierro-claude/` (enlaces) |
| `finanzas/` | Estrategia de manejo de liquidez en pesos |
| `lector-partituras/` | PWA "Atril": lector de partituras (PDF, imágenes, MusicXML con reproducción) con setlists, anotaciones y metrónomo |
| `mantenimiento-pc/` | Datos y tareas de mantenimiento de la PC (Windows 10) |
| `metronomo/` | PWA de metrónomo (compás, acentos, subdivisiones, tap tempo, entrenador, presets) |
| `pomodoro/` | PWA de temporizador pomodoro configurable (duraciones, ciclos, sonido, historial del día) |
| `pvp-libros/` | PVP en pesos de listas de libros por ISBN (Cúspide) |
| `vuelos-baratos/` | Búsqueda periódica (tarea en la nube cada 3 días) de aéreos baratos a Brasil desde BUE y ROS, fechas fijas + ofertas vs. historial |
| `precios-mandrake/` | Scripts Python para actualizar precios de Librería Mandrake vía Gmail |

## Entorno
- Las sesiones de Claude Code corren en la nube y no recuerdan conversaciones anteriores:
  todo contexto que deba persistir se guarda en este archivo o en el `CLAUDE.md` de cada carpeta.
- La PC del usuario es Windows 10 (rutas tipo `C:\Users\osval\...`); los scripts deben funcionar ahí.
- Además tiene otra computadora, "PcOsvaldo", con **Ubuntu 24.04** instalado directo (no es máquina virtual ni WSL) (home `/home/oficina1`), que se puede
  conectar a las sesiones de la nube por Remote Control. Carpetas compartidas: `Cloud`,
  `CLAUDE MIO`, `fierro-claude`. Desde la nube solo da comandos y archivos (no el navegador
  integrado: para usarlo, abrir la sesión desde la app de escritorio).
- No versionar credenciales (`credentials.json`, `token.json`, etc.).
