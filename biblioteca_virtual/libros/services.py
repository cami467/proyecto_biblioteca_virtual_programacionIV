"""
Servicios para la lógica de negocio de la aplicación Biblioteca Virtual
"""

from django.db.models import Avg, Count
from django.core.exceptions import ObjectDoesNotExist

from .models import Libro, Calificación
from .exceptions import LibroNotFoundError


class LibroService:
    """Servicio para operaciones relacionadas con libros"""
    
    @staticmethod
    def calcular_promedio_calificaciones(libro_id):
        """
        Calcula el promedio de calificaciones para un libro.
        
        Args:
            libro_id: ID del libro
            
        Returns:
            dict con promedio, total_votos y estadísticas
            
        Raises:
            LibroNotFoundError: Si el libro no existe
        """
        try:
            libro = Libro.objects.get(pk=libro_id)
        except ObjectDoesNotExist:
            raise LibroNotFoundError(f"El libro con ID {libro_id} no existe")
        
        calificaciones = libro.calificaciones.all()
        total_votos = calificaciones.count()
        promedio = calificaciones.aggregate(promedio=Avg('puntaje'))['promedio'] if total_votos > 0 else 0
        
        return {
            'promedio': round(promedio, 2) if promedio else 0,
            'total_votos': total_votos,
            'libro': libro
        }
    
    @staticmethod
    def obtener_recomendaciones_populares(limit=10):
        """
        Obtiene los libros mejor calificados.
        
        Args:
            limit: Número de libros a retornar
            
        Returns:
            QuerySet de libros ordenados por calificación
        """
        return Libro.objects.annotate(
            promedio_cal=Avg('calificaciones__puntaje'),
            num_calificaciones=Count('calificaciones')
        ).filter(
            num_calificaciones__gt=0
        ).order_by(
            '-promedio_cal', '-num_calificaciones'
        )[:limit]
    
    @staticmethod
    def obtener_libros_recientes(limit=10):
        """
        Obtiene los libros más recientes.
        
        Args:
            limit: Número de libros a retornar
            
        Returns:
            QuerySet de libros ordenados por fecha de emisión
        """
        return Libro.objects.select_related(
            'autor', 'usuario_subio'
        ).prefetch_related(
            'generos'
        ).order_by('-fecha_emision')[:limit]
    
    @staticmethod
    def buscar_libros(query, limit=20):
        """
        Busca libros por título, autor o ISBN.
        
        Args:
            query: Término de búsqueda
            limit: Número máximo de resultados
            
        Returns:
            QuerySet de libros que coinciden con la búsqueda
        """
        from django.db.models import Q
        
        return Libro.objects.select_related(
            'autor', 'usuario_subio'
        ).prefetch_related(
            'generos'
        ).filter(
            Q(titulo__icontains=query) |
            Q(autor__nombre__icontains=query) |
            Q(isbn__icontains=query)
        )[:limit]


class EstadisticasService:
    """Servicio para estadísticas de la biblioteca"""
    
    @staticmethod
    def obtener_estadisticas_generales():
        """
        Obtiene estadísticas generales de la biblioteca.
        
        Returns:
            dict con estadísticas
        """
        from .models import Autor, Genero, Calificación
        
        return {
            'total_libros': Libro.objects.count(),
            'total_autores': Autor.objects.count(),
            'total_generos': Genero.objects.count(),
            'total_calificaciones': Calificación.objects.count(),
            'promedio_calificaciones': Calificación.objects.aggregate(
                promedio=Avg('puntaje')
            )['promedio'] or 0,
        }
    
    @staticmethod
    def obtener_generos_populares(limit=5):
        """
        Obtiene los géneros más populares.
        
        Args:
            limit: Número de géneros a retornar
            
        Returns:
            QuerySet de géneros con conteo de libros
        """
        from .models import Genero
        
        return Genero.objects.annotate(
            num_libros=Count('libros')
        ).order_by('-num_libros')[:limit]
    
    @staticmethod
    def obtener_autores_populares(limit=5):
        """
        Obtiene los autores con más libros.
        
        Args:
            limit: Número de autores a retornar
            
        Returns:
            QuerySet de autores con conteo de libros
        """
        from .models import Autor
        
        return Autor.objects.annotate(
            num_libros=Count('libros')
        ).order_by('-num_libros')[:limit]
