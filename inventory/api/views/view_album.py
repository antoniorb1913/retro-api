from rest_framework import viewsets, filters
from rest_framework.permissions import IsAuthenticated

from inventory.api.serializers.album import AlbumSerializer
from inventory.api.serializers.album_game import inventory_game_index
from inventory.models.Album import Album


class AlbumViewSet(viewsets.ModelViewSet):
    # Inventario privado: sin token no se lee ni se escribe nada.
    permission_classes = [IsAuthenticated]
    queryset = Album.objects.prefetch_related('games').all()
    serializer_class = AlbumSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name']
    ordering_fields = ['name', 'created_at']
    ordering = ['name']

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['game_index'] = inventory_game_index()
        return context
