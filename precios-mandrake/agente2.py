# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

import pandas as pd
import glob
import os
import re
import json
from datetime import datetime

# ─────────────────────────────────────────────
#  CONFIGURACION GUARDADA
#  Se almacena en agente2_config.json
#  { "nombre_archivo|hoja": {"isbn": 3, "precio": 5, "titulo": 1} }
# ─────────────────────────────────────────────
CONFIG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "agente2_config.json")

def cargar_config():
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, "r", encoding="utf-8-sig") as f:
            return json.load(f)
    return {}

def guardar_config(config):
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(config, f, ensure_ascii=False, indent=2)

# ─────────────────────────────────────────────
#  LIMPIEZA
# ─────────────────────────────────────────────

def limpiar_precio_ar(valor):
    if pd.isna(valor) or valor == '': return 0.0
    if isinstance(valor, (int, float)): return float(valor)
    # Un valor con letras (ej. código interno "0084PT0000") no es un precio
    if re.search(r'[a-zA-Z]', re.sub(r'(?i)ars|pesos', '', str(valor))): return 0.0
    s = re.sub(r'[^\d,.]', '', str(valor).strip())
    if not s: return 0.0
    if ',' in s and '.' in s:
        if s.rfind(',') > s.rfind('.'): s = s.replace('.', '').replace(',', '.')
        else: s = s.replace(',', '')
    elif ',' in s: s = s.replace(',', '.')
    elif '.' in s:
        partes = s.split('.')
        if len(partes) > 2:
            # Múltiples puntos: todos son separador de miles excepto
            # el último si tiene 1-2 dígitos (decimal)
            if len(partes[-1]) <= 2:
                s = ''.join(partes[:-1]) + '.' + partes[-1]
            else:
                s = ''.join(partes)
        elif len(partes[-1]) == 3:
            s = s.replace('.', '')
    try: return float(s)
    except: return 0.0

def limpiar_isbn(valor):
    if pd.isna(valor): return ""
    return re.sub(r'[^\dX]', '', str(valor).split('.')[0].strip().upper())

def isbn_valido(s):
    """Verifica el dígito de control. ISBN-13: pesos 1/3, módulo 10.
    ISBN-10: pesos 10..1, módulo 11 (el último puede ser X = 10)."""
    if len(s) == 13 and s.isdigit():
        return sum(int(d) * (1 if i % 2 == 0 else 3) for i, d in enumerate(s)) % 10 == 0
    if len(s) == 10 and s[:9].isdigit() and (s[9].isdigit() or s[9] == 'X'):
        total = sum(int(d) * (10 - i) for i, d in enumerate(s[:9]))
        total += 10 if s[9] == 'X' else int(s[9])
        return total % 11 == 0
    return False

def col_clean(col):
    return re.sub(r'[.\s_\-/]', '', str(col).lower())

# ─────────────────────────────────────────────
#  DETECCION ESTRICTA DE COLUMNAS
#  Solo retorna resultado si es 100% inequívoco
# ─────────────────────────────────────────────

# Keywords que claramente identifican ISBN (fuerte)
ISBN_KEYS   = ['isbn', 'ean13', 'ean', 'codigodebarra', 'codigodebarras', 'codbar',
               'codbarra', 'coddebarras', 'coddebarra', 'codigobarras',
               'isbnean', 'eanisbn', 'isbnissn']

# Keywords débiles para ISBN — solo válidos si el contenido confirma ISBNs
ISBN_KEYS_DEBIL = ['codigo', 'cod', 'codigointerno', 'codinterno', 'codigoproducto']

# Keywords que claramente identifican precio (sin ambigüedad)
PRECIO_KEYS = ['pvp', 'p.v.p', 'preciodelist', 'preciofinal']

# Keywords que refuerzan "precio nuevo"
NUEVO_KEYS  = ['nuevo', 'actual', 'vigente', 'final', 'junio', 'julio', 'agosto',
               'mayo', 'abril', 'marzo', 'enero', 'febrero', 'sept', 'oct', 'nov',
               'dic', 'ene', 'feb', '2026', '2025']

# Palabras que NO son precio aunque digan "precio" o "nuevo"
NO_PRECIO   = ['novedad', 'cambio', 'anio', 'año', 'edicion', 'stock', 'familia',
               'seccion', 'coleccion', 'genero', 'autor', 'titulo', 'descripcion',
               'editorial', 'estado', 'observ', 'nota', 'descuento', 'bonif']

