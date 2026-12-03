"""Editoriales cuyos precios se toman SOLO de la lista del editor, nunca de un distribuidor
(Osvaldo 3/12/2026: Siglo XXI y Capital Intelectual, que vienen en la lista de Siglo XXI).
Uso: from solo_editor import filtrar; df, quitadas = filtrar(df)   (df con columnas ISBN y Origen)."""
import re

# Prefijos de ISBN (editor) sacados de la lista de Siglo XXI dic. 2026
PREFIJOS = ('978987629', '978987801', '9789871105', '9789871220', '97898798701',   # Siglo XXI Argentina
            '97896823', '97860703',                                              # Siglo XXI México
            '97884323',                                                          # Siglo XXI España
            '978987614')                                                         # Capital/Clave Intelectual
# Origen que SÍ vale: la lista propia de Siglo XXI (link de sigloxxieditores.com.ar)
ORIGEN_EDITOR = re.compile(r'Lista[- ]de[- ]Precios[- ].*pesos|Siglo XXI link|\[link\] Siglo XXI', re.I)
DISTRIBUIDOR = re.compile(r'CIRAOLO|Peri[fé]rica', re.I)


def es_de_editor(isbn):
    return str(isbn).startswith(PREFIJOS)


def filtrar(df):
    """Saca las filas de ISBN de estas editoriales cuyo origen no es la lista del editor."""
    origen = df['Origen'].fillna('').astype(str)
    propio = origen.str.contains(ORIGEN_EDITOR) & ~origen.str.contains(DISTRIBUIDOR)
    malas = df['ISBN'].astype(str).map(es_de_editor) & ~propio
    if malas.any():
        print(f'[solo_editor] {malas.sum()} precios de Siglo XXI / Capital Intelectual tomados de distribuidor: descartados')
    return df[~malas].copy(), df[malas].copy()
