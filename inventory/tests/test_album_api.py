"""
Tests de la tarea 2: API de álbumes y cromos.

Qué se comprueba:
  - Los dos recursos exigen autenticación (401 sin token, también al escribir y borrar).
  - La lista y el detalle de un álbum traen `total_games`, `owned_games` y hasta 4
    `preview_games` ordenados.
  - `owned` se calcula por título normalizado contra los `Game` del inventario.
  - Los cromos se filtran por `?album=<id>` y aceptan búsqueda y ordenación.
  - El CRUD básico de álbumes y cromos funciona.
  - La portada se sube por multipart, se guarda como WebP y al borrar el cromo desaparece.
  - Las validaciones devuelven 400 (campos obligatorios, título repetido, imagen no válida).
  - Los listados hacen un número fijo de consultas (sin N+1).

Ejecutar solo estos tests:
    docker compose exec -T api python manage.py test inventory.tests.test_album_api
"""
import shutil
import tempfile
from io import BytesIO

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from PIL import Image
from rest_framework.test import APIClient

from inventory.models.Album import Album
from inventory.models.AlbumGame import AlbumGame
from inventory.models.Game import Game

User = get_user_model()

MEDIA_TEMPORAL = tempfile.mkdtemp(prefix='test_album_api_media_')


def archivo_imagen(nombre='portada.png', color=(200, 30, 30), tamano=(40, 30)):
    salida = BytesIO()
    Image.new('RGB', tamano, color).save(salida, format='PNG')
    return SimpleUploadedFile(nombre, salida.getvalue(), content_type='image/png')


