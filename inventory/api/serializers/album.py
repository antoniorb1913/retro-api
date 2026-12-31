from rest_framework import serializers

from inventory.api.serializers.album_game import (
    AlbumGamePreviewSerializer,
    album_total_spent,
    is_owned,
)
from inventory.models.Album import Album


class AlbumSerializer(serializers.ModelSerializer):
    """Álbum con su progreso y una vista previa de sus primeros cromos."""

    total_games = serializers.SerializerMethodField()
    owned_games = serializers.SerializerMethodField()
    total_spent = serializers.SerializerMethodField()
    preview_games = serializers.SerializerMethodField()

    class Meta:
        model = Album
        fields = [
            'id', 'name', 'total_games', 'owned_games', 'total_spent', 'preview_games',
            'created_at', 'updated_at',
        ]
        read_only_fields = [
            'total_games', 'owned_games', 'total_spent', 'preview_games',
            'created_at', 'updated_at',
        ]

    def _games(self, obj):
        # La vista prefetchea `games`; si no, esta lista haría una consulta aquí.
        return list(obj.games.all())

    def get_total_games(self, obj):
        return len(self._games(obj))

    def get_owned_games(self, obj):
        return sum(1 for game in self._games(obj) if is_owned(game, self.context))

    def get_total_spent(self, obj):
        total = album_total_spent(self._games(obj), self.context)
        return f'{total:.2f}'

    def get_preview_games(self, obj):
        juegos = self._games(obj)[:4]
        return AlbumGamePreviewSerializer(juegos, many=True, context=self.context).data
