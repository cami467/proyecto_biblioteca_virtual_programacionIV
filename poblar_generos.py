"""
Script para poblar los géneros literarios organizados por categorías.
Ejecutar con: python poblar_generos.py
"""

import os
import sys
import django

# Configurar Django
base_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.join(base_dir, 'biblioteca_virtual'))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'biblioteca_virtual.settings')
django.setup()

from libros.models import Genero

# Definir géneros por categoría según la imagen
GENEROS_POR_CATEGORIA = {
    'narrativos': [
        'Novela',
        'Cuento',
        'Microrrelato',
        'Fábula',
        'Mito',
        'Leyenda',
    ],
    'liricos': [
        'Crecimiento interior',
        'Autoconocimiento',
        'Inteligencia emocional',
        'Mindfulness y meditación',
        'Gestión del tiempo',
    ],
    'dramaticos': [
        'Tragedia',
        'Comedia',
        'Drama',
        'Monólogo',
        'Teatro musical',
    ],
    'didacticos': [
        'Educación financiera',
        'Mentalidad de abundancia',
        'Finanzas personales',
        'Libertad económica',
    ],
}

def poblar_generos():
    """Crea los géneros literarios si no existen y elimina los que no deberían estar."""
    total_creados = 0
    total_existentes = 0
    total_eliminados = 0
    
    print("📚 Poblando géneros literarios...\n")
    
    for categoria_key, generos_list in GENEROS_POR_CATEGORIA.items():
        categoria_label = dict(Genero.CATEGORIAS)[categoria_key]
        print(f"📖 {categoria_label}:")
        
        # Obtener todos los géneros de esta categoría que existen en la BD
        generos_existentes = Genero.objects.filter(categoria=categoria_key)
        nombres_permitidos = set(generos_list)
        
        # Eliminar géneros que están en esta categoría pero no deberían estar
        for genero_existente in generos_existentes:
            if genero_existente.nombre not in nombres_permitidos:
                print(f"   🗑️  Eliminando: {genero_existente.nombre} (no está en la lista permitida)")
                genero_existente.delete()
                total_eliminados += 1
        
        # Crear o actualizar géneros permitidos
        for genero_nombre in generos_list:
            genero, created = Genero.objects.get_or_create(
                nombre=genero_nombre,
                defaults={'categoria': categoria_key}
            )
            
            if created:
                print(f"   ✅ Creado: {genero_nombre}")
                total_creados += 1
            else:
                # Actualizar categoría si ya existía pero estaba en otra categoría
                if genero.categoria != categoria_key:
                    genero.categoria = categoria_key
                    genero.save()
                    print(f"   🔄 Actualizado: {genero_nombre} → {categoria_label}")
                else:
                    print(f"   ⏭️  Ya existe: {genero_nombre}")
                    total_existentes += 1
        
        print()
    
    print(f"\n✨ Resumen:")
    print(f"   📝 Géneros creados: {total_creados}")
    print(f"   📋 Géneros existentes: {total_existentes}")
    print(f"   🗑️  Géneros eliminados: {total_eliminados}")
    print(f"   📊 Total: {total_creados + total_existentes}")
    print("\n✅ Proceso completado!")

if __name__ == '__main__':
    poblar_generos()