def isbn10_a_13(s):
    """Convierte un ISBN-10 a ISBN-13 (prefijo 978 + nuevo dígito de control)."""
    base = '978' + s[:9]
    suma = sum(int(d) * (1 if i % 2 == 0 else 3) for i, d in enumerate(base))
    return base + str((10 - suma % 10) % 10)

def normalizar_isbn(s):
    """Devuelve (isbn13, motivo). isbn13 vacío si no es un ISBN usable.
    Solo valen ISBN-13 con prefijo 978/979 y dígito correcto; los ISBN-10
    válidos se pasan a 13."""
    if len(s) == 13:
        if s[:3] not in ('978', '979'):
            return '', 'Codigo de 13 digitos sin prefijo 978/979 (no es ISBN)'
        if not isbn_valido(s):
            return '', 'ISBN-13 con digito verificador incorrecto'
        return s, ''
    if len(s) == 10:
        if not isbn_valido(s):
            return '', 'ISBN-10 con digito verificador incorrecto'
        return isbn10_a_13(s), ''
    return '', 'Largo distinto de 10 o 13'

def es_isbn13(v):
    s = limpiar_isbn(v)
    return len(s) == 13 and s[:3] in ('978', '979') and isbn_valido(s)

def buscar_columna_isbn13(df, col_actual, n=30):
    """Si col_actual tiene mayormente ISBN de 10 dígitos, devuelve el índice de
    otra columna con >= 60% de ISBN-13 (978/979). Si no, None."""
    muestra = df.iloc[:n, col_actual].dropna()
    if len(muestra) == 0:
        return None
    hits13 = sum(1 for v in muestra if len(limpiar_isbn(v)) == 13)
    if hits13 / len(muestra) >= 0.5:
        return None
    mejor, mejor_score = None, 0.6
    for i in range(len(df.columns)):
        if i == col_actual: continue
        m = df.iloc[:n, i].dropna()
        if len(m) == 0: continue
        score = sum(1 for v in m if es_isbn13(v)) / len(m)
        if score >= mejor_score:
            mejor, mejor_score = i, score
    return mejor