@override_settings(MEDIA_ROOT=MEDIA_TEMPORAL)
class AlbumApiTests(TestCase):
    """Contrato, permisos, validaciones, portada y número de consultas."""

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(MEDIA_TEMPORAL, ignore_errors=True)
        super().tearDownClass()

    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(
            email='album.api@example.com',
            username='album_api',
            password='ClaveDePrueba123!',
        )

        # Juegos del inventario que activan tres de los cinco cromos de GTA.
        Game.objects.create(name='Grand Theft Auto: III')
        Game.objects.create(name='Grand Theft Auto: Vice City')
        Game.objects.create(name='Pokemon Rojo')

        cls.gta = Album.objects.create(name='Grand Theft Auto')
        cls.zelda = Album.objects.create(name='The Legend of Zelda')

        cls.cromo_pokemon = AlbumGame.objects.create(
            album=cls.gta, title='Pokémon Rojo', release_year=1996,
        )
        cls.cromo_3 = AlbumGame.objects.create(
            album=cls.gta, title='Grand Theft Auto III', release_year=2001,
        )
        cls.cromo_vice = AlbumGame.objects.create(
            album=cls.gta, title='Grand Theft Auto: Vice City', release_year=2002,
        )
        cls.cromo_san_andreas = AlbumGame.objects.create(
            album=cls.gta, title='Grand Theft Auto: San Andreas', release_year=2004,
        )
        cls.cromo_vi = AlbumGame.objects.create(
            album=cls.gta, title='Grand Theft Auto: VI', release_year=2026,
        )
        cls.cromo_zelda = AlbumGame.objects.create(
            album=cls.zelda, title='The Legend of Zelda', release_year=1986,
        )

    def setUp(self):
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)
        self.anonimo = APIClient()

    # ── Permisos ─────────────────────────────────────────────────────────────

    def test_sin_token_los_recursos_nuevos_responden_401(self):
        rutas = [
            '/api/albums/',
            f'/api/albums/{self.gta.id}/',
            '/api/album-games/',
            f'/api/album-games/{self.cromo_3.id}/',
        ]
        for ruta in rutas:
            with self.subTest(ruta=ruta):
                self.assertEqual(self.anonimo.get(ruta).status_code, 401)

    def test_sin_token_no_se_puede_escribir_ni_borrar(self):
        crear_album = self.anonimo.post('/api/albums/', {'name': 'Álbum intruso'}, format='json')
        crear_cromo = self.anonimo.post(
            '/api/album-games/',
            {'album': self.gta.id, 'title': 'Cromo intruso'},
            format='json',
        )
        borrar_cromo = self.anonimo.delete(f'/api/album-games/{self.cromo_3.id}/')

        self.assertEqual(crear_album.status_code, 401)
        self.assertEqual(crear_cromo.status_code, 401)
        self.assertEqual(borrar_cromo.status_code, 401)
        self.assertFalse(Album.objects.filter(name='Álbum intruso').exists())
        self.assertFalse(AlbumGame.objects.filter(title='Cromo intruso').exists())
        self.assertTrue(AlbumGame.objects.filter(pk=self.cromo_3.id).exists())

    # ── Lista y detalle de álbumes ───────────────────────────────────────────

    def test_la_lista_de_albumes_trae_progreso_y_vista_previa(self):
        respuesta = self.client.get('/api/albums/')

        self.assertEqual(respuesta.status_code, 200)
        data = respuesta.json()
        self.assertEqual([album['name'] for album in data],
                         ['Grand Theft Auto', 'The Legend of Zelda'])

        gta = next(album for album in data if album['name'] == 'Grand Theft Auto')
        self.assertEqual(gta['total_games'], 5)
        self.assertEqual(gta['owned_games'], 3)
        self.assertEqual(len(gta['preview_games']), 4)
        self.assertEqual(
            [cromo['title'] for cromo in gta['preview_games']],
            [
                'Pokémon Rojo',
                'Grand Theft Auto III',
                'Grand Theft Auto: Vice City',
                'Grand Theft Auto: San Andreas',
            ],
        )
        self.assertEqual(
            [cromo['owned'] for cromo in gta['preview_games']],
            [True, True, True, False],
        )

        zelda = next(album for album in data if album['name'] == 'The Legend of Zelda')
        self.assertEqual(zelda['total_games'], 1)
        self.assertEqual(zelda['owned_games'], 0)

    def test_el_detalle_del_album_trae_el_mismo_resumen(self):
        respuesta = self.client.get(f'/api/albums/{self.gta.id}/')

        self.assertEqual(respuesta.status_code, 200)
        data = respuesta.json()
        self.assertEqual(data['name'], 'Grand Theft Auto')
        self.assertEqual(data['total_games'], 5)
        self.assertEqual(data['owned_games'], 3)
        self.assertEqual(len(data['preview_games']), 4)

    def test_owned_se_calcula_por_titulo_normalizado(self):
        """
        Mayúsculas, dos puntos y tildes no impiden la coincidencia:
        `Grand Theft Auto III` (cromo) ↔ `Grand Theft Auto: III` (inventario),
        `Pokémon Rojo` (cromo) ↔ `Pokemon Rojo` (inventario).
        """
        respuesta = self.client.get(
            '/api/album-games/',
            {'album': self.gta.id},
        )
        por_titulo = {cromo['title']: cromo['owned'] for cromo in respuesta.json()}

        self.assertTrue(por_titulo['Grand Theft Auto III'])
        self.assertTrue(por_titulo['Pokémon Rojo'])
        self.assertFalse(por_titulo['Grand Theft Auto: San Andreas'])
        self.assertFalse(por_titulo['Grand Theft Auto: VI'])

    # ── Filtro, búsqueda y ordenación ────────────────────────────────────────

    def test_los_cromos_se_filtran_por_album(self):
        respuesta = self.client.get('/api/album-games/', {'album': self.gta.id})

        self.assertEqual(respuesta.status_code, 200)
        data = respuesta.json()
        self.assertEqual(len(data), 5)
        self.assertTrue(all(cromo['album'] == self.gta.id for cromo in data))

    def test_un_album_inexistente_devuelve_la_lista_vacia(self):
        respuesta = self.client.get('/api/album-games/', {'album': 999999})

        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.json(), [])

    def test_un_album_no_numerico_responde_400(self):
        respuesta = self.client.get('/api/album-games/', {'album': 'no-es-un-numero'})

        self.assertEqual(respuesta.status_code, 400)
        self.assertIn('album', respuesta.json())

    def test_albumes_aceptan_busqueda_y_ordenacion(self):
        busqueda = self.client.get('/api/albums/', {'search': 'zelda'})
        orden = self.client.get('/api/albums/', {'ordering': '-name'})

        self.assertEqual([album['name'] for album in busqueda.json()],
                         ['The Legend of Zelda'])
        self.assertEqual(orden.json()[0]['name'], 'The Legend of Zelda')

    def test_los_cromos_aceptan_ordenacion_por_ano(self):
        respuesta = self.client.get(
            '/api/album-games/',
            {'album': self.gta.id, 'ordering': '-release_year'},
        )

        self.assertEqual(respuesta.json()[0]['title'], 'Grand Theft Auto: VI')

    # ── CRUD de álbumes ──────────────────────────────────────────────────────

    def test_crud_de_album(self):
        creado = self.client.post('/api/albums/', {'name': 'Metal Gear Solid'}, format='json')
        self.assertEqual(creado.status_code, 201, creado.content)
        data = creado.json()
        self.assertEqual(data['name'], 'Metal Gear Solid')
        self.assertEqual(data['total_games'], 0)
        self.assertEqual(data['owned_games'], 0)
        self.assertEqual(data['preview_games'], [])

        editado = self.client.patch(
            f'/api/albums/{data["id"]}/',
            {'name': 'Metal Gear'},
            format='json',
        )
        self.assertEqual(editado.status_code, 200)
        self.assertEqual(editado.json()['name'], 'Metal Gear')

        borrado = self.client.delete(f'/api/albums/{data["id"]}/')
        self.assertEqual(borrado.status_code, 204)
        self.assertFalse(Album.objects.filter(pk=data['id']).exists())

    def test_no_se_puede_repetir_el_nombre_de_un_album(self):
        respuesta = self.client.post(
            '/api/albums/',
            {'name': 'Grand Theft Auto'},
            format='json',
        )

        self.assertEqual(respuesta.status_code, 400)
        self.assertIn('name', respuesta.json())

    # ── CRUD y validaciones de cromos ────────────────────────────────────────

    def test_campos_obligatorios_al_crear_un_cromo(self):
        respuesta = self.client.post('/api/album-games/', {}, format='json')

        self.assertEqual(respuesta.status_code, 400)
        self.assertIn('album', respuesta.json())
        self.assertIn('title', respuesta.json())

    def test_no_se_puede_repetir_un_titulo_en_el_mismo_album(self):
        respuesta = self.client.post(
            '/api/album-games/',
            {'album': self.gta.id, 'title': 'Grand Theft Auto III'},
            format='json',
        )

        self.assertEqual(respuesta.status_code, 400)
        self.assertIn('title', respuesta.json())
        self.assertEqual(
            respuesta.json()['title'],
            ['Ya hay un juego con ese título en este álbum.'],
        )

    def test_el_mismo_titulo_si_se_puede_crear_en_otro_album(self):
        respuesta = self.client.post(
            '/api/album-games/',
            {'album': self.zelda.id, 'title': 'Grand Theft Auto III'},
            format='json',
        )

        self.assertEqual(respuesta.status_code, 201, respuesta.content)
        self.assertEqual(respuesta.json()['album'], self.zelda.id)
        self.assertTrue(
            respuesta.json()['owned'],
            'el juego está en el inventario; el álbum en el que se cree el cromo no cambia eso',
        )

    def test_el_ano_no_numerico_responde_400(self):
        respuesta = self.client.post(
            '/api/album-games/',
            {'album': self.gta.id, 'title': 'Cromo con año raro', 'release_year': 'pronto'},
            format='json',
        )

        self.assertEqual(respuesta.status_code, 400)
        self.assertIn('release_year', respuesta.json())

    # ── Portada: multipart, WebP y borrado ───────────────────────────────────

    def test_crear_cromo_con_portada_por_multipart(self):
        respuesta = self.client.post(
            '/api/album-games/',
            {
                'album': self.gta.id,
                'title': 'Grand Theft Auto: Chinatown Wars',
                'release_year': 2009,
                'cover': archivo_imagen(),
            },
            format='multipart',
        )

        self.assertEqual(respuesta.status_code, 201, respuesta.content)
        data = respuesta.json()
        self.assertTrue(data['cover'].endswith('.webp'), data['cover'])
        self.assertRegex(data['accent_color'], r'^#[0-9a-f]{6}$')
        self.assertFalse(data['owned'])

        cromo = AlbumGame.objects.get(pk=data['id'])
        self.assertTrue(cromo.cover.name.startswith('albums/'))
        self.assertTrue(cromo.cover.storage.exists(cromo.cover.name))

    def test_actualizar_la_portada_por_patch_y_borrar_el_cromo(self):
        cromo = AlbumGame.objects.create(
            album=self.gta,
            title='Grand Theft Auto: Advance',
            cover=archivo_imagen(),
        )
        nombre_anterior = cromo.cover.name

        respuesta = self.client.patch(
            f'/api/album-games/{cromo.id}/',
            {'cover': archivo_imagen(color=(20, 40, 220))},
            format='multipart',
        )

        self.assertEqual(respuesta.status_code, 200, respuesta.content)
        cromo.refresh_from_db()
        self.assertNotEqual(cromo.cover.name, nombre_anterior)
        self.assertFalse(cromo.cover.storage.exists(nombre_anterior))
        self.assertTrue(cromo.cover.storage.exists(cromo.cover.name))

        nombre_actual = cromo.cover.name
        borrado = self.client.delete(f'/api/album-games/{cromo.id}/')
        self.assertEqual(borrado.status_code, 204)
        self.assertFalse(cromo.cover.storage.exists(nombre_actual))

    def test_un_archivo_que_no_es_imagen_responde_400(self):
        archivo = SimpleUploadedFile(
            'notas.txt',
            b'esto no es una imagen',
            content_type='text/plain',
        )
        respuesta = self.client.post(
            '/api/album-games/',
            {
                'album': self.gta.id,
                'title': 'Cromo con archivo inválido',
                'cover': archivo,
            },
            format='multipart',
        )

        self.assertEqual(respuesta.status_code, 400)
        self.assertIn('cover', respuesta.json())
        self.assertFalse(AlbumGame.objects.filter(title='Cromo con archivo inválido').exists())

    # ── N+1 ──────────────────────────────────────────────────────────────────

    def test_los_listados_hacen_un_numero_fijo_de_consultas(self):
        """
        Álbumes: 1 consulta de álbumes + 1 de cromos prefetcheados + 1 de títulos del inventario.
        Cromos: 1 consulta de cromos + 1 de títulos del inventario.
        """
        with self.assertNumQueries(3):
            self.client.get('/api/albums/')

        with self.assertNumQueries(3):
            self.client.get(f'/api/albums/{self.gta.id}/')

        with self.assertNumQueries(2):
            self.client.get('/api/album-games/', {'album': self.gta.id})
