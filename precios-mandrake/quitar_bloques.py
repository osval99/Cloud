# Quita bloques enteros de la grilla "Cambios de precio" de Fierro (ordenada por Variación DESCENDENTE).
# Uso: python3 quitar_bloques.py <tanda> [umbral=50] [--prueba]
#   1. registra y quita las filas con variación > umbral (arriba)
#   2. registra las filas con variación < 0 (bajas) y quita todo desde la primera fila con variación <= 0
#      hasta el final (ceros + bajas)
# Lo quitado (salvo ceros) se anota en QUITADOS_<carpeta>.csv para pasarlo a PENDIENTES.
# Selección: clic en la primera fila, rueda del mouse, Shift+clic en la última (1 notch = 3 filas, 4 filas visibles).
# Verifica con el contador "Cambios de precio: N" antes y después de Quitar.
import csv, os, re, subprocess, sys, time
sys.path.insert(0, '/home/oficina1/Cloud/precios-mandrake')
import cargar_fierro as ft, quitar_ceros_fierro as c
from PIL import Image
import ctypes
_x = ctypes.cdll.LoadLibrary('libX11.so.6'); _t = ctypes.cdll.LoadLibrary('libXtst.so.6')
_x.XOpenDisplay.restype = ctypes.c_void_p; _d = ctypes.c_void_p(_x.XOpenDisplay(os.environ.get('CU_DISPLAY', ':5').encode()))
POS = [None]           # posición actual en notches desde arriba (None = desconocida)
NFILAS = [10 ** 9]     # filas en la grilla (para saber cuándo la rueda topa abajo)

def rueda(direc, n):
    """Rueda rápida (4 ms por paso; cu.py tarda 80 ms)."""
    _t.XTestFakeMotionEvent(_d, -1, 500, 600, 0); _x.XFlush(_d)
    b = 4 if direc == 'up' else 5
    for _ in range(n):
        _t.XTestFakeButtonEvent(_d, b, 1, 0); _t.XTestFakeButtonEvent(_d, b, 0, 0); _x.XFlush(_d); time.sleep(0.004)
    time.sleep(1.0)

def shift_clic(x, y):
    """Shift+clic sin pasar por cu.py (cu.py suelta Shift antes de cliquear)."""
    _t.XTestFakeMotionEvent(_d, -1, x, y, 0); _x.XFlush(_d); time.sleep(0.1)
    sh = _x.XKeysymToKeycode(_d, _x.XStringToKeysym(b'Shift_L'))
    _t.XTestFakeKeyEvent(_d, sh, True, 0); _x.XFlush(_d); time.sleep(0.2)
    _t.XTestFakeButtonEvent(_d, 1, 1, 0); _t.XTestFakeButtonEvent(_d, 1, 0, 0); _x.XFlush(_d); time.sleep(0.3)
    _t.XTestFakeKeyEvent(_d, sh, False, 0); _x.XFlush(_d); time.sleep(1.0)

FILAS = c.FILAS

def contador():
    ft.cu('shot', '/tmp/fierro_tandas/cont.png', 0, 495, 300, 518); time.sleep(0.2)
    t = c.ocr(Image.open('/tmp/fierro_tandas/cont.png'))
    m = re.search(r'(\d[\d.]*)\s*$', t)
    return int(m.group(1).replace('.', '')) if m else None

def vars_vista():
    ft.cu('shot', c.SHOT, 0, 0, 1340, 700); time.sleep(0.2)
    im = Image.open(c.SHOT); out = []
    for y in FILAS:
        t = c.ocr(im.crop((905, y - 11, 1070, y + 11)))
        m = re.search(r'-?\d+[.,]\d{1,2}', t.replace(' ', ''))
        out.append(float(m.group().replace(',', '.')) if m else None)
    return out

def ir(p):
    """Posición absoluta: p notches desde arriba ('fin' = abajo de todo)."""
    if p == 'fin':
        rueda('down', 2000); POS[0] = None; return
    if POS[0] is None:
        rueda('up', 2000); POS[0] = 0
    if p > POS[0]: rueda('down', p - POS[0])
    elif p < POS[0]: rueda('up', POS[0] - p)
    POS[0] = p if 3 * p <= NFILAS[0] - 4 else None   # si topó abajo, la posición real ya no es p

