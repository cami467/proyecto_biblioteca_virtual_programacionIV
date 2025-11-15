"""
Constantes para la aplicación Biblioteca Virtual
"""

# Tamaños máximos de archivos (en bytes)
MAX_FILE_SIZE_PDF = 50 * 1024 * 1024  # 50MB
MAX_FILE_SIZE_IMAGE = 5 * 1024 * 1024  # 5MB

# Extensiones permitidas
ALLOWED_PDF_EXTENSIONS = ['pdf']
ALLOWED_IMAGE_EXTENSIONS = ['jpg', 'jpeg', 'png', 'webp']

# Validaciones de campos
MIN_TITULO_LENGTH = 3
MIN_DESCRIPCION_LENGTH = 10
ISBN_LENGTH = 13
