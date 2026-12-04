#!/bin/bash
# Actualización mensual de precios (Mandrake) — la corre el cron de la PC el último día de cada mes.
# crontab:  56 21 28-31 * * /home/oficina1/Cloud/precios-mandrake/precios_mensual.sh
# Uso manual:  ./precios_mensual.sh          (solo actúa si mañana es día 1)
#              ./precios_mensual.sh forzar   (corre igual, para pruebas o recuperar una corrida)
set -u
DIR="$(cd "$(dirname "$0")" && pwd)"
export PATH="$HOME/.local/bin:$HOME/.npm-global/bin:/usr/local/bin:/usr/bin:/bin:$PATH"
[ -f "$HOME/.config/claude-cron.env" ] && . "$HOME/.config/claude-cron.env"   # CLAUDE_CODE_OAUTH_TOKEN=...

# 1. ¿Mañana es día 1? (el cron corre del 28 al 31)
if [ "${1:-}" != "forzar" ] && [ "$(date -d tomorrow +%d)" != "01" ]; then
    exit 0
fi

# No arrancar si ya hay otra corrida de este script en marcha (Fierro no se puede usar de a dos)
pgrep -f precios_mensual.sh > "/tmp/precios_mensual.$$" 2>/dev/null
if grep -vx -e "$$" -e "$PPID" "/tmp/precios_mensual.$$" | grep -q .; then
    rm -f "/tmp/precios_mensual.$$"; exit 0
fi
rm -f "/tmp/precios_mensual.$$"

MES=$(date -d tomorrow +%Y-%m)
mkdir -p "$DIR/logs" "$DIR/$MES"
LOG="$DIR/logs/precios_$MES.log"
exec >>"$LOG" 2>&1
echo "=== $(date '+%F %T') inicio precios $MES ==="

# 2. Fierro tiene que tener la sesión iniciada en la pantalla :5 ("Fierro (Claude)")
if ! DISPLAY=:5 xwininfo -root -tree 2>/dev/null | grep -q '"FIERRO - '; then
    MSG="Cancelado: Fierro sin sesión iniciada en la pantalla \"Fierro (Claude)\". Correr a mano: $DIR/precios_mensual.sh forzar"
    echo "$MSG"
    [ -f "$DIR/$MES/RESUMEN_$MES.md" ] || printf '# Precios %s\n\n%s\n' "$MES" "$MSG" > "$DIR/$MES/RESUMEN_$MES.md"
    exit 2
fi

# 3. Claude Code sin ventana, con el pedido de prompt_precios_mensual.md
command -v claude >/dev/null || { echo "ERROR: no encuentro el comando claude"; exit 3; }
cd "$DIR" || exit 4
PROMPT="$(sed "s/AAAA-MM/$MES/g" "$DIR/prompt_precios_mensual.md")"
claude -p "$PROMPT" --permission-mode bypassPermissions --output-format text
RC=$?
echo "=== $(date '+%F %T') fin (código $RC) ==="
exit $RC