def detectar_columnas_estricto(df):
    """
    Detección ESTRICTA. Solo retorna columnas si hay certeza total.
    Retorna (col_isbn, col_precio, col_titulo, motivo_fallo)
    Si hay cualquier duda retorna (None, None, None, motivo)
    """
    # ── ISBN ──────────────────────────────────────────────
    candidatos_isbn = []
    for i, col in enumerate(df.columns):
        c = col_clean(col)
        if any(k == c or c.startswith(k) or c.endswith(k) for k in ISBN_KEYS):
            candidatos_isbn.append((i, col))

    if len(candidatos_isbn) == 0:
        # Nivel 2: encabezado débil + contenido confirma ISBNs
        for i, col in enumerate(df.columns):
            c = col_clean(col)
            if any(k == c or c.startswith(k) for k in ISBN_KEYS_DEBIL):
                muestra = df.iloc[:20, i].dropna()
                hits_any = sum(1 for v in muestra if len(limpiar_isbn(v)) in [10, 13])
                if len(muestra) > 0 and hits_any / len(muestra) >= 0.6:
                    candidatos_isbn.append((i, col))

    if len(candidatos_isbn) == 0:
        # Nivel 3: buscar por contenido en TODAS las columnas
        # Acepta cualquier columna donde >= 60% de valores sean números de 10 o 13 dígitos
        mejor_col, mejor_score, mejor_score13 = -1, 0, 0
        for i in range(len(df.columns)):
            muestra = df.iloc[:30, i].dropna()
            if len(muestra) == 0: continue
            hits13  = sum(1 for v in muestra if len(limpiar_isbn(v)) == 13)
            hits_any = sum(1 for v in muestra if len(limpiar_isbn(v)) in [10, 13])
            score13  = hits13  / len(muestra)
            score_any = hits_any / len(muestra)
            # Preferir columnas con más ISBN de 13 dígitos
            if score_any >= 0.6 and (score13 > mejor_score13 or
               (score13 == mejor_score13 and score_any > mejor_score)):
                mejor_col, mejor_score, mejor_score13 = i, score_any, score13
        if mejor_col >= 0:
            candidatos_isbn.append((mejor_col, df.columns[mejor_col]))

    if len(candidatos_isbn) == 0:
        return None, None, None, "No se encontró columna ISBN (ni por encabezado ni por contenido)"

    # Si hay múltiples candidatos ISBN, preferir el de 13 dígitos
    if len(candidatos_isbn) > 1:
        mejor_isbn = None
        mejor_hits13 = -1
        for i, col in candidatos_isbn:
            muestra = df.iloc[:20, i].dropna()
            hits13 = sum(1 for v in muestra if len(limpiar_isbn(v)) == 13)
            if hits13 > mejor_hits13:
                mejor_hits13 = hits13
                mejor_isbn = (i, col)
        col_isbn, nombre_isbn = mejor_isbn
    else:
        col_isbn, nombre_isbn = candidatos_isbn[0]

    # El ISBN casi siempre es de 13 dígitos: si la columna elegida es mayormente
    # de 10 y hay otra columna con ISBN-13 (978/979), usar esa.
    col13 = buscar_columna_isbn13(df, col_isbn)
    if col13 is not None:
        col_isbn, nombre_isbn = col13, df.columns[col13]

    # Verificar que la columna ISBN realmente contenga ISBNs
    muestra_isbn = df.iloc[:20, col_isbn].dropna()
    hits_isbn = sum(1 for v in muestra_isbn if len(limpiar_isbn(v)) in [10, 13])
    if len(muestra_isbn) > 0 and hits_isbn / len(muestra_isbn) < 0.5:
        return None, None, None, f'Columna "{nombre_isbn}" no contiene ISBNs válidos ({hits_isbn}/{len(muestra_isbn)})'

    # ── PRECIO ────────────────────────────────────────────
    candidatos_precio_nuevo = []
    candidatos_precio_gen   = []

    for i, col in enumerate(df.columns):
        if i == col_isbn: continue
        c = col_clean(col)

        # Descartar si contiene palabras que no son precio
        if any(k in c for k in NO_PRECIO): continue

        tiene_precio = any(k in c for k in PRECIO_KEYS) or 'precio' in c
        tiene_nuevo  = any(k in c for k in NUEVO_KEYS)

        # Verificar que tenga valores numéricos > 100 (precio de libro AR)
        muestra_p = df.iloc[:20, i].dropna()
        precios_validos = [limpiar_precio_ar(v) for v in muestra_p]
        hits_precio = sum(1 for p in precios_validos if p > 100)
        es_numerico = len(muestra_p) > 0 and hits_precio / len(muestra_p) >= 0.5

        if tiene_precio and tiene_nuevo and es_numerico:
            candidatos_precio_nuevo.append((i, col))
        elif tiene_precio and es_numerico:
            candidatos_precio_gen.append((i, col))

    # Regla estricta: exactamente 1 candidato claro
    if len(candidatos_precio_nuevo) == 1:
        col_precio = candidatos_precio_nuevo[0][0]
    elif len(candidatos_precio_nuevo) == 0 and len(candidatos_precio_gen) == 1:
        col_precio = candidatos_precio_gen[0][0]
    elif len(candidatos_precio_nuevo) > 1:
        nombres = [str(df.columns[c[0]]) for c in candidatos_precio_nuevo]
        return None, None, None, f"Precio ambiguo: {', '.join(nombres)}"
    elif len(candidatos_precio_gen) > 1:
        nombres = [str(df.columns[c[0]]) for c in candidatos_precio_gen]
        return None, None, None, f"Precio ambiguo: {', '.join(nombres)}"
    else:
        # Fallback: buscar por contenido numérico en todas las columnas
        # (para columnas sin encabezado claro como "Unnamed: 8")
        mejor_col, mejor_score = -1, 0
        for i in range(len(df.columns)):
            if i == col_isbn: continue
            muestra_p = df.iloc[:20, i].dropna()
            if len(muestra_p) == 0: continue
            precios = [limpiar_precio_ar(v) for v in muestra_p]
            hits = sum(1 for p in precios if p > 100)
            score = hits / len(muestra_p)
            if score > mejor_score and score >= 0.6:
                mejor_score, mejor_col = score, i
        if mejor_col >= 0:
            col_precio = mejor_col
        else:
            return None, None, None, "No se encontró columna de precio (ni por encabezado ni por contenido)"

    # ── TITULO (opcional, no bloquea) ─────────────────────
    col_titulo = None
    for i, col in enumerate(df.columns):
        if i in [col_isbn, col_precio]: continue
        c = col_clean(col)
        if any(k in c for k in ['titulo', 'title', 'obra', 'detalle']):
            col_titulo = i
            break

    return col_isbn, col_precio, col_titulo, None

