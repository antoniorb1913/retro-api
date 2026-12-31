"""
Utilidades de imagen compartidas por el inventario y los álbumes.

Aquí vive la conversión a WebP y la extracción del color de acento. Antes la conversión estaba
solo dentro de `ItemImage`; ahora se usa también en las portadas de los cromos, sin copiar la
lógica.
"""
import colorsys
import io

from django.core.files.base import ContentFile
from PIL import Image
import pillow_heif

pillow_heif.register_heif_opener()


def convert_image_to_webp(image_field, max_width=None):
    """
    Devuelve un `ContentFile` en WebP a partir de una imagen.

    - Convierte al modo RGB y guarda en WebP con calidad 80.
    - Si se pasa `max_width`, reduce la imagen (manteniendo la proporción) para que no supere
      ese ancho. El inventario no lo usa; las portadas de los álbumes, sí.
    - El nombre del archivo cambia a `.webp`; el llamador decide si hace falta hacerlo.
    """
    with Image.open(image_field) as imagen:
        if imagen.mode != 'RGB':
            imagen = imagen.convert('RGB')

        if max_width and imagen.width > max_width:
            alto = round(imagen.height * max_width / imagen.width)
            imagen = imagen.resize((max_width, alto), Image.LANCZOS)

        salida = io.BytesIO()
        imagen.save(salida, format='WEBP', quality=80)
        salida.seek(0)

    nuevo_nombre = image_field.name.rsplit('.', 1)[0] + '.webp'
    return ContentFile(salida.read(), name=nuevo_nombre)


def extract_accent_color(image_field):
    """
    Devuelve un color hexadecimal representativo de la portada.

    Se queda con los píxeles con algo de saturación, promedia los más vivos y aclara el resultado
    para que se lea bien sobre el fondo oscuro de la app. Si la imagen no tiene color (blanco y
    negro), usa el promedio normal en vez de fallar.
    """
    # Se lee a memoria para no dejar el puntero del archivo al final: el modelo todavía tiene que
    # guardar esa misma imagen después.
    try:
        image_field.seek(0)
    except (AttributeError, OSError, ValueError):
        pass
    contenido = image_field.read()
    try:
        image_field.seek(0)
    except (AttributeError, OSError, ValueError):
        pass

    with Image.open(io.BytesIO(contenido)) as imagen:
        pequena = imagen.convert('RGB').resize((64, 64))
        datos = pequena.tobytes()

    candidatos = []
    for posicion in range(0, len(datos), 3):
        r, g, b = datos[posicion], datos[posicion + 1], datos[posicion + 2]
        _, saturacion, valor = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
        if saturacion > 0.22 and 0.18 < valor < 0.96:
            candidatos.append((saturacion, r, g, b))

    if candidatos:
        candidatos.sort(key=lambda item: item[0], reverse=True)
        muestra = candidatos[: max(1, len(candidatos) // 5)]
        r = sum(color[1] for color in muestra) // len(muestra)
        g = sum(color[2] for color in muestra) // len(muestra)
        b = sum(color[3] for color in muestra) // len(muestra)
    else:
        total = len(datos) // 3
        r = sum(datos[0::3]) // total
        g = sum(datos[1::3]) // total
        b = sum(datos[2::3]) // total

    tono, saturacion, valor = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    # En una portada en blanco y negro no se inventa un color: se queda en gris.
    if saturacion > 0.05:
        saturacion = min(1.0, max(saturacion, 0.55))
    valor = min(1.0, max(valor, 0.74))
    r, g, b = colorsys.hsv_to_rgb(tono, saturacion, valor)
    return '#{:02x}{:02x}{:02x}'.format(int(r * 255), int(g * 255), int(b * 255))
