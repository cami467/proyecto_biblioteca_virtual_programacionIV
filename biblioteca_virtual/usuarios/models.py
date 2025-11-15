from django.conf import settings
from django.db import models


class Perfil(models.Model):
    usuario = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='perfil',
    )
    biografia = models.TextField(blank=True)
    avatar = models.ImageField(upload_to='perfiles/', blank=True, null=True)
    apellido_paterno = models.CharField(max_length=100, blank=True, null=True, verbose_name='Apellido Paterno')
    apellido_materno = models.CharField(max_length=100, blank=True, null=True, verbose_name='Apellido Materno')
    domicilio = models.CharField(max_length=200, blank=True, null=True, verbose_name='Domicilio')
    telefono = models.CharField(max_length=20, blank=True, null=True, verbose_name='Teléfono')

    def __str__(self):
        return f'Perfil de {self.usuario.username}'
    
    @property
    def nombre_completo(self):
        """Retorna el nombre completo del usuario."""
        partes = []
        if self.usuario.first_name:
            partes.append(self.usuario.first_name)
        if self.apellido_paterno:
            partes.append(self.apellido_paterno)
        if self.apellido_materno:
            partes.append(self.apellido_materno)
        return ' '.join(partes) if partes else self.usuario.username











