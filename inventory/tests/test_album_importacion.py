"""
Tests de la tarea 3: comando de importación de un álbum.

Qué se comprueba:
  - Crea el álbum y sus cromos a partir de una carpeta de imágenes y un manifiesto JSON.
  - Convierte las portadas a WebP y les calcula color de acento.
  - Es idempotente: repetirlo no duplica cromos ni vuelve a subir las portadas.
  - Si cambia el año en el manifiesto, actualiza el cromo existente.
  - Un manifiesto inválido, un archivo que falta o una imagen que no es imagen se rechazan
    antes de escribir nada en la base de datos.

Ejecutar solo estos tests:
    docker compose exec -T api python manage.py test inventory.tests.test_album_importacion
"""
import json
import shutil
import tempfile
from io import StringIO
from pathlib import Path

from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase, override_settings
from PIL import Image

from inventory.models.Album import Album
from inventory.models.AlbumGame import AlbumGame

MEDIA_TEMPORAL = tempfile.mkdtemp(prefix='test_album_importacion_media_')


@override_settings(MEDIA_ROOT=MEDIA_TEMPORAL)
class ImportarAlbumTests(TestCase):
    """El comando crea, actualiza y rechaza sin dejar datos a medias."""

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(MEDIA_TEMPORAL, ignore_errors=True)
        super().tearDownClass()

    def setUp(self):
        self.origen = tempfile.TemporaryDirectory()
        self.raiz = Path(self.origen.name)
        self.imagenes = self.raiz / 'imagenes'
        self.imagenes.mkdir()
        self.manifiesto = self.raiz / 'manifiesto.json'

    def tearDown(self):
        self.origen.cleanup()

    def _imagen(self, nombre='portada.png', color=(200, 30, 30)):
        ruta = self.imagenes / nombre
        Image.new('RGB', (40, 30), color).save(ruta, format='PNG')
        return ruta

    def _escribir_manifiesto(self, items, album='Saga de prueba'):
        self.manifiesto.write_text(
            json.dumps({'album': album, 'items': items}),
            encoding='utf-8',
        )

    def _importar(self):
        return call_command(
            'import_album',
            dir=str(self.imagenes),
            manifest=str(self.manifiesto),
            stdout=StringIO(),
        )

    # ── Camino feliz ────────────────────────────────────────────────────────

    def test_importa_album_y_cromos_con_portadas_en_webp(self):
        self._imagen('gta_3.png')
        self._imagen('gta_vice_city.png', color=(20, 40, 220))
        self._escribir_manifiesto([
            {'file': 'gta_3.png', 'title': 'Grand Theft Auto: III', 'release_year': 2001},
            {
                'file': 'gta_vice_city.png',
                'title': 'Grand Theft Auto: Vice City',
                'release_year': 2002,
            },
        ], album='Grand Theft Auto')

        self._importar()

        album = Album.objects.get(name='Grand Theft Auto')
        cromos = list(album.games.all())
        self.assertEqual(len(cromos), 2)
        self.assertEqual(
            sorted(cromo.title for cromo in cromos),
            ['Grand Theft Auto: III', 'Grand Theft Auto: Vice City'],
        )
        for cromo in cromos:
            with self.subTest(cromo=cromo.title):
                self.assertTrue(cromo.cover.name.endswith('.webp'), cromo.cover.name)
                self.assertTrue(cromo.cover.storage.exists(cromo.cover.name))
                self.assertRegex(cromo.accent_color, r'^#[0-9a-f]{6}$')

    def test_importar_dos_veces_no_duplica_ni_vuelve_a_subir_la_portada(self):
        self._imagen('uno.png')
        self._escribir_manifiesto([
            {'file': 'uno.png', 'title': 'Juego Uno', 'release_year': 1995},
        ])

        self._importar()
        cromo = AlbumGame.objects.get(title='Juego Uno')
        nombre_portada = cromo.cover.name

        self._importar()

        self.assertEqual(Album.objects.count(), 1)
        self.assertEqual(AlbumGame.objects.count(), 1)
        cromo.refresh_from_db()
        self.assertEqual(cromo.cover.name, nombre_portada)

    def test_si_cambia_el_ano_en_el_manifiesto_actualiza_el_cromo(self):
        self._imagen('uno.png')
        self._escribir_manifiesto([
            {'file': 'uno.png', 'title': 'Juego Uno', 'release_year': 1995},
        ])
        self._importar()

        self._escribir_manifiesto([
            {'file': 'uno.png', 'title': 'Juego Uno', 'release_year': 1996},
        ])
        self._importar()

        self.assertEqual(Album.objects.count(), 1)
        self.assertEqual(AlbumGame.objects.get(title='Juego Uno').release_year, 1996)

    # ── Errores: no se escribe nada ─────────────────────────────────────────

    def test_un_titulo_repetido_en_el_manifiesto_se_rechaza_sin_crear_nada(self):
        self._imagen('uno.png')
        self._escribir_manifiesto([
            {'file': 'uno.png', 'title': 'Juego repetido', 'release_year': 1995},
            {'file': 'uno.png', 'title': 'Juego repetido', 'release_year': 1996},
        ])

        with self.assertRaises(CommandError):
            self._importar()

        self.assertEqual(Album.objects.count(), 0)
        self.assertEqual(AlbumGame.objects.count(), 0)

    def test_una_imagen_que_falta_se_rechaza_sin_crear_nada(self):
        self._escribir_manifiesto([
            {'file': 'no_existe.png', 'title': 'Juego sin imagen', 'release_year': 1995},
        ])

        with self.assertRaises(CommandError):
            self._importar()

        self.assertEqual(Album.objects.count(), 0)

    def test_un_archivo_que_no_es_imagen_se_rechaza_sin_crear_nada(self):
        (self.imagenes / 'notas.txt').write_text('no es una imagen', encoding='utf-8')
        self._escribir_manifiesto([
            {'file': 'notas.txt', 'title': 'Juego con archivo inválido', 'release_year': 1995},
        ])

        with self.assertRaises(CommandError):
            self._importar()

        self.assertEqual(Album.objects.count(), 0)

    def test_un_manifiesto_sin_items_se_rechaza(self):
        self._escribir_manifiesto([])

        with self.assertRaises(CommandError):
            self._importar()

        self.assertEqual(Album.objects.count(), 0)
