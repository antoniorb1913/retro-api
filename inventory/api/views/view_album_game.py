from rest_framework import viewsets, filters
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticated

from inventory.api.serializers.album_game import AlbumGameSerializer, inventory_game_index
from inventory.models.AlbumGame import AlbumGame


class AlbumGameViewSet(viewsets.ModelViewSet):
    # Inventario privado: sin token no se lee ni se escribe nada.
    permission_classes = [IsAuthenticated]
    queryset = AlbumGame.objects.select_related('album').all()
    serializer_class = AlbumGameSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['title', 'album__name']
    ordering_fields = ['release_year', 'title', 'created_at']
    ordering = ['release_year', 'title']

    def get_queryset(self):
        queryset = super().get_queryset()
        album_id = self.request.query_params.get('album')

        if album_id in (None, ''):
            return queryset

        try:
            album_id = int(album_id)
        except (TypeError, ValueError):
            raise ValidationError({
                'album': ['El parámetro album debe ser un número entero.'],
            })

        return queryset.filter(album_id=album_id)

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['game_index'] = inventory_game_index()
        return context