# ─────────────────────────────────────────────
#  DETECCION DE FILA HEADER
# ─────────────────────────────────────────────

# ─────────────────────────────────────────────
#  FILTRO DE FILAS OCULTAS
# ─────────────────────────────────────────────

def obtener_filas_ocultas(archivo, hoja):
    ext = os.path.splitext(archivo)[1].lower()
    ocultas = set()

    if ext == '.xlsx' or ext == '.xlsm':
        try:
            import openpyxl
            wb = openpyxl.load_workbook(archivo, read_only=False, data_only=True)
            if hoja not in wb.sheetnames:
                wb.close()
                return ocultas
            ws = wb[hoja]
            for row_idx in range(1, ws.max_row + 1):
                if ws.row_dimensions[row_idx].hidden:
                    ocultas.add(row_idx)
            wb.close()
        except Exception as e:
            print(f"     [AVISO] No se pudieron detectar filas ocultas: {e}")

    elif ext == '.xls':
        try:
            import xlrd
            wb = xlrd.open_workbook(archivo, formatting_info=True)
            sh = wb.sheet_by_name(hoja)
            for row_idx in range(sh.nrows):
                ri = sh.rowinfo_map.get(row_idx)
                if ri and ri.hidden:
                    ocultas.add(row_idx + 1)
            del wb
        except Exception as e:
            print(f"     [AVISO] No se pudieron detectar filas ocultas (.xls): {e}")

    return ocultas

def filtrar_filas_ocultas(df, archivo, hoja, fila_header):
    ocultas = obtener_filas_ocultas(archivo, hoja)
    if not ocultas:
        return df, 0

    filas_a_eliminar = []
    for idx in df.index:
        fila_excel = fila_header + 2 + idx
        if fila_excel in ocultas:
            filas_a_eliminar.append(idx)

    if filas_a_eliminar:
        df_filtrado = df.drop(filas_a_eliminar)
        return df_filtrado, len(filas_a_eliminar)

    return df, 0

def detectar_fila_header(df_raw):
    KEYWORDS = ['isbn', 'pvp', 'precio', 'ean', 'codigo', 'titulo', 'title', 'autor']
    mejor, mejor_hits = 0, 0
    for i, row in df_raw.iterrows():
        linea = [col_clean(str(x)) for x in row.values]
        hits = sum(1 for x in linea if any(k in x for k in KEYWORDS))
        if hits > mejor_hits:
            mejor_hits, mejor = hits, i
        if hits >= 3 and i >= 5:  # no romper antes de fila 5, puede haber headers tardíos
            break

    # Verificar que la fila detectada no sea en realidad una fila de datos
    # (si algún valor de esa fila es un ISBN, no es el header real)
    fila_candidata = df_raw.iloc[mejor]
    isbn_en_header = sum(1 for v in fila_candidata if len(limpiar_isbn(str(v))) in [10, 13])
    if isbn_en_header >= 1:
        # La "fila header" contiene ISBNs — no es un header real
        # Buscar la fila anterior como header, o usar 0
        return max(0, mejor - 1) if mejor > 0 else 0

    return mejor if mejor_hits >= 1 else 0

# ─────────────────────────────────────────────
#  INTERFAZ DE CONSULTA INTERACTIVA
# ─────────────────────────────────────────────