def idx(p, slot, n):
    return min(3 * p, max(n - 4, 0)) + slot

def frontera(cond, n):
    """Primera fila (p, slot) que NO cumple cond (cond = 'sigue en el bloque de arriba'). Búsqueda binaria."""
    pmax = max((n - 4 + 2) // 3, 0)
    lo, hi = 0, pmax          # en lo la primera fila visible cumple cond (se verifica); buscamos
    ir(0); v = vars_vista()
    if v[0] is None or not cond(v[0]): return 0, 0, v
    while hi - lo > 1:
        mid = (lo + hi) // 2; ir(mid); v = vars_vista()
        if v[0] is not None and cond(v[0]): lo = mid
        else: hi = mid
    for p in (lo, hi):
        ir(p); v = vars_vista()
        for s, x in enumerate(v):
            if x is None: raise SystemExit(f'OCR sin variación en p={p} slot={s}')
            if not cond(x): return p, s, v
    return None   # todas cumplen

def ubicar(p, en_bloque):
    """Desde la posición aproximada p, ajusta con la rueda hasta ver en pantalla la primera fila que cumple
    en_bloque con la anterior (que no cumple) también visible. Devuelve (p, s, vista)."""
    for _ in range(12):
        ir(max(p, 0)); f = c.leer()
        v = [r['var'] for r in f]
        if None in v: c.mostrar(f); raise SystemExit('OCR sin variación al ubicar la frontera')
        if en_bloque(v[0]):
            if p <= 0: return 0, 0, f
            p -= 1; continue
        if not any(en_bloque(x) for x in v):
            if POS[0] is None and p > 0: return None      # al final de la grilla y no hay bloque
            p += 1; continue
        s = next(i for i, x in enumerate(v) if en_bloque(x))
        return p, s, f
    raise SystemExit('No pude ubicar la frontera en pantalla')

def _pesos(t):
    d = re.sub(r'[^0-9,]', '', t or '').split(',')[0]
    return int(d) if d.isdigit() else None

def var_real(r):
    """Variación calculada con los precios leídos (más confiable que la columna en filas resaltadas)."""
    a, b = _pesos(r['viejo']), _pesos(r['nuevo'])
    if a == 0 and b: return 0.0
    if a and b: return round((b / a - 1) * 100, 2)
    return r['var']

def sin_precio(r):
    return re.sub(r'[^0-9]', '', r['viejo'] or '') in ('000', '00', '0')     # "$ 0,00" en Fierro

def registrar(p0, motivo_de, reg, hasta_el_final):
    """Lee filas completas desde la posición p0 hacia abajo y registra las que tienen motivo
    (motivo_de(fila) -> texto o None), sin repetir. Si no es hasta_el_final, para en la primera fila sin
    motivo después de haber registrado alguna; si no, sigue hasta el final de la grilla."""
    vistos = set(); p = p0; anterior = None
    while True:
        ir(p); f = c.leer()
        clave = tuple(r['isbn'] for r in f)
        for r in f:
            if r['var'] is None: c.mostrar(f); raise SystemExit('OCR sin variación al registrar')
            m = motivo_de(r)
            if not m:
                if not hasta_el_final: return len(vistos)
                continue
            if r['isbn'] in vistos: continue
            vistos.add(r['isbn']); reg.writerow([r['isbn'], r['tit'], r['viejo'], r['nuevo'], r['txt'], m])
        if clave == anterior or POS[0] is None: return len(vistos)     # final de la grilla
        anterior = clave; p += 1

def quitar_sel(prueba):
    antes = contador()
    if prueba: print('  (prueba: no se quita)'); return antes, antes
    ft.cu('click', 1186, 506); time.sleep(5)
    for _ in range(30):
        d = contador()
        if d is not None and d < antes: time.sleep(2); return antes, contador()
        time.sleep(2)
    raise SystemExit('Quitar no cambió el contador')

def main(n_tanda, umbral, prueba):
    ft.reconectar_si_hace_falta()
    reg_f = open(f'{ft.DIR}/QUITADOS_{ft.NOM}.csv', 'a', newline='', encoding='utf-8-sig')
    reg = csv.writer(reg_f)
    ft.cu('click', 500, 563); time.sleep(0.6); POS[0] = None
    n = contador(); print('filas en la grilla:', n); NFILAS[0] = n
    ir(0); f = c.leer(); c.mostrar(f)
    # 1. subas > umbral: de la fila 0 a la última > umbral
    if f[0]['var'] is not None and f[0]['var'] > umbral:
        fr = frontera(lambda x: x > umbral, n)
        k = registrar(0, lambda r: f'tanda {n_tanda}: suba > {umbral}%' if r['var'] > umbral else None, reg, False)
        reg_f.flush()
        p, s, g = ubicar(fr[0] if fr else 0, lambda x: x <= umbral)
        if s == 0: raise SystemExit('frontera de subas en s=0')
        ft.teclas()
        POS[0] = None; ir(0); ft.cu('click', 500, FILAS[0]); time.sleep(0.8)
        p, s, g = ubicar(p, lambda x: x <= umbral)
        shift_clic(500, FILAS[s - 1]); ft.teclas(); time.sleep(1)
        g = c.leer(); c.mostrar(g)
        if not g[s - 1]['sel'] or g[s]['sel']: raise SystemExit('Selección de subas incorrecta (frontera)')
        POS[0] = None; ir(0); g = c.leer()
        if not g[0]['sel']: raise SystemExit('Selección de subas incorrecta (arriba)')
        a, d = quitar_sel(prueba)
        print(f'subas > {umbral}%: registradas {k}, quitadas {a - d}')
        if not prueba:
            POS[0] = None; ir(0); g = c.leer()
            leidas = [r['var'] for r in g if r['var'] is not None]
            if len(leidas) < 3 or any(x > umbral for x in leidas): c.mostrar(g); raise SystemExit('Quedaron subas arriba')
            if a - d != k: print(f'  AVISO: quitadas {a - d} != registradas {k}')
        n = d; NFILAS[0] = n; POS[0] = None
    # 2. ceros y bajas: de la primera fila <= 0 hasta el final
    fr = frontera(lambda x: x > 0, n)
    if fr:
        POS[0] = None
        p, s, g = ubicar(fr[0], lambda x: x <= 0)
        # registra bajas y filas sin precio en Fierro ($0, variación 0) desde el comienzo del bloque
        nb = registrar(p, lambda r: (f'tanda {n_tanda}: baja' if r['var'] < 0 else
                                     f'tanda {n_tanda}: sin precio en Fierro' if r['var'] == 0 and sin_precio(r)
                                     else None), reg, True); reg_f.flush()
        POS[0] = None
        p, s, g = ubicar(p, lambda x: x <= 0)
        ft.teclas(); ft.cu('click', 500, FILAS[s])
        for _ in range(4):
            time.sleep(1.2); g = c.leer()
            if g[s]['sel'] and not (s > 0 and g[s - 1]['sel']): break
        else:
            c.mostrar(g); raise SystemExit('Clic inicial mal ubicado')
        ir('fin'); shift_clic(500, FILAS[3]); ft.teclas(); time.sleep(1)
        g = c.leer(); c.mostrar(g)
        if not g[3]['sel'] or any(r['sel'] != (var_real(r) <= 0) for r in g if var_real(r) is not None):
            raise SystemExit('El final no quedó seleccionado')
        POS[0] = None; p, s2, g = ubicar(p, lambda x: x <= 0); c.mostrar(g)
        if not g[s2]['sel'] or (s2 > 0 and g[s2 - 1]['sel']): raise SystemExit('Selección de ceros/bajas incorrecta')
        a, d = quitar_sel(prueba)
        print(f'ceros y bajas: quitadas {a - d} ({nb} bajas o sin precio registradas); quedan {d}')
        if not prueba:
            POS[0] = None; ir('fin'); g = c.leer(); c.mostrar(g)
            leidas = [r['var'] for r in g if r['var'] is not None]   # la fila resaltada a veces no se lee
            if len(leidas) < 3 or any(x <= 0 for x in leidas): raise SystemExit('Quedaron ceros/bajas abajo')
            n = d; NFILAS[0] = n
    reg_f.close()
    POS[0] = None; ir(0); c.mostrar(c.leer()); ir('fin'); c.mostrar(c.leer())

if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    main(int(a[0]), float(a[1]) if len(a) > 1 else 50.0, '--prueba' in sys.argv)
