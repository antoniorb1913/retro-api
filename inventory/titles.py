"""
Normalización de títulos para comparar cromos con los juegos del inventario.

La comparación no distingue mayúsculas, tildes, signos de puntuación ni espacios de más. Por
ejemplo, `Grand Theft Auto: III` y `grand theft auto iii` se consideran el mismo título.
"""
import re
import unicodedata


def normalize_title(value):
    if not value:
        return ''

    texto = unicodedata.normalize('NFKD', value).encode('ascii', 'ignore').decode('ascii')
    texto = re.sub(r'[^a-z0-9]+', ' ', texto.lower())
    return ' '.join(texto.split())
