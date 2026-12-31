import logging
from pathlib import Path
from uuid import uuid4

from django.db import models
from django.db.models.signals import post_delete
from django.dispatch import receiver
from django.utils.text import slugify

from inventory.images import convert_image_to_webp, extract_accent_color
from .Album import Album

logger = logging.getLogger(__name__)


def album_game_cover_upload_path(instance, filename):
    """
    Ruta de la portada de un cromo: `albums/<album>-<id>/<uuid>.<extensión>`.

    Se usa un UUID para que dos portadas nunca se pisen y no se confía en el nombre original.
    La extensión se conserva porque la conversión a WebP cambia el nombre después.
    """
    album_slug = slugify(instance.album.name)[:50] or 'album'
    extension = Path(filename).suffix.lower()
    return f'albums/{album_slug}-{instance.album_id}/{uuid4().hex}{extension}'


class AlbumGame(models.Model):
    """Un cromo del álbum: la portada de un juego de la saga."""

    album = models.ForeignKey(
        Album,
        on_delete=models.CASCADE,
        related_name='games',
        verbose_name='álbum',
    )
    title = models.CharField(max_length=200, verbose_name='título')
    release_year = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        verbose_name='año de lanzamiento',
    )
    cover = models.ImageField(
        upload_to=album_game_cover_upload_path,
        max_length=255,
        null=True,
        blank=True,
        verbose_name='portada',
    )
    accent_color = models.CharField(
        max_length=7,
        blank=True,
        default='',
        editable=False,
        verbose_name='color de acento',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['release_year', 'title']
        verbose_name = 'Cromo'
        verbose_name_plural = 'Cromos'
        constraints = [
            models.UniqueConstraint(
                fields=['album', 'title'],
                name='album_game_unique_title_per_album',
            ),
        ]

    def __str__(self):
        return f'{self.title} ({self.album.name})'

    def save(self, *args, **kwargs):
        storage = self._meta.get_field('cover').storage
        old_cover_name = None
        if self.pk:
            old_cover_name = (
                AlbumGame.objects.filter(pk=self.pk)
                .values_list('cover', flat=True)
                .first()
            )

        if self.cover and not self.cover.name.lower().endswith('.webp'):
            self.cover = convert_image_to_webp(self.cover, max_width=640)

        if self.cover:
            self.accent_color = extract_accent_color(self.cover)
        else:
            self.accent_color = ''

        super().save(*args, **kwargs)

        # La fila ya está guardada: ahora se puede borrar el archivo antiguo sin riesgo de
        # quedarse sin portada si el guardado hubiera fallado.
        new_cover_name = self.cover.name if self.cover else None
        if old_cover_name and old_cover_name != new_cover_name:
            try:
                storage.delete(old_cover_name)
            except Exception:
                logger.warning(
                    'No se pudo borrar la portada anterior: %s',
                    old_cover_name,
                    exc_info=True,
                )


@receiver(post_delete, sender=AlbumGame)
def delete_album_game_cover(sender, instance, **kwargs):
    """Borra del almacenamiento la portada cuando se elimina el cromo (también en cascada)."""
    if not instance.cover:
        return

    try:
        instance.cover.storage.delete(instance.cover.name)
    except Exception:
        logger.warning(
            'No se pudo borrar la portada del cromo: %s',
            instance.cover.name,
            exc_info=True,
        )
