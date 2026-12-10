#!/bin/bash
# Comisiones mensuales de Lautaro y Male — la corre el cron de la PC el día 10 a la 1:00.
# crontab:  0 1 10 * * /home/oficina1/Cloud/fierro/comisiones_mensual.sh
# Uso manual:  ./comisiones_mensual.sh            (liquida el mes anterior)
#              ./comisiones_mensual.sh 2026-11    (liquida ese mes)
# Desde el 10/12/2026 calcula con comisiones.py (reportes de fierro-cli): no usa Claude ni la pantalla :5.
set -u
DIR="$(cd "$(dirname "$0")" && pwd)"
export PATH="/opt/bin:$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin:$PATH"

MES="${1:-$(date -d "$(date +%Y-%m-01) -1 day" +%Y-%m)}"
mkdir -p "$DIR/comisiones" "$DIR/logs"
LOG="$DIR/logs/comisiones_$MES.log"
exec >>"$LOG" 2>&1
echo "=== $(date '+%F %T') inicio comisiones $MES ==="
cd /tmp || exit 4
python3 -I "$DIR/comisiones.py" "$MES"
RC=$?
if [ $RC -ne 0 ]; then
    printf '# Comisiones %s\n\nError al calcular (código %s). Ver %s. Correr a mano: %s/comisiones_mensual.sh %s\n' \
        "$MES" "$RC" "$LOG" "$DIR" "$MES" > "$DIR/comisiones/RESUMEN_comisiones_$MES.md"
fi
echo "=== $(date '+%F %T') fin (código $RC) ==="
exit $RC
