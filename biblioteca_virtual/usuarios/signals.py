from django.apps import apps
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from django.db.models.signals import post_migrate, post_save
from django.dispatch import receiver

from .models import Perfil


User = get_user_model()


@receiver(post_save, sender=User)
def crear_perfil_usuario(sender, instance, created, **kwargs):
    if created:
        Perfil.objects.get_or_create(usuario=instance)


@receiver(post_migrate)
def configurar_grupos_permisos(sender, **kwargs):
    if sender.name not in {'libros', 'usuarios'}:
        return

    autor_model = apps.get_model('libros', 'Autor')
    libro_model = apps.get_model('libros', 'Libro')

    admin_group, _ = Group.objects.get_or_create(name='AdminBibliotecario')
    lector_group, _ = Group.objects.get_or_create(name='Lector')

    for model in [autor_model, libro_model]:
        content_type = ContentType.objects.get_for_model(model)
        perms = Permission.objects.filter(content_type=content_type)
        admin_group.permissions.add(*perms)

        view_perm = perms.filter(codename__startswith='view_')
        lector_group.permissions.add(*view_perm)

