# Carga varias tandas seguidas en Fierro, desatendido.
# Uso: python3 cargar_tandas.py <desde> <hasta>     (carpeta en /tmp/fierro_tandas/dir.txt)
# Por tanda: preparar -> finish -> errores -> orden por Variación descendente -> quitar_bloques (subas >50%,
# ceros y bajas, registradas en QUITADOS_) -> aplicar -> verificar 4 ISBN al azar.
# Si una fase falla, reintenta la tanda una vez (cancelando lo que haya quedado abierto); si vuelve a fallar,
# la anota en FALLIDAS_<carpeta>.txt y sigue con la siguiente.
import subprocess, sys, time, os
sys.path.insert(0, '/home/oficina1/Cloud/precios-mandrake')
import cargar_fierro as ft, quitar_bloques as qb, verificar_precios as vp

def caps_off():
    out = subprocess.run(f'DISPLAY={ft.DISP} xset q', shell=True, capture_output=True, text=True).stdout
    if 'Caps Lock:   on' in out: ft.cu('key', 'Caps_Lock'); print('  [Caps Lock desactivado]')

def orden_desc():
    """Verifica orden descendente real (la flecha puede mentir tras una importación nueva):
    arriba, al medio y abajo, cada vista ordenada y entre sí."""
    for _ in range(3):
        qb.POS[0] = None
        n = qb.contador() or 0
        vistas = []
        for p in (0, max(n // 6, 0), 'fin'):
            qb.ir(p); vistas.append(qb.vars_vista())
        todo = [x for v in vistas for x in v]
        pares = [(todo[i], todo[i + 1]) for i in range(len(todo) - 1)]
        buenos = sum(1 for a, b in pares if a is not None and b is not None and a >= b)
        if buenos >= len(pares) - 2 and None not in (todo[0], todo[-1]) and todo[0] >= todo[-1] \
                and vistas[1][0] is not None and todo[0] >= vistas[1][0] >= todo[-1]:
            return   # tolera 1-2 lecturas de OCR erradas (ej. signo perdido)
        print('  no está en orden descendente:', vistas, '-> clic en Variación'); ft.cu('click', 960, 539); time.sleep(3)
    raise SystemExit('No pude dejar la grilla en orden descendente')

def limpiar():
    """Cierra diálogos y descarta una grilla a medio cargar."""
    for _ in range(3):
        v = [x for x in ft.ventanas().values() if x not in ('fierro', 'FIERRO - Predeterminado ')]
        if not v: break
        ft.cu('key', 'Escape'); time.sleep(2)
    if qb.contador():
        print('  grilla con filas: Cancelar y reabrir la lista')
        ft.cu('click', 1280, 646); time.sleep(4)
        ft.cu('click', 70, 82); time.sleep(2); ft.cu('click', 500, 158); time.sleep(1)
        ft.cu('click', 1272, 266); time.sleep(5)

def una(n):
    caps_off(); ft.preparar(n); ft.finish(n); caps_off(); ft.errores(n); time.sleep(2)
    if not qb.contador():
        print(f'tanda {n}: ninguna fila vinculada'); return
    orden_desc()
    qb.main(n, 50.0, False)
    if qb.contador():
        ft.aplicar(n); time.sleep(3)
        vp.main(n, 4)
    else:
        print(f'tanda {n}: no quedó nada para aplicar')

if __name__ == '__main__':
    for n in range(int(sys.argv[1]), int(sys.argv[2]) + 1):
        if not os.path.exists(f'{ft.DIR}/{ft.NOM}_tanda{n}.csv'): continue
        print(f'===== tanda {n} {time.strftime("%H:%M:%S")}', flush=True)
        for intento in (1, 2):
            try:
                una(n); print(f'===== tanda {n} OK {time.strftime("%H:%M:%S")}', flush=True); break
            except (SystemExit, Exception) as e:
                print(f'!!!!! tanda {n} intento {intento} falló: {e}', flush=True)
                time.sleep(30); limpiar()
                if intento == 2:
                    open(f'{ft.DIR}/FALLIDAS_{ft.NOM}.txt', 'a').write(f'tanda {n}: {e}\n')