def consultar_usuario(archivo, hoja, df, motivo_fallo):
    """
    Muestra preview del archivo y pide al usuario que indique las columnas.
    Retorna (col_isbn, col_precio, col_titulo) o None si el usuario omite.
    """
    print(f"\n{'!'*60}")
    print(f"[CONSULTA] {os.path.basename(archivo)} | Hoja: '{hoja}'")
    print(f"Motivo: {motivo_fallo}")
    print(f"{'!'*60}")
    print("\nColumnas disponibles:")
    for i, col in enumerate(df.columns[:20]):
        muestra = df.iloc[:3, i].dropna().tolist()
        muestra_str = " | ".join(str(v)[:25] for v in muestra[:2])
        print(f"  [{i:2d}] {str(col)[:30]:<30} -> {muestra_str}")

    print(f"\nPrimeras 10 filas:")
    print(df.iloc[:10, :min(12, len(df.columns))].to_string())
    print()
    print("  Opciones:")
    print("  - Ingresa el numero de columna para cada campo")
    print("  - Enter  = omitir esta vez (queda en DUDAS, vuelve a preguntar la proxima)")
    print("  - D      = descartar esta vez (queda en DUDAS, vuelve a preguntar la proxima)")
    print("  - X      = descartar DEFINITIVAMENTE (no vuelve a preguntar)")
    print()

    try:
        isbn_in = input("  Numero de columna ISBN [numero / Enter / D / X]: ").strip().upper()
        if isbn_in == "" or isbn_in == "D":
            print("  [OMITIDO - quedara en DUDAS]")
            return None, None, None
        if isbn_in == "X":
            print("  [DESCARTADO DEFINITIVAMENTE]")
            return "DESCARTAR", None, None

        col_isbn = int(isbn_in)
        if col_isbn >= len(df.columns):
            print(f"  [ERROR] Columna {col_isbn} no existe (máximo: {len(df.columns)-1})")
            return None, None, None

        precio_in = input("  Numero de columna PRECIO NUEVO [numero / Enter / D / X]: ").strip().upper()
        if precio_in == "" or precio_in == "D":
            print("  [OMITIDO - quedara en DUDAS]")
            return None, None, None
        if precio_in == "X":
            print("  [DESCARTADO DEFINITIVAMENTE]")
            return "DESCARTAR", None, None
        col_precio = int(precio_in)
        if col_precio >= len(df.columns):
            print(f"  [ERROR] Columna {col_precio} no existe (máximo: {len(df.columns)-1})")
            return None, None, None

        titulo_in = input("  Numero de columna TITULO (Enter si no hay): ").strip()
        col_titulo = int(titulo_in) if titulo_in else None
        if col_titulo is not None and col_titulo >= len(df.columns):
            print(f"  [AVISO] Columna titulo {col_titulo} no existe, se ignora")
            col_titulo = None

        return col_isbn, col_precio, col_titulo

    except (ValueError, EOFError):
        print("  [OMITIDO por entrada invalida]")
        return None, None, None

# ─────────────────────────────────────────────
#  PROCESO PRINCIPAL
# ─────────────────────────────────────────────

# ─────────────────────────────────────────────
#  MAPEOS YA RESUELTOS PARA LISTAS PARECIDAS
#  La config se guarda por nombre exacto de archivo, que cambia cada mes.
#  Si no hay entrada exacta, se busca una de un archivo parecido (mismas
#  palabras sin fechas/meses/remitente) y misma hoja, y se valida el contenido.
# ─────────────────────────────────────────────

PALABRAS_VACIAS = {
    'fwd', 'fw', 'vr', 'rv', 're', 'no', 'subject', 'de', 'del', 'la', 'el', 'los', 'las', 'y',
    'a', 'al', 'en', 'partir', 'para', 'por', 'con', 'lista', 'listas', 'precio', 'precios',
    'cambio', 'cambios', 'nueva', 'nuevo', 'actualizacion', 'aumento', 'aumentos', 'xlsx',
    'xls', 'ods', 'csv', 'copia', 'importante', 'informacion',
    'enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre',
    'setiembre', 'octubre', 'noviembre', 'diciembre', 'ene', 'feb', 'mar', 'abr', 'may',
    'jun', 'jul', 'ago', 'sep', 'sept', 'oct', 'nov', 'dic'}

def _arreglar_texto(t):
    try:
        return t.encode('latin-1').decode('utf-8')   # "ActualizaciÃ³n" -> "Actualización"
    except (UnicodeEncodeError, UnicodeDecodeError):
        return t

def firma_archivo(nombre):
    """Palabras que identifican la lista, sin fecha, remitente, meses ni números."""
    import unicodedata
    n = _arreglar_texto(os.path.basename(nombre))
    n = re.sub(r'^\d{4}-\d{2}-\d{2}(T\d{2}-\d{2})?\s*', '', n)   # fecha inicial
    n = re.sub(r'\[[^\]]*\]', ' ', n)                              # [remitente]
    n = unicodedata.normalize('NFKD', n).encode('ascii', 'ignore').decode().lower()
    palabras = re.findall(r'[a-z]+', n)
    return {p for p in palabras if p not in PALABRAS_VACIAS and len(p) > 1}

