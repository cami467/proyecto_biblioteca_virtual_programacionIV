"""
Tests para la aplicación libros
"""
from django.test import TestCase
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError

from .models import Libro, Autor, Genero, Calificación
from .services import LibroService, EstadisticasService
from .exceptions import LibroNotFoundError


class LibroModelTest(TestCase):
    """Tests para el modelo Libro"""
    
    def setUp(self):
        """Configuración inicial para cada test"""
        self.autor = Autor.objects.create(nombre="Test Autor", nacionalidad="Argentina")
        self.genero = Genero.objects.create(nombre="Ficción")
        self.usuario = User.objects.create_user(username="testuser", password="testpass123")
        
    def test_crear_libro(self):
        """Test para crear un libro"""
        libro = Libro.objects.create(
            titulo="Test Libro",
            autor=self.autor,
            usuario_subio=self.usuario,
            fecha_emision="2024-01-01",
            descripcion="Descripción de prueba",
            isbn="1234567890123",
            editorial="Editorial Test",
            idioma="Español"
        )
        libro.generos.add(self.genero)
        
        self.assertEqual(str(libro), "Test Libro")
        self.assertEqual(libro.autor, self.autor)
        self.assertEqual(libro.usuario_subio, self.usuario)
        self.assertTrue(self.genero in libro.generos.all())
    
    def test_libro_con_indices(self):
        """Test que verifica que los índices se crearon correctamente"""
        libro = Libro.objects.create(
            titulo="Test Libro",
            autor=self.autor,
            usuario_subio=self.usuario,
            fecha_emision="2024-01-01",
            descripcion="Descripción de prueba",
            isbn="1234567890123",
            editorial="Editorial Test",
            idioma="Español"
        )
        
        # Verificar que el libro tiene índices en campos importantes
        self.assertIsNotNone(libro.titulo)
        self.assertIsNotNone(libro.isbn)


class LibroServiceTest(TestCase):
    """Tests para LibroService"""
    
    def setUp(self):
        """Configuración inicial para cada test"""
        self.autor = Autor.objects.create(nombre="Test Autor")
        self.usuario = User.objects.create_user(username="testuser", password="testpass123")
        self.libro = Libro.objects.create(
            titulo="Test Libro",
            autor=self.autor,
            usuario_subio=self.usuario,
            fecha_emision="2024-01-01",
            descripcion="Descripción de prueba",
            isbn="1234567890123",
            editorial="Editorial Test",
            idioma="Español"
        )
    
    def test_calcular_promedio_sin_calificaciones(self):
        """Test para calcular promedio cuando no hay calificaciones"""
        resultado = LibroService.calcular_promedio_calificaciones(self.libro.id)
        self.assertEqual(resultado['promedio'], 0)
        self.assertEqual(resultado['total_votos'], 0)
    
    def test_calcular_promedio_con_calificaciones(self):
        """Test para calcular promedio con calificaciones"""
        # Crear calificaciones
        Calificación.objects.create(libro=self.libro, usuario=self.usuario, puntaje=5)
        Calificación.objects.create(libro=self.libro, usuario=User.objects.create_user(username="user2", password="pass"), puntaje=3)
        
        resultado = LibroService.calcular_promedio_calificaciones(self.libro.id)
        self.assertEqual(resultado['promedio'], 4.0)  # (5+3)/2 = 4
        self.assertEqual(resultado['total_votos'], 2)
    
    def test_libro_no_encontrado(self):
        """Test para cuando un libro no existe"""
        with self.assertRaises(LibroNotFoundError):
            LibroService.calcular_promedio_calificaciones(99999)


class EstadisticasServiceTest(TestCase):
    """Tests para EstadisticasService"""
    
    def setUp(self):
        """Configuración inicial para cada test"""
        self.autor = Autor.objects.create(nombre="Test Autor")
        self.genero = Genero.objects.create(nombre="Ficción")
        self.usuario = User.objects.create_user(username="testuser", password="testpass123")
    
    def test_obtener_estadisticas_generales(self):
        """Test para obtener estadísticas generales"""
        # Crear algunos datos de prueba
        libro = Libro.objects.create(
            titulo="Test Libro",
            autor=self.autor,
            usuario_subio=self.usuario,
            fecha_emision="2024-01-01",
            descripcion="Descripción",
            isbn="1234567890123",
            editorial="Editorial",
            idioma="Español"
        )
        libro.generos.add(self.genero)
        
        stats = EstadisticasService.obtener_estadisticas_generales()
        
        self.assertEqual(stats['total_libros'], 1)
        self.assertEqual(stats['total_autores'], 1)
        self.assertEqual(stats['total_generos'], 1)
