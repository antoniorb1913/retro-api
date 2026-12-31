"""
Tests de la tarea 1: modelos de álbumes, portada en WebP y admin.

Qué se comprueba:
  - Una portada subida en PNG/JPEG acaba guardada como WebP, a 640 px de ancho como máximo.
  - El color de acento se extrae de la portada y queda en un valor hexadecimal válido.
  - Al reemplazar o quitar una portada se borra el archivo anterior.
  - Al borrar un cromo (o su álbum, en cascada) se borra su portada del almacenamiento.
  - No se repite un título dentro del mismo álbum, pero sí en álbumes distintos.
  - `ItemImage` sigue convirtiendo a WebP después de mover la lógica a `inventory/images.py`.
  - Las páginas del admin de álbumes y cromos abren sin error.

Ejecutar solo estos tests:
    docker compose exec api python manage.py test inventory.tests.test_album_modelos
"""
import shutil
import tempfile
from io import BytesIO

from django.contrib.auth import get_user_model
from django.contrib.contenttypes.models import ContentType
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import IntegrityError, transaction
from django.test import Client, TestCase, override_settings
from PIL import Image

from inventory.images import extract_accent_color
from inventory.models.Album import Album
from inventory.models.AlbumGame import AlbumGame
from inventory.models.Console import Console
from inventory.models.Image import ItemImage

User = get_user_model()

# Las imágenes se guardan en una carpeta temporal para no ensuciar `media/` durante los tests.
MEDIA_TEMPORAL = tempfile.mkdtemp(prefix='test_album_modelos_media_')


def imagen_png(color=(200, 30, 30), tamano=(40, 30)):
    """Genera un PNG real en memoria (el campo ImageField valida que sea una imagen de verdad)."""
    salida = BytesIO()
    Image.new('RGB', tamano, color).save(salida, format='PNG')
    return salida.getvalue()


def archivo_portada(nombre='portada.png', color=(200, 30, 30), tamano=(40, 30)):
    return SimpleUploadedFile(
        nombre,
        imagen_png(color=color, tamano=tamano),
        content_type='image/png',
    )