def columnas_validas(df, col_isbn, col_precio):
    """Comprueba que un mapeo viejo sirva para este archivo."""
    n = len(df.columns)
    if col_isbn is None or col_precio is None or col_isbn >= n or col_precio >= n:
        return False
    m_isbn = df.iloc[:30, col_isbn].dropna()
    m_prec = df.iloc[:30, col_precio].dropna()
    if len(m_isbn) == 0 or len(m_prec) == 0:
        return False
    ok_isbn = sum(1 for v in m_isbn if normalizar_isbn(limpiar_isbn(v))[0]) / len(m_isbn)
    ok_prec = sum(1 for v in m_prec if 100 < limpiar_precio_ar(v) < 1e8) / len(m_prec)
    return ok_isbn >= 0.5 and ok_prec >= 0.5

def buscar_config_parecida(config, archivo, hoja, df):
    """Devuelve (clave, cfg) de un archivo parecido con la misma hoja, o (None, None)."""
    firma = firma_archivo(archivo)
    if not firma:
        return None, None
    candidatos = []
    for clave, cfg in config.items():
        if '|' not in clave:
            continue
        nombre, h = clave.rsplit('|', 1)
        if h.strip().lower() != str(hoja).strip().lower():
            continue
        f2 = firma_archivo(nombre)
        if not f2:
            continue
        parecido = len(firma & f2) / len(firma | f2)
        if parecido >= 0.4:
            candidatos.append((parecido, clave, cfg))
    # Más parecido primero; a igual parecido, el más reciente
    for parecido, clave, cfg in sorted(candidatos, key=lambda x: (x[0], x[1]), reverse=True):
        if cfg.get('descartado'):
            if parecido >= 0.6:
                return clave, cfg
            continue
        if columnas_validas(df, cfg.get('isbn'), cfg.get('precio')):
            return clave, cfg
    return None, None

