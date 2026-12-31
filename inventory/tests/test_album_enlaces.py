"""
Tests de la tarea 7: enlace de cromos al juego y total gastado de la saga.

Qué se comprueba:
  - Los cromos exponen `game_id` por título normalizado y `null` si el juego falta.
  - Si hay varias copias, se abre la que tiene precio y, si empatan, la de menor id.
  - `total_spent` suma `total_price` (o `price` si falta) de todas las copias que coinciden.
  - Un álbum sin juegos en el inventario devuelve `"0.00"`.
  - `game_id` y `total_spent` son de solo lectura.

Ejecutar solo estos tests:
    docker compose exec -T api python manage.py test inventory.tests.test_album_enlaces
"""
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from inventory.models.Album import Album
from inventory.models.AlbumGame import AlbumGame
from inventory.models.Game import Game

User = get_user_model()


class AlbumEnlacesTests(TestCase):
    """Contrato de los campos calculados que enlazan cromos y calculan el gasto."""

    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(
            email='album.enlaces@example.com',
            username='album_enlaces',
            password='ClaveDePrueba123!',
        )
        cls.album = Album.objects.create(name='Grand Theft Auto')
        cls.album_vacio = Album.objects.create(name='Saga sin juegos')

        # Duplicado de San Andreas: la primera copia no tiene precio y la segunda sí.
        cls.san_andreas_sin_precio = Game.objects.create(
            name='Grand Theft Auto: San Andreas',
        )
        cls.san_andreas_con_precio = Game.objects.create(
            name='Grand Theft Auto: San Andreas',
            price=Decimal('15.00'),
            total_price=Decimal('20.30'),
        )
        cls.gta_iii = Game.objects.create(
            name='Grand Theft Auto: III',
            price=Decimal('9.00'),
            total_price=Decimal('14.28'),
        )
        cls.gta_iv = Game.objects.create(
            name='Grand Theft Auto: IV',
            price=Decimal('5.00'),
        )
        # No pertenece al álbum: no debe entrar en su gasto.
        Game.objects.create(
            name='The Legend of Zelda',
            price=Decimal('40.00'),
            total_price=Decimal('50.00'),
        )
        # Otra copia con precio de San Andreas: el gasto debe sumar todas las copias.
        cls.san_andreas_extra = Game.objects.create(
            name='Grand Theft Auto: San Andreas',
            price=Decimal('7.00'),
            total_price=Decimal('8.00'),
        )

        cls.cromo_san_andreas = AlbumGame.objects.create(
            album=cls.album,
            title='Grand Theft Auto: San Andreas',
            release_year=2004,
        )
        cls.cromo_iii = AlbumGame.objects.create(
            album=cls.album,
            title='Grand Theft Auto III',
            release_year=2001,
        )
        cls.cromo_iv = AlbumGame.objects.create(
            album=cls.album,
            title='Grand Theft Auto: IV',
            release_year=2008,
        )
        cls.cromo_falta = AlbumGame.objects.create(
            album=cls.album,
            title='Grand Theft Auto: VI',
            release_year=2026,
        )
        cls.cromo_vacio = AlbumGame.objects.create(
            album=cls.album_vacio,
            title='Juego que no existe',
        )

    def setUp(self):
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

    # ── game_id ──────────────────────────────────────────────────────────────

    def test_los_cromos_traen_el_id_del_juego_por_titulo_normalizado(self):
        respuesta = self.client.get('/api/album-games/', {'album': self.album.id})

        self.assertEqual(respuesta.status_code, 200)
        por_titulo = {cromo['title']: cromo for cromo in respuesta.json()}
        self.assertEqual(
            por_titulo['Grand Theft Auto III']['game_id'],
            self.gta_iii.id,
        )
        self.assertEqual(
            por_titulo['Grand Theft Auto: IV']['game_id'],
            self.gta_iv.id,
        )
        self.assertIsNone(por_titulo['Grand Theft Auto: VI']['game_id'])

    def test_si_hay_varias_copias_prefiere_la_que_tiene_precio(self):
        respuesta = self.client.get(f'/api/album-games/{self.cromo_san_andreas.id}/')

        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(
            respuesta.json()['game_id'],
            self.san_andreas_con_precio.id,
        )
        self.assertNotEqual(
            respuesta.json()['game_id'],
            self.san_andreas_sin_precio.id,
        )

    def test_si_empatan_las_copias_con_precio_elige_la_de_menor_id(self):
        respuesta = self.client.get(f'/api/album-games/{self.cromo_san_andreas.id}/')

        self.assertEqual(
            respuesta.json()['game_id'],
            min(self.san_andreas_con_precio.id, self.san_andreas_extra.id),
        )

    # ── total_spent ──────────────────────────────────────────────────────────

    def test_el_album_suma_el_gasto_de_todas_las_copias_que_coinciden(self):
        respuesta = self.client.get(f'/api/albums/{self.album.id}/')

        self.assertEqual(respuesta.status_code, 200)
        data = respuesta.json()
        self.assertEqual(data['owned_games'], 3)
        # 20.30 + 14.28 + 5.00 (precio de IV, sin total) + 8.00 (copia extra).
        self.assertEqual(data['total_spent'], '47.58')

    def test_la_lista_de_albumes_tambien_trae_el_gasto(self):
        respuesta = self.client.get('/api/albums/')

        self.assertEqual(respuesta.status_code, 200)
        por_nombre = {album['name']: album for album in respuesta.json()}
        self.assertEqual(por_nombre['Grand Theft Auto']['total_spent'], '47.58')

    def test_un_album_sin_juegos_del_inventario_devuelve_gasto_cero(self):
        respuesta = self.client.get(f'/api/albums/{self.album_vacio.id}/')

        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.json()['total_spent'], '0.00')

    # ── Solo lectura ─────────────────────────────────────────────────────────

    def test_los_campos_calculados_ignoran_lo_que_se_envia_al_crear(self):
        album = self.client.post(
            '/api/albums/',
            {'name': 'Saga nueva', 'total_spent': '999.99'},
            format='json',
        )
        cromo = self.client.post(
            '/api/album-games/',
            {
                'album': self.album.id,
                'title': 'Juego nuevo sin inventario',
                'game_id': self.gta_iii.id,
            },
            format='json',
        )

        self.assertEqual(album.status_code, 201, album.content)
        self.assertEqual(album.json()['total_spent'], '0.00')
        self.assertEqual(cromo.status_code, 201, cromo.content)
        self.assertIsNone(cromo.json()['game_id'])