@override_settings(MEDIA_ROOT=MEDIA_TEMPORAL)
class AlbumModelosTests(TestCase):
    """Modelos, portada, color de acento y limpieza de archivos."""

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(MEDIA_TEMPORAL, ignore_errors=True)
        super().tearDownClass()

    def setUp(self):
        self.album = Album.objects.create(name='Grand Theft Auto')
        self.storage = AlbumGame._meta.get_field('cover').storage

    def _cromo_con_portada(self, **extra):
        return AlbumGame.objects.create(
            album=self.album,
            title='Grand Theft Auto: III',
            release_year=2001,
            cover=archivo_portada(),
            **extra,
        )

    # ── Portada, WebP y color de acento ──────────────────────────────────────

    def test_la_portada_se_guarda_como_webp(self):
        """Un PNG subido no se guarda como PNG: se convierte a WebP."""
        cromo = self._cromo_con_portada()
        cromo.refresh_from_db()

        self.assertTrue(cromo.cover.name.endswith('.webp'), cromo.cover.name)
        self.assertTrue(cromo.cover.name.startswith('albums/'), cromo.cover.name)
        self.assertTrue(self.storage.exists(cromo.cover.name))
        with Image.open(cromo.cover.path) as imagen:
            self.assertEqual(imagen.format, 'WEBP')

    def test_la_portada_no_supera_640_px_de_ancho(self):
        """Las portadas grandes se reducen para no ocupar de más, manteniendo la proporción."""
        cromo = AlbumGame.objects.create(
            album=self.album,
            title='Grand Theft Auto: San Andreas',
            cover=archivo_portada(tamano=(1000, 500)),
        )
        cromo.refresh_from_db()

        with Image.open(cromo.cover.path) as imagen:
            self.assertEqual(imagen.size, (640, 320))

    def test_el_color_de_acento_es_un_hexadecimal_de_la_portada(self):
        cromo = self._cromo_con_portada()
        cromo.refresh_from_db()

        self.assertRegex(cromo.accent_color, r'^#[0-9a-f]{6}$')

    def test_el_color_de_acento_de_una_portada_en_blanco_y_negro_es_neutro(self):
        """Si la portada no tiene color, el acento no puede inventarse un tono."""
        archivo = archivo_portada(color=(128, 128, 128))

        color = extract_accent_color(archivo)

        canales = [int(color[posicion:posicion + 2], 16) for posicion in (1, 3, 5)]
        self.assertEqual(canales[0], canales[1])
        self.assertEqual(canales[1], canales[2])

    def test_un_cromo_sin_portada_no_tiene_color_de_acento(self):
        cromo = AlbumGame.objects.create(
            album=self.album,
            title='Grand Theft Auto: IV',
        )

        self.assertEqual(cromo.accent_color, '')
        self.assertFalse(cromo.cover)

    def test_cambiar_la_portada_borra_la_anterior_y_recalcula_el_color(self):
        cromo = self._cromo_con_portada()
        nombre_anterior = cromo.cover.name
        color_anterior = cromo.accent_color

        cromo.cover = archivo_portada(color=(20, 40, 220))
        cromo.save()
        cromo.refresh_from_db()

        self.assertNotEqual(cromo.cover.name, nombre_anterior)
        self.assertFalse(self.storage.exists(nombre_anterior))
        self.assertTrue(self.storage.exists(cromo.cover.name))
        self.assertNotEqual(cromo.accent_color, color_anterior)

    def test_quitar_la_portada_borra_el_archivo_y_el_color(self):
        cromo = self._cromo_con_portada()
        nombre_anterior = cromo.cover.name

        cromo.cover = None
        cromo.save()
        cromo.refresh_from_db()

        self.assertFalse(self.storage.exists(nombre_anterior))
        self.assertEqual(cromo.accent_color, '')
        self.assertFalse(cromo.cover)

    # ── Limpieza al borrar ───────────────────────────────────────────────────

    def test_borrar_el_cromo_borra_su_portada(self):
        cromo = self._cromo_con_portada()
        nombre = cromo.cover.name

        cromo.delete()

        self.assertFalse(self.storage.exists(nombre))

    def test_borrar_el_album_borra_las_portadas_de_sus_cromos(self):
        """El borrado en cascada también tiene que limpiar los archivos."""
        primero = self._cromo_con_portada()
        segundo = AlbumGame.objects.create(
            album=self.album,
            title='Grand Theft Auto: Vice City',
            cover=archivo_portada(color=(20, 40, 220)),
        )
        nombres = [primero.cover.name, segundo.cover.name]

        self.album.delete()

        self.assertEqual(AlbumGame.objects.count(), 0)
        for nombre in nombres:
            with self.subTest(archivo=nombre):
                self.assertFalse(self.storage.exists(nombre))

    # ── Restricciones y orden ────────────────────────────────────────────────

    def test_no_se_repite_un_titulo_en_el_mismo_album(self):
        AlbumGame.objects.create(album=self.album, title='Grand Theft Auto: V')

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                AlbumGame.objects.create(album=self.album, title='Grand Theft Auto: V')

    def test_el_mismo_titulo_si_se_puede_repetir_en_otro_album(self):
        otro = Album.objects.create(name='Grand Theft Auto: The Trilogy')
        AlbumGame.objects.create(album=self.album, title='Grand Theft Auto: V')

        cromo = AlbumGame.objects.create(album=otro, title='Grand Theft Auto: V')

        self.assertEqual(cromo.album, otro)

    def test_los_albumes_se_ordenan_por_nombre(self):
        Album.objects.create(name='Zelda')

        nombres = list(Album.objects.values_list('name', flat=True))

        self.assertEqual(nombres, ['Grand Theft Auto', 'Zelda'])

    def test_un_album_no_puede_repetir_nombre(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Album.objects.create(name='Grand Theft Auto')

    # ── El refactor de imágenes no rompe ItemImage ───────────────────────────

    def test_itemimage_sigue_convirtiendo_a_webp(self):
        consola = Console.objects.create(name='Consola de prueba')
        tipo = ContentType.objects.get_for_model(Console)

        imagen = ItemImage.objects.create(
            content_type=tipo,
            object_id=consola.id,
            image=archivo_portada(nombre='foto.png'),
        )
        imagen.refresh_from_db()

        self.assertTrue(imagen.image.name.endswith('.webp'), imagen.image.name)
        self.assertTrue(imagen.image.name.startswith('consoles/'), imagen.image.name)
        self.assertTrue(imagen.image.storage.exists(imagen.image.name))


class AdminAlbumesTests(TestCase):
    """Las páginas nuevas del admin se construyen sin errores."""

    @classmethod
    def setUpTestData(cls):
        cls.admin = User.objects.create_superuser(
            email='admin.albumes@example.com',
            username='admin_albumes',
            password='ClaveDePrueba123!',
        )

    def setUp(self):
        self.client = Client(SERVER_NAME='localhost')
        self.client.force_login(self.admin)

    def test_las_paginas_del_admin_de_albumes_abren(self):
        rutas = [
            '/admin/inventory/album/',
            '/admin/inventory/album/add/',
            '/admin/inventory/albumgame/',
            '/admin/inventory/albumgame/add/',
        ]

        for ruta in rutas:
            with self.subTest(ruta=ruta):
                respuesta = self.client.get(ruta)
                self.assertEqual(respuesta.status_code, 200, f'{ruta} no responde correctamente')
