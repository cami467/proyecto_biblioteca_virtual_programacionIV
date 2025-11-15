"""
Script para generar la estructura completa del proyecto Biblioteca Virtual
"""

import os
from pathlib import Path

def generar_estructura(directorio_base, nivel=0, archivo_salida=None, excluir_dirs=None):
    """
    Genera la estructura del proyecto en formato de árbol
    """
    if excluir_dirs is None:
        excluir_dirs = {'__pycache__', '.git', 'node_modules', 'env', 'env311', '.venv', 'venv', 
                       'htmlcov', '.pytest_cache', '.mypy_cache', '*.pyc', '.DS_Store'}
    
    indent = "│   " * nivel
    if nivel == 0:
        prefix = ""
    else:
        prefix = "├── "
    
    # Obtener todos los elementos ordenados
    try:
        items = sorted(os.listdir(directorio_base))
    except PermissionError:
        return
    
    # Separar directorios y archivos
    directorios = []
    archivos = []
    
    for item in items:
        ruta_completa = os.path.join(directorio_base, item)
        if os.path.isdir(ruta_completa):
            # Excluir directorios no deseados
            if item not in excluir_dirs and not item.startswith('.'):
                directorios.append(item)
        else:
            archivos.append(item)
    
    # Ordenar
    directorios.sort()
    archivos.sort()
    
    # Escribir archivos primero
    for i, archivo in enumerate(archivos):
        is_last = (i == len(archivos) - 1) and len(directorios) == 0
        current_prefix = "└── " if is_last else "├── "
        linea = f"{indent}{current_prefix if nivel > 0 else ''}{archivo}"
        print(linea)
        if archivo_salida:
            archivo_salida.write(linea + "\n")
    
    # Luego directorios
    for i, directorio in enumerate(directorios):
        is_last = i == len(directorios) - 1
        current_prefix = "└── " if is_last else "├── "
        linea = f"{indent}{current_prefix if nivel > 0 else ''}{directorio}/"
        print(linea)
        if archivo_salida:
            archivo_salida.write(linea + "\n")
        
        # Recursión para subdirectorios
        nuevo_nivel = nivel + 1
        nuevo_indent = "│   " * nuevo_nivel
        if is_last:
            nuevo_indent = "    " * nuevo_nivel
        
        ruta_completa = os.path.join(directorio_base, directorio)
        generar_estructura(ruta_completa, nuevo_nivel, archivo_salida, excluir_dirs)

if __name__ == "__main__":
    # Directorio base del proyecto
    base_dir = Path("biblioteca_virtual")
    
    print("=" * 80)
    print("ESTRUCTURA COMPLETA DEL PROYECTO - BIBLIOTECA VIRTUAL")
    print("=" * 80)
    print()
    
    # Generar estructura y guardar en archivo
    with open("ESTRUCTURA_PROYECTO.txt", "w", encoding="utf-8") as f:
        f.write("=" * 80 + "\n")
        f.write("ESTRUCTURA COMPLETA DEL PROYECTO - BIBLIOTECA VIRTUAL\n")
        f.write("=" * 80 + "\n\n")
        f.write(f"Directorio base: {base_dir.absolute()}\n\n")
        
        if base_dir.exists():
            generar_estructura(base_dir, nivel=0, archivo_salida=f)
        else:
            print(f"Error: El directorio {base_dir} no existe")
            f.write(f"Error: El directorio {base_dir} no existe\n")
    
    print()
    print("=" * 80)
    print("✅ Estructura guardada en: ESTRUCTURA_PROYECTO.txt")
    print("=" * 80)
