"""Uso: python3 pendientes_quitados.py <carpeta importaciones> <PENDIENTES.xlsx>
Agrega a PENDIENTES (hoja 'Quitados en Fierro') las filas que quitar_bloques.py sacó de la grilla
(subas > 50% y bajas), con título, origen y precio nuevo tomados de las tandas."""
import pandas as pd, glob, json, os, re, sys
DIR, PEND = sys.argv[1], sys.argv[2]
PROV = {k: v for k, v in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'proveedores.json'))).items()
        if not k.startswith('_')}

def proveedor(origen):
    """Nombre del proveedor a partir del archivo de origen (herramientas/proveedores.json); si no hay patrón,
    el nombre del archivo, marcado con '?' para agregarlo al json."""
    archivo = str(origen).split(' | ')[0].split(' — ')[-1].strip()
    for pat, nombre in PROV.items():
        if re.search(pat, archivo, re.I): return nombre
    return f'? {archivo}' if archivo else '?'
nom = os.path.basename(DIR)
t = pd.concat([pd.read_csv(f, dtype={'ISBN': str}) for f in glob.glob(f'{DIR}/{nom}_tanda*.csv')])
t = t.drop_duplicates('ISBN').set_index('ISBN')
q = pd.read_csv(f'{DIR}/QUITADOS_{nom}.csv', header=None, dtype=str,
                names=['isbn', 'tit', 'viejo', 'nuevo', 'var', 'motivo'], encoding='utf-8-sig')
q['ISBN'] = q.isbn.str.upper().str.replace(r'[^0-9X]', '', regex=True)
diez = {i[3:12]: i for i in t.index}                       # Fierro a veces muestra el ISBN-10
q['ISBN'] = [diez.get(i[:9], i) if len(i) == 10 else i for i in q.ISBN]
q = q.drop_duplicates('ISBN', keep='last')
pesos = lambda s: int(re.sub(r'[^\d,]', '', str(s)).split(',')[0] or 0)
filas = []
for _, r in q.iterrows():
    x = t.loc[r.ISBN] if r.ISBN in t.index else None
    nuevo = int(x.Precio) if x is not None else pesos(r.nuevo)
    viejo = pesos(r.viejo)
    var = round((nuevo / viejo - 1) * 100, 1) if viejo else None
    baja = 'baja' in r.motivo
    filas.append({
        'Proveedor': proveedor(x.Origen if x is not None else ''),
        'Archivo/mail de origen': x.Origen if x is not None else '',
        'ISBN': r.ISBN,
        'Título': (x.Titulo if x is not None and isinstance(x.Titulo, str) and x.Titulo else r.tit),
        'Precio actual en Fierro': viejo, 'Precio nuevo': nuevo, 'Variación %': var,
        'Motivo de la duda': ('Baja chica (< 5 %): normal, se carga sin preguntar' if baja and var is not None and var > -5 else
                              'Baja de precio (no es promoción)' if baja else
                              'Sin precio en Fierro ($0)' if 'sin precio' in r.motivo else
                              'Suba mayor al 50% respecto de Fierro')
                             + f' — {r.motivo.split(":")[0]}',
        'Pregunta para Osvaldo': (f'¿Bajo de ${viejo:,} a ${nuevo:,}?' if baja else
                                  f'¿Cargo ${nuevo:,}?' if not viejo else
                                  f'¿Subo de ${viejo:,} a ${nuevo:,}?').replace(',', '.'),
    })
df = pd.DataFrame(filas).sort_values(['Proveedor', 'Variación %'])
df.to_csv(f'{DIR}/QUITADOS_{nom}_con_proveedor.csv', index=False, encoding='utf-8-sig')   # para mandarle al usuario
chicas = df[df['Motivo de la duda'].str.startswith('Baja chica')]
if len(chicas):   # Osvaldo 1/12/2026: las bajas de menos del 5 % son normales -> tanda aparte para cargarlas
    pd.DataFrame({'ISBN': chicas.ISBN, 'Precio': chicas['Precio nuevo'], 'Titulo': '',
                  'Origen': chicas.Proveedor + ' (baja < 5 %)'}).to_csv(
        f'{DIR}/BAJAS_CHICAS_{nom}.csv', index=False, encoding='utf-8-sig', lineterminator='\r\n')
    print('bajas chicas (< 5 %) para cargar:', len(chicas), f'-> {DIR}/BAJAS_CHICAS_{nom}.csv')
df = df[~df['Motivo de la duda'].str.startswith('Baja chica')]
hojas = pd.read_excel(PEND, sheet_name=None, dtype=str)
hojas['Quitados en Fierro'] = df
with pd.ExcelWriter(PEND) as w:
    for h, d in hojas.items(): d.to_excel(w, sheet_name=h, index=False)
print('quitados:', len(df), '| subas:', (~df['Motivo de la duda'].str.startswith('Baja')).sum(),
      '| bajas:', df['Motivo de la duda'].str.startswith('Baja').sum())
