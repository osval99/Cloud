# Reimporta tandas ya aplicadas SOLO para anotar las filas cuyo precio en Fierro es $0 (aparecen con
# variación 0 y se habían quitado junto con los ceros). No aplica nada: al final Cancela la grilla.
# Uso: python3 repasar_sin_precio.py <desde> <hasta>
import csv, re, sys, time
sys.path.insert(0, '/home/oficina1/Cloud/precios-mandrake')
import cargar_fierro as ft, quitar_bloques as qb, quitar_ceros_fierro as c, cargar_tandas as ct

def pesos(t):
    d = re.sub(r'[^0-9,]', '', t or '').split(',')[0]
    return int(d) if d.isdigit() else None

def orden_precio_asc():
    for _ in range(3):
        qb.POS[0] = None; qb.ir(0); a = c.leer(); qb.ir('fin'); b = c.leer()
        va, vb = pesos(a[0]['viejo']), pesos(b[-1]['viejo'])
        if va is not None and vb is not None and va <= vb and va == 0 or (va is not None and vb is not None and va < vb):
            return a
        ft.cu('click', 730, 539); time.sleep(3)
    raise SystemExit('No pude ordenar por Precio predeterminado ascendente')

def cancelar():
    ft.cu('click', 1280, 646); time.sleep(4)
    ft.cu('click', 70, 82); time.sleep(2); ft.cu('click', 500, 158); time.sleep(1)
    ft.cu('click', 1272, 266); time.sleep(5)
    if qb.contador(): raise SystemExit('La grilla no quedó vacía tras Cancelar')

def una(n, reg):
    ct.caps_off(); ft.preparar(n); ft.finish(n); ct.caps_off()
    # errores: ya están guardados de la carga real; cerrar resultados sin guardar
    ft.esperar('Resultados de la importación de precios', 10); ft.cu('click', 988, 567); time.sleep(2)
    n_filas = qb.contador(); print('filas', n_filas)
    if not n_filas: return 0
    qb.NFILAS[0] = n_filas
    orden_precio_asc()
    k = qb.registrar(0, lambda r: f'tanda {n}: sin precio en Fierro' if qb.sin_precio(r) else None, reg, False)
    print(f'tanda {n}: {k} sin precio en Fierro')
    cancelar()
    return k

if __name__ == '__main__':
    with open(f'{ft.DIR}/QUITADOS_{ft.NOM}.csv', 'a', newline='', encoding='utf-8-sig') as fh:
        reg = csv.writer(fh)
        for n in range(int(sys.argv[1]), int(sys.argv[2]) + 1):
            print(f'===== repaso tanda {n} {time.strftime("%H:%M:%S")}', flush=True)
            una(n, reg); fh.flush()
