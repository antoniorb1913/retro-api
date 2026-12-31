from django.db import models


class Album(models.Model):
    """Un álbum de cromos: representa una saga de videojuegos."""

    name = models.CharField(
        max_length=200,
        unique=True,
        verbose_name='nombre',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']
        verbose_name = 'Álbum'
        verbose_name_plural = 'Álbumes'

    def __str__(self):
        return self.name
