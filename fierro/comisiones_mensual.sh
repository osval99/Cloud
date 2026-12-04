#!/bin/bash
# Comisiones mensuales de Lautaro y Male — la corre el cron de la PC el día 10 a la 1:00.
# crontab:  0 1 10 * * /home/oficina1/Cloud/fierro/comisiones_mensual.sh
# Uso manual:  ./comisiones_mensual.sh            (liquida el mes anterior)
#              ./comisiones_mensual.sh 2026-11    (liquida ese mes)
set -u
DIR="$(cd "$(dirname "$0")" && pwd)"
export PATH="$HOME/.local/bin:$HOME/.npm-global/bin:/usr/local/bin:/usr/bin:/bin:$PATH"
[ -f "$HOME/.config/claude-cron.env" ] && . "$HOME/.config/claude-cron.env"   # CLAUDE_CODE_OAUTH_TOKEN=...

MES="${1:-$(date -d "$(date +%Y-%m-01) -1 day" +%Y-%m)}"
OUT="$DIR/comisiones"
mkdir -p "$OUT" "$DIR/logs"
LOG="$DIR/logs/comisiones_$MES.log"
exec >>"$LOG" 2>&1
echo "=== $(date '+%F %T') inicio comisiones $MES ==="

# Fierro tiene que tener la sesión iniciada en la pantalla :5 ("Fierro (Claude)")
if ! DISPLAY=:5 xwininfo -root -tree 2>/dev/null | grep -q '"FIERRO - '; then
    MSG="Cancelado: Fierro sin sesión iniciada en la pantalla \"Fierro (Claude)\". Correr a mano: $DIR/comisiones_mensual.sh $MES"
    echo "$MSG"
    printf '# Comisiones %s\n\n%s\n' "$MES" "$MSG" > "$OUT/RESUMEN_comisiones_$MES.md"
    exit 2
fi

command -v claude >/dev/null || { echo "ERROR: no encuentro el comando claude"; exit 3; }
cd "$DIR" || exit 4
PROMPT="$(sed "s/AAAA-MM/$MES/g" "$DIR/prompt_comisiones_mensual.md")"
claude -p "$PROMPT" --permission-mode bypassPermissions --output-format text
RC=$?
echo "=== $(date '+%F %T') fin (código $RC) ==="
exit $RC
