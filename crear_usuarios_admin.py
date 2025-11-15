#!/usr/bin/env python
"""
Script para crear usuarios de administración necesarios para la aplicación.
"""
import os
import sys
import django

# Configurar Django
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# Cambiar al directorio biblioteca_virtual si no estamos allí
if 'biblioteca_virtual' not in BASE_DIR or os.path.basename(BASE_DIR) != 'biblioteca_virtual':
    biblioteca_virtual_dir = os.path.join(BASE_DIR, 'biblioteca_virtual')
    if os.path.exists(biblioteca_virtual_dir):
        os.chdir(biblioteca_virtual_dir)
        sys.path.insert(0, os.getcwd())

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'biblioteca_virtual.settings')
django.setup()

from django.contrib.auth.models import User, Group

def crear_usuarios_administracion():
    """Crea los usuarios de prueba necesarios y los asigna a los grupos correspondientes."""
    
    # Obtener o crear los grupos
    try:
        admin_group = Group.objects.get(name='AdminBibliotecario')
        print("✓ Grupo 'AdminBibliotecario' encontrado")
    except Group.DoesNotExist:
        print("⚠ Grupo 'AdminBibliotecario' no encontrado. Ejecuta las migraciones primero.")
        print("   Comando: python manage.py migrate")
        return
    
    try:
        lector_group = Group.objects.get(name='Lector')
        print("✓ Grupo 'Lector' encontrado")
    except Group.DoesNotExist:
        print("⚠ Grupo 'Lector' no encontrado. Ejecuta las migraciones primero.")
        print("   Comando: python manage.py migrate")
        return
    
    # Crear usuario bibliotecario
    try:
        bibliotecario = User.objects.get(username='bibliotecario')
        print("✓ Usuario 'bibliotecario' ya existe")
    except User.DoesNotExist:
        bibliotecario = User.objects.create_user(
            username='bibliotecario',
            email='bibliotecario@biblioteca.com',
            password='password123'
        )
        print("✓ Usuario 'bibliotecario' creado")
    
    # Asignar al grupo AdminBibliotecario
    if admin_group not in bibliotecario.groups.all():
        bibliotecario.groups.add(admin_group)
        print("✓ Usuario 'bibliotecario' asignado al grupo 'AdminBibliotecario'")
    else:
        print("✓ Usuario 'bibliotecario' ya está en el grupo 'AdminBibliotecario'")
    
    # Crear usuario lector
    try:
        lector = User.objects.get(username='lector')
        print("✓ Usuario 'lector' ya existe")
    except User.DoesNotExist:
        lector = User.objects.create_user(
            username='lector',
            email='lector@biblioteca.com',
            password='password123'
        )
        print("✓ Usuario 'lector' creado")
    
    # Asignar al grupo Lector
    if lector_group not in lector.groups.all():
        lector.groups.add(lector_group)
        print("✓ Usuario 'lector' asignado al grupo 'Lector'")
    else:
        print("✓ Usuario 'lector' ya está en el grupo 'Lector'")
    
    print("\n" + "="*60)
    print("Usuarios de administración configurados correctamente")
    print("="*60)
    print("\nCredenciales:")
    print("  AdminBibliotecario: bibliotecario / password123")
    print("  Lector:             lector / password123")
    print("\n✓ Listo para usar!")

if __name__ == '__main__':
    crear_usuarios_administracion()