def procesar(modo_auto=False, archivos_especificos=None):
    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(script_dir)

    if archivos_especificos:
        archivos = sorted([f for f in archivos_especificos if os.path.exists(f)])
    else:
        archivos = sorted([
            f for f in glob.glob("*.xls*")
            if not any(x in f.lower() for x in ['resultado', 'duplicado', 'duda', 'conflict'])
            and not os.path.basename(f).startswith("~$")
        ])

    if not archivos:
        print("[AVISO] No se encontraron archivos Excel para procesar.")
        return

    config = cargar_config()
    lista_final = []
    lista_dudas = []
    lista_invalidos = []
    ts = datetime.now().strftime('%H%M')

    for archivo in archivos:
        print(f"\n{'='*60}\n[ARCHIVO] {os.path.basename(archivo)}\n{'='*60}")
        try:
            xl = pd.ExcelFile(archivo)
        except Exception as e:
            lista_dudas.append({'Archivo': archivo, 'Hoja': '-',
                                'Motivo': f'Error al abrir: {e}', 'Columnas': ''})
            print(f"  [ERROR] No se pudo abrir: {e}")
            continue

        # Si hay una hoja "unificada" que incluye todas las demás, usar solo esa
        HOJAS_UNIFICADAS = ['unificad', 'unifica', 'todos', 'todo', 'completo', 'completa',
                            'general', 'total', 'consolidado', 'consolidada', 'listadogeneral',
                            'listado general', 'listadoprecios', 'lista general']
        hoja_unificada = None
        for h in xl.sheet_names:
            h_clean = col_clean(h)
            if any(k in h_clean for k in HOJAS_UNIFICADAS):
                hoja_unificada = h
                break

        hojas_a_procesar = [hoja_unificada] if hoja_unificada else xl.sheet_names
        if hoja_unificada:
            print(f"  [INFO] Hoja unificada detectada: '{hoja_unificada}' — se omiten las demás")

        for hoja in hojas_a_procesar:
            config_key = f"{os.path.basename(archivo)}|{hoja}"
            print(f"  [HOJA] '{hoja}'")
            try:
                df_raw = pd.read_excel(archivo, sheet_name=hoja, header=None, nrows=40)
                fila_h = detectar_fila_header(df_raw)
                df = pd.read_excel(archivo, sheet_name=hoja, skiprows=fila_h)
                df = df.dropna(how='all')

                # ── Filtrar filas ocultas ──
                df, n_ocultas = filtrar_filas_ocultas(df, archivo, hoja, fila_h)
                if n_ocultas > 0:
                    df = df.reset_index(drop=True)
                    print(f"     [FILTRO] {n_ocultas} filas ocultas eliminadas, quedan {len(df)} visibles")

                if len(df) < 3:
                    print(f"     [VACIO] Muy pocas filas ({len(df)}), omitida.")
                    continue

                # ── Verificar si ya tiene configuración guardada ──
                if config_key not in config:
                    clave_par, cfg_par = buscar_config_parecida(config, archivo, hoja, df)
                    if cfg_par is not None:
                        print(f"     [CONFIG] Lista ya resuelta antes: {clave_par[:90]}")
                        config[config_key] = dict(cfg_par)
                        guardar_config(config)
                if config_key in config:
                    cfg = config[config_key]
                    if cfg.get("descartado"):
                        print(f"     [DESCARTADO] Omitido por configuracion guardada.")
                        continue
                    col_isbn   = cfg.get("isbn")
                    col_precio = cfg.get("precio")
                    col_titulo = cfg.get("titulo")
                    print(f"     [CONFIG] Usando configuracion guardada: ISBN={col_isbn}, Precio={col_precio}, Titulo={col_titulo}")
                    col13 = buscar_columna_isbn13(df, col_isbn)
                    if col13 is not None:
                        print(f"     [ISBN-13] Se usa la col [{col13}] (ISBN de 13) en vez de la [{col_isbn}] (ISBN de 10)")
                        col_isbn = col13
                        config[config_key] = {**cfg, "isbn": col13}
                        guardar_config(config)
                else:
                    # ── Detección estricta ──
                    col_isbn, col_precio, col_titulo, motivo_fallo = detectar_columnas_estricto(df)

                    if motivo_fallo:
                        if modo_auto:
                            print(f"     [AUTO] No se pudo detectar columnas: {motivo_fallo} — enviado a DUDAS")
                            lista_dudas.append({
                                'Archivo': archivo, 'Hoja': hoja,
                                'Motivo': motivo_fallo,
                                'Columnas': ', '.join(f"[{i}]{str(c)[:20]}"
                                                      for i, c in enumerate(df.columns[:15]))
                            })
                            continue
                        # Consultar al usuario
                        col_isbn, col_precio, col_titulo = consultar_usuario(
                            archivo, hoja, df, motivo_fallo)

                        if col_isbn == "DESCARTAR":
                            config[config_key] = {"descartado": True}
                            guardar_config(config)
                            print(f"     [DESCARTADO] No se procesara en futuras ejecuciones.")
                            continue

                        if col_isbn is None:
                            lista_dudas.append({
                                'Archivo': archivo, 'Hoja': hoja,
                                'Motivo': motivo_fallo,
                                'Columnas': ', '.join(f"[{i}]{str(c)[:20]}"
                                                      for i, c in enumerate(df.columns[:15]))
                            })
                            continue

                    # Guardar configuración para próxima vez
                    config[config_key] = {
                        "isbn": col_isbn,
                        "precio": col_precio,
                        "titulo": col_titulo
                    }
                    guardar_config(config)

                print(f"     ISBN  -> col [{col_isbn}] '{df.columns[col_isbn]}'")
                print(f"     Precio-> col [{col_precio}] '{df.columns[col_precio]}'")
                if col_titulo is not None:
                    print(f"     Titulo-> col [{col_titulo}] '{df.columns[col_titulo]}'")

                df_res = pd.DataFrame()
                df_res['ISBN']   = df.iloc[:, col_isbn].apply(limpiar_isbn)
                df_res['Titulo'] = df.iloc[:, col_titulo].fillna('').astype(str) \
                                   if col_titulo is not None else ''
                df_res['Precio'] = df.iloc[:, col_precio].apply(limpiar_precio_ar)
                df_res['Origen'] = f"{os.path.basename(archivo)} | {hoja}"

                norm = df_res['ISBN'].apply(normalizar_isbn)
                df_res['ISBN original'] = df_res['ISBN']
                df_res['ISBN'] = norm.str[0]
                df_res['Motivo'] = norm.str[1]
                es_valido = df_res['ISBN'] != ''
                # Un "precio" de 9 o más cifras es en realidad un código/ISBN mal tomado
                precio_ok = (df_res['Precio'] > 0) & (df_res['Precio'] < 1e8)
                invalidos = df_res[df_res['ISBN original'].str.len().isin([10, 13]) & ~es_valido & precio_ok]
                if len(invalidos):
                    print(f"     [AVISO] {len(invalidos)} codigos que no son ISBN validos (a ISBN_INVALIDOS)")
                    lista_invalidos.append(invalidos[['ISBN original', 'Titulo', 'Precio', 'Origen', 'Motivo']])
                if ((df_res['Precio'] >= 1e8) & es_valido).sum() > len(df_res) * 0.5:
                    lista_dudas.append({'Archivo': archivo, 'Hoja': hoja,
                        'Motivo': 'La columna de precio parece contener codigos/ISBN, no precios',
                        'Columnas': ''})
                    print(f"     [DUDA] La columna de precio parece contener codigos — enviado a DUDAS")
                    continue
                df_valido = df_res[es_valido & precio_ok][['ISBN', 'Titulo', 'Precio', 'Origen']].copy()

                if df_valido.empty:
                    print(f"     [AVISO] Sin registros validos.")
                    lista_dudas.append({
                        'Archivo': archivo, 'Hoja': hoja,
                        'Motivo': 'Sin registros validos tras filtrar ISBN y precio',
                        'Columnas': ''
                    })
                else:
                    print(f"     [OK] {len(df_valido)} registros validos.")
                    lista_final.append(df_valido)

            except Exception as e:
                lista_dudas.append({'Archivo': archivo, 'Hoja': hoja,
                                    'Motivo': f'Error: {e}', 'Columnas': ''})
                print(f"     [ERROR] {e}")

    # ── CONSOLIDAR ────────────────────────────────────────
    print(f"\n{'='*60}\nCONSOLIDANDO RESULTADOS\n{'='*60}")

    if lista_final:
        resultado = pd.concat(lista_final, ignore_index=True).drop_duplicates()
        # Siglo XXI y Capital Intelectual: solo el precio del editor, nunca el de un distribuidor
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'herramientas'))
        from solo_editor import filtrar
        resultado, _ = filtrar(resultado)

        # Tomar siempre el precio más alto para cada ISBN
        # Orden de columnas: ISBN, Precio, Titulo, Origen
        resultado_max = (resultado.sort_values('Precio', ascending=False)
                         .drop_duplicates(subset='ISBN')
                         [['ISBN', 'Precio', 'Titulo', 'Origen']])

        # Precio como entero (sin decimales)
        resultado_max['Precio'] = resultado_max['Precio'].round().astype(int)

        # Separador COMA (requerido para cargar en Fierro), UTF-8
        nombre_out = f"RESULTADO_FINAL_{ts}.csv"
        resultado_max.to_csv(nombre_out, index=False, sep=',', encoding='utf-8-sig')
        print(f"[OK] Resultado principal : {nombre_out}  ({len(resultado_max)} registros)")
    else:
        print("[AVISO] No se genero resultado.")

    if lista_invalidos:
        nombre_inv = f"ISBN_INVALIDOS_{ts}.xlsx"
        pd.concat(lista_invalidos, ignore_index=True).to_excel(nombre_inv, index=False)
        print(f"[DUDA] ISBN invalidos    : {nombre_inv}  ({sum(len(x) for x in lista_invalidos)} filas)")

    if lista_dudas:
        nombre_dudas = f"DUDAS_{ts}.xlsx"
        pd.DataFrame(lista_dudas).to_excel(nombre_dudas, index=False)
        print(f"[DUDA] Dudas y errores   : {nombre_dudas}  ({len(lista_dudas)} casos)")

    print(f"\n[LISTO] PROCESO COMPLETADO.\n")

if __name__ == "__main__":
    modo_auto = "--auto" in sys.argv
    # Archivos específicos pasados como argumentos (excluyendo flags)
    archivos_args = [a for a in sys.argv[1:] if not a.startswith("--")]
    procesar(modo_auto=modo_auto, archivos_especificos=archivos_args if archivos_args else None)
