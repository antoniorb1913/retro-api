from decimal import Decimal

from rest_framework import serializers

from inventory.models.AlbumGame import AlbumGame
from inventory.models.Game import Game
from inventory.titles import normalize_title


def inventory_game_index():
    """
    Agrupa los juegos del inventario por título normalizado.

    Cada grupo guarda id y precios para poder resolver el enlace y el gasto sin más consultas.
    El orden por id hace que, cuando hay varias copias empatadas, se elija siempre la misma.
    """
    index = {}
    for game in Game.objects.order_by('id').values('id', 'name', 'price', 'total_price'):
        index.setdefault(normalize_title(game['name']), []).append(game)
    return index


def get_game_index(context):
    """Devuelve el índice del contexto; si falta, lo calcula y lo guarda."""
    index = context.get('game_index')
    if index is None:
        index = inventory_game_index()
        context['game_index'] = index
    return index


def matching_games(title, context):
    """Fichas del inventario que coinciden con un título normalizado."""
    return get_game_index(context).get(normalize_title(title), [])


def _spent_amount(game):
    """Lo gastado en una ficha: el total con gastos o, si falta, el precio del artículo."""
    return game['total_price'] if game['total_price'] is not None else game['price']


def preferred_matching_game(title, context):
    """
    Elige la ficha que se abrirá al pulsar un cromo.

    Si hay varias copias, se prefiere una con precio registrado y, si empatan, la de menor id.
    """
    matches = matching_games(title, context)
    if not matches:
        return None
    return min(matches, key=lambda game: (_spent_amount(game) is None, game['id']))


def album_total_spent(games, context):
    """Suma lo gastado en todas las fichas que coinciden con los cromos de un álbum."""
    index = get_game_index(context)
    titles = {normalize_title(game.title) for game in games}
    total = Decimal('0.00')

    for title in titles:
        for game in index.get(title, []):
            amount = _spent_amount(game)
            if amount is not None:
                total += amount

    return total


def is_owned(game, context):
    """
    Indica si el cromo está conseguido.

    El índice se prepara una vez en el contexto del serializer; si no viene de la vista (por
    ejemplo, en un test que use el serializer suelto), se calcula aquí y se guarda en el propio
    contexto para no repetir la consulta.
    """
    return bool(matching_games(game.title, context))


class AlbumGamePreviewSerializer(serializers.ModelSerializer):
    """Cromo resumido para la vista previa de un álbum."""

    accent_color = serializers.CharField(read_only=True)
    owned = serializers.SerializerMethodField()

    class Meta:
        model = AlbumGame
        fields = ['id', 'title', 'release_year', 'cover', 'accent_color', 'owned']

    def get_owned(self, obj):
        return is_owned(obj, self.context)


class AlbumGameSerializer(serializers.ModelSerializer):
    """Cromo completo: lectura y escritura (la portada se sube por multipart)."""

    accent_color = serializers.CharField(read_only=True)
    owned = serializers.SerializerMethodField()
    game_id = serializers.SerializerMethodField()

    class Meta:
        model = AlbumGame
        fields = [
            'id', 'album', 'title', 'release_year', 'cover',
            'accent_color', 'owned', 'game_id', 'created_at', 'updated_at',
        ]
        read_only_fields = ['accent_color', 'owned', 'created_at', 'updated_at']
        # La validación de título único por álbum se hace en `validate` para dar un mensaje
        # claro en español y no depender de cómo genere DRF el validador de la restricción.
        validators = []

    def get_owned(self, obj):
        return is_owned(obj, self.context)

    def get_game_id(self, obj):
        game = preferred_matching_game(obj.title, self.context)
        return game['id'] if game is not None else None

    def validate(self, attrs):
        album = attrs.get('album', getattr(self.instance, 'album', None))
        title = attrs.get('title', getattr(self.instance, 'title', None))

        if album is not None and title:
            repetidos = AlbumGame.objects.filter(album=album, title=title)
            if self.instance is not None:
                repetidos = repetidos.exclude(pk=self.instance.pk)

            if repetidos.exists():
                raise serializers.ValidationError({
                    'title': 'Ya hay un juego con ese título en este álbum.',
                })

        return attrs
