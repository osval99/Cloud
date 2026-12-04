# Verifica en Fierro (pestaña "Lista de precios: LISTA MOSTRADOR", buscador de arriba) el precio de K ISBN
# al azar de una tanda ya aplicada (excluye errores y quitados).
# Uso: python3 verificar_precios.py <tanda> [K=4]
import csv, random, re, sys, time
sys.path.insert(0, '/home/oficina1/Cloud/precios-mandrake')
import cargar_fierro as ft, quitar_ceros_fierro as c
from PIL import Image

def norm(s): return re.sub(r'[^0-9X]', '', str(s).upper())

def precio_en_fierro(isbn):
    ft.cu('click', 140, 122); time.sleep(0.4); ft.cu('key', 'ctrl+a'); ft.escribir(isbn)
    ft.cu('click', 1290, 119); time.sleep(4); ft.reconectar_si_hace_falta()
    ft.cu('shot', '/tmp/fierro_tandas/v.png', 0, 0, 1340, 700); im = Image.open('/tmp/fierro_tandas/v.png')
    res = []
    for y in (267, 290):                       # hasta 2 fichas con el mismo ISBN (ej. LINEA + OUTLET)
        i = norm(c.ocr(im.crop((5, y - 11, 158, y + 12))))
        p = c.ocr(im.crop((615, y - 11, 712, y + 12)))
        m = re.search(r'[\d.]+,\d{2}', p.replace(' ', ''))
        res.append((i, (int(m.group().split(',')[0].replace('.', '')) if m else None), p))
    return res

def main(n, k):
    d = ft.DIR; nom = ft.NOM
    filas = list(csv.DictReader(open(f'{d}/{nom}_tanda{n}.csv', encoding='utf-8-sig')))
    err = set()
    for r in csv.reader(open(f'{d}/errores_{nom}_tanda{n}.csv', encoding='utf-8-sig', errors='ignore')):
        for x in r:
            if re.fullmatch(r'97[89]\d{10}', x.strip()): err.add(x.strip())
    quit = {norm(r[0]) for r in csv.reader(open(f'{d}/QUITADOS_{nom}.csv', encoding='utf-8-sig')) if r}
    cand = [r for r in filas if r['ISBN'] not in err and r['ISBN'] not in quit]
    random.seed(); ok = 0; res = []
    for r in random.sample(cand, min(k, len(cand))):
        fichas = precio_en_fierro(r['ISBN'])
        mismo = lambda i: i == r['ISBN'] or (len(i) == 10 and r['ISBN'][3:12] == i[:9])
        ok_f = [f for f in fichas if mismo(f[0]) and f[1] == int(float(r['Precio']))]
        i, p, txt = ok_f[0] if ok_f else fichas[0]
        bien = bool(ok_f)
        ok += bien; res.append((r['ISBN'], r['Precio'], i, p, txt, 'OK' if bien else 'DISTINTO'))
        print(' ', res[-1])
    with open(f'{d}/VERIFICACION_{nom}.csv', 'a', newline='', encoding='utf-8-sig') as fh:
        w = csv.writer(fh)
        for x in res: w.writerow([n] + list(x))
    print(f'verificados {ok}/{len(res)}')

if __name__ == '__main__':
    main(int(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 4)
