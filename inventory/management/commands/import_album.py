"""
Comando para importar un álbum completo (álbum + cromos + portadas).

Lee un manifiesto JSON y una carpeta de imágenes:

    {
      "album": "Grand Theft Auto",
      "items": [
        {"file": "gta_3.png", "title": "Grand Theft Auto: III", "release_year": 2001}
      ]
    }

Es idempotente: si el álbum o un cromo ya existen, no se duplican. Si un cromo ya tiene
portada, no se vuelve a subir (para cambiarla se usa el admin o la API). La primera importación
convierte cada imagen a WebP y calcula su color de acento a través del propio modelo.
"""
import json
from pathlib import Path

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from PIL import Image

from inventory.models.Album import Album
from inventory.models.AlbumGame import AlbumGame


class Command(BaseCommand):
    help = 'Importa un álbum y sus cromos desde una carpeta de imágenes y un manifiesto JSON.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--dir',
            required=True,
            help='Carpeta que contiene las imágenes de las portadas.',
        )
        parser.add_argument(
            '--manifest',
            required=True,
            help='Ruta del manifiesto JSON (album + items con file, title y release_year).',
        )

    def handle(self, *args, **options):
        directorio = Path(options['dir'])
        if not directorio.is_dir():
            raise CommandError(f'La carpeta no existe o no es un directorio: {directorio}')

        manifiesto = self._load_manifest(Path(options['manifest']))
        nombre_album = self._validate_album(manifiesto)
        items = self._validate_items(manifiesto, directorio)

        with transaction.atomic():
            album, album_creado = Album.objects.get_or_create(name=nombre_album)
            creados = 0
            actualizados = 0
            sin_cambios = 0

            for item in items:
                cromo = AlbumGame.objects.filter(
                    album=album,
                    title=item['title'],
                ).first()

                if cromo is None:
                    cromo = AlbumGame(
                        album=album,
                        title=item['title'],
                        release_year=item['release_year'],
                        cover=ContentFile(item['path'].read_bytes(), name=item['path'].name),
                    )
                    cromo.save()
                    creados += 1
                    continue

                cambios = False

                if cromo.release_year != item['release_year']:
                    cromo.release_year = item['release_year']
                    cambios = True

                if not cromo.cover:
                    cromo.cover = ContentFile(item['path'].read_bytes(), name=item['path'].name)
                    cambios = True

                if cambios:
                    cromo.save()
                    actualizados += 1
                else:
                    sin_cambios += 1

        self.stdout.write(
            self.style.SUCCESS(
                f'Álbum "{album.name}" {"creado" if album_creado else "ya existente"}: '
                f'{creados} cromos nuevos, {actualizados} actualizados, '
                f'{sin_cambios} sin cambios.'
            )
        )

    def _load_manifest(self, ruta):
        try:
            return json.loads(ruta.read_text(encoding='utf-8'))
        except OSError as error:
            raise CommandError(f'No se pudo leer el manifiesto {ruta}: {error}') from error
        except json.JSONDecodeError as error:
            raise CommandError(f'El manifiesto {ruta} no es un JSON válido: {error}') from error

    def _validate_album(self, manifiesto):
        if not isinstance(manifiesto, dict):
            raise CommandError('El manifiesto debe ser un objeto JSON con "album" e "items".')

        album = manifiesto.get('album')
        if not isinstance(album, str) or not album.strip():
            raise CommandError('El manifiesto necesita un "album" con un nombre no vacío.')

        album = album.strip()
        if len(album) > 200:
            raise CommandError('El nombre del álbum no puede superar 200 caracteres.')
        return album

    def _validate_items(self, manifiesto, directorio):
        items = manifiesto.get('items')
        if not isinstance(items, list) or not items:
            raise CommandError('El manifiesto necesita una lista "items" con al menos un cromo.')

        directorio_resuelto = directorio.resolve()
        titulos_vistos = set()
        validados = []

        for posicion, item in enumerate(items, start=1):
            if not isinstance(item, dict):
                raise CommandError(f'El item {posicion} del manifiesto no es un objeto.')

            archivo = item.get('file')
            titulo = item.get('title')
            anio = item.get('release_year')

            if not isinstance(archivo, str) or not archivo.strip():
                raise CommandError(f'El item {posicion} no tiene "file".')
            if not isinstance(titulo, str) or not titulo.strip():
                raise CommandError(f'El item {posicion} no tiene "title".')

            titulo = titulo.strip()
            if len(titulo) > 200:
                raise CommandError(f'El título del item {posicion} supera 200 caracteres.')
            if titulo in titulos_vistos:
                raise CommandError(f'El título "{titulo}" está repetido en el manifiesto.')
            titulos_vistos.add(titulo)

            if anio is not None:
                if isinstance(anio, bool) or not isinstance(anio, int):
                    raise CommandError(f'El "release_year" de "{titulo}" no es un número entero.')
                if anio < 0 or anio > 32767:
                    raise CommandError(f'El "release_year" de "{titulo}" está fuera de rango.')

            ruta = (directorio / archivo).resolve()
            if ruta != directorio_resuelto and directorio_resuelto not in ruta.parents:
                raise CommandError(f'La ruta "{archivo}" sale de la carpeta de imágenes.')
            if not ruta.is_file():
                raise CommandError(f'No existe la imagen "{archivo}" en {directorio}.')

            self._validate_image(ruta, titulo)
            validados.append({
                'path': ruta,
                'title': titulo,
                'release_year': anio,
            })

        return validados

    def _validate_image(self, ruta, titulo):
        try:
            with Image.open(ruta) as imagen:
                imagen.verify()
        except Exception as error:
            raise CommandError(f'La imagen de "{titulo}" no es válida: {error}') from error
