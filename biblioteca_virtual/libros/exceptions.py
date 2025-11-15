"""
Excepciones personalizadas para la aplicación Biblioteca Virtual
"""


class LibroNotFoundError(Exception):
    """Excepción cuando un libro no se encuentra"""
    pass


class ArchivoInvalidoError(Exception):
    """Excepción cuando un archivo no es válido"""
    pass


class PermisoDenegadoError(Exception):
    """Excepción cuando el usuario no tiene permisos"""
    pass
