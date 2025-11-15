import base64
import csv
import io
import json
import os
import operator
import unicodedata
import re
from functools import reduce

import matplotlib.pyplot as plt
import pandas as pd
from django.conf import settings
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.models import User
from django.db.models import Avg, Count, Q
from django.http import HttpResponse, JsonResponse, FileResponse
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from django.views.generic import CreateView, DeleteView, DetailView, ListView, TemplateView, UpdateView
from rest_framework import permissions, serializers, status, viewsets
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.exceptions import ValidationError
from rest_framework.parsers import FormParser, MultiPartParser, JSONParser
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination


from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import (
    OpenApiParameter,
    OpenApiResponse,
    extend_schema,
    extend_schema_view,
)

from .forms import AutorForm, CrearUsuarioForm, DevolucionForm, EditarUsuarioForm, LibroForm, PrestamoForm, RecomendacionForm, ReporteForm
from .models import Autor, Calificación, Descarga, Etiqueta, Genero, Libro, Prestamo, Recomendacion, Reseña, VotoRecomendacion
from .serializers import (
    AnalisisResponseSerializer,
    AutorJsonRequestSerializer,
    AutorReadSerializer,
    AutorWriteSerializer,
    CalificacionSerializer,
    GeneroSerializer,
    ISBNValidoSerializer,
    LibroArchivoSerializer,
    LibroAutorAsignacionSerializer,
    LibroEstadisticasSerializer,
    LibroGeneroAsignacionSerializer,
    LibroSerializer,
    PromedioResponseSerializer,
    RegistroResponseSerializer,
    RegistroSerializer,
    ResenaSerializer,
)
AUTOR_MULTIPART_SCHEMA = {
    'type': 'object',
    'properties': {
        'nombre': {'type': 'string'},
        'nacionalidad': {'type': 'string'},
        'biografia': {'type': 'string'},
        'foto': {'type': 'string', 'format': 'binary'},
    },
    'required': ['nombre'],
}

AUTOR_JSON_SCHEMA = AutorJsonRequestSerializer


class LibroPagination(PageNumberPagination):
    page_size = 10  # 10 libros por página
    page_size_query_param = 'page_size'
    max_page_size = 100


class BibliotecarioContextMixin:
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        context['es_bibliotecario'] = bool(
            user.is_authenticated and user.groups.filter(name='AdminBibliotecario').exists()
        )
        return context


@extend_schema_view(
    create=extend_schema(
        request={
            'multipart/form-data': AUTOR_MULTIPART_SCHEMA,
            'application/json': AUTOR_JSON_SCHEMA,
        },
        responses=AutorReadSerializer,
    ),
    update=extend_schema(
        request={
            'multipart/form-data': AUTOR_MULTIPART_SCHEMA,
            'application/json': AUTOR_JSON_SCHEMA,
        },
        responses=AutorReadSerializer,
    ),
    partial_update=extend_schema(
        request={
            'multipart/form-data': AUTOR_MULTIPART_SCHEMA,
            'application/json': AUTOR_JSON_SCHEMA,
        },
        responses=AutorReadSerializer,
    ),
)
class AutorViewSet(viewsets.ModelViewSet):
    queryset = Autor.objects.all().order_by('id')
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return AutorWriteSerializer
        return AutorReadSerializer


class GeneroViewSet(viewsets.ModelViewSet):
    queryset = Genero.objects.all()
    serializer_class = GeneroSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]


class LibroViewSet(viewsets.ModelViewSet):
    queryset = Libro.objects.select_related('autor', 'usuario_subio').prefetch_related('generos', 'calificaciones')
    serializer_class = LibroSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    pagination_class = LibroPagination

    def get_queryset(self):
        queryset = super().get_queryset()
        titulo = self.request.query_params.get('titulo') or self.request.query_params.get('q')
        autor_id = self.request.query_params.get('autor_id')
        genero_id = self.request.query_params.get('genero_id')

        if titulo:
            queryset = queryset.filter(titulo__icontains=titulo)
        if autor_id:
            queryset = queryset.filter(autor_id=autor_id)
        if genero_id:
            queryset = queryset.filter(generos__id=genero_id)
        return queryset.distinct()

    def perform_create(self, serializer):
        serializer.save()

    @extend_schema(
        request=LibroGeneroAsignacionSerializer,
        responses={200: LibroSerializer},
    )
    @action(detail=True, methods=['post'], url_path='generos')
    def asignar_generos(self, request, pk=None):
        libro = self.get_object()
        serializer = LibroGeneroAsignacionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        generos = serializer.validated_data['generos_id']
        libro.generos.set(generos)
        libro.refresh_from_db()
        return Response(self.get_serializer(libro).data)

    @extend_schema(
        request=LibroAutorAsignacionSerializer,
        responses={200: LibroSerializer},
    )
    @action(detail=True, methods=['patch'], url_path='autor')
    def asignar_autor(self, request, pk=None):
        libro = self.get_object()
        serializer = LibroAutorAsignacionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        libro.autor = serializer.validated_data['autor_id']
        libro.save(update_fields=['autor'])
        return Response(self.get_serializer(libro).data)

    @extend_schema(
        request=LibroArchivoSerializer,
        responses={200: LibroSerializer},
    )
    @action(
        detail=True,
        methods=['post'],
        url_path='pdf',
        parser_classes=[MultiPartParser, FormParser],
    )
    def subir_pdf(self, request, pk=None):
        libro = self.get_object()
        serializer = LibroArchivoSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        libro.pdf_url = serializer.validated_data['archivo']
        libro.save(update_fields=['pdf_url'])
        return Response(self.get_serializer(libro).data)

    @extend_schema(
        request=LibroArchivoSerializer,
        responses={200: LibroSerializer},
    )
    @action(
        detail=True,
        methods=['post'],
        url_path='imagen_portada',
        parser_classes=[MultiPartParser, FormParser],
    )
    def subir_imagen(self, request, pk=None):
        libro = self.get_object()
        serializer = LibroArchivoSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        libro.imagen_portada = serializer.validated_data['archivo']
        libro.save(update_fields=['imagen_portada'])
        return Response(self.get_serializer(libro).data)

    @extend_schema(
        parameters=[
            OpenApiParameter(
                name='isbn',
                type=OpenApiTypes.STR,
                location=OpenApiParameter.QUERY,
                description='ISBN a validar',
                required=True,
            )
        ],
        responses={200: ISBNValidoSerializer},
    )
    @action(detail=False, methods=['get'], url_path='validar-isbn')
    def validar_isbn(self, request):
        isbn = request.query_params.get('isbn')
        if not isbn:
            raise ValidationError({'isbn': 'Debes proporcionar un ISBN para validar.'})
        disponible = not Libro.objects.filter(isbn=isbn).exists()
        datos = ISBNValidoSerializer({'isbn': isbn, 'disponible': disponible})
        return Response(datos.data)

    @extend_schema(
        responses={200: LibroEstadisticasSerializer},
    )
    @action(detail=False, methods=['get'], url_path='estadisticas')
    def estadisticas(self, request):
        queryset = self.filter_queryset(self.get_queryset())
        total = queryset.count()
        generos_totales = Genero.objects.filter(libros__in=queryset).annotate(total=Count('libros', distinct=True))
        por_genero = {genero.nombre: genero.total for genero in generos_totales}
        promedio = queryset.aggregate(promedio=Avg('calificaciones__puntaje'))['promedio']

        serializer = LibroEstadisticasSerializer({
            'total': total,
            'por_genero': por_genero,
            'promedio_calificaciones': promedio,
        })
        return Response(serializer.data)

    @extend_schema(
        responses={200: OpenApiResponse(description='Archivo CSV con el listado de libros')},
    )
    @action(detail=False, methods=['get'], url_path='export')
    def exportar(self, request):
        formato = request.query_params.get('formato', 'csv')
        if formato != 'csv':
            raise ValidationError({'formato': 'Actualmente solo se soporta la exportación en CSV.'})

        queryset = self.filter_queryset(self.get_queryset())

        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="libros.csv"'
        writer = csv.writer(response)
        writer.writerow(["ID", "Título", "Autor", "ISBN", "Editorial", "Idioma", "Géneros"])
        for libro in queryset:
            generos = ', '.join(libro.generos.values_list('nombre', flat=True))
            writer.writerow([
                libro.id,
                libro.titulo,
                libro.autor.nombre if libro.autor else '',
                libro.isbn,
                libro.editorial,
                libro.idioma,
                generos,
            ])
        return response

    @extend_schema(methods=['GET'], responses=CalificacionSerializer(many=True))
    @extend_schema(methods=['POST'], request=CalificacionSerializer, responses={201: CalificacionSerializer})
    @action(detail=True, methods=['get', 'post'], url_path='calificaciones')
    def calificaciones(self, request, pk=None):
        libro = self.get_object()
        if request.method == 'GET':
            calificaciones = libro.calificaciones.select_related('usuario').all()
            serializer = CalificacionSerializer(calificaciones, many=True, context={'request': request})
            return Response(serializer.data)

        if not request.user.is_authenticated:
            return Response({'detail': 'Autenticación requerida.'}, status=status.HTTP_401_UNAUTHORIZED)

        serializer = CalificacionSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        serializer.save(libro=libro, usuario=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @extend_schema(responses={200: PromedioResponseSerializer})
    @action(detail=True, methods=['get'], url_path='promedio')
    def promedio(self, request, pk=None):
        libro = self.get_object()
        promedio = libro.calificaciones.aggregate(promedio=Avg('puntaje'))['promedio']
        serializer = PromedioResponseSerializer({'libro': libro.id, 'promedio': promedio})
        return Response(serializer.data)


class CalificacionViewSet(viewsets.ModelViewSet):
    queryset = Calificación.objects.select_related('libro', 'usuario')
    serializer_class = CalificacionSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def perform_create(self, serializer):
        serializer.save(usuario=self.request.user)


class ResenaViewSet(viewsets.ModelViewSet):
    queryset = Reseña.objects.all()
    serializer_class = ResenaSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]


class EsBibliotecarioMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        return self.request.user.groups.filter(name='AdminBibliotecario').exists()

    def handle_no_permission(self):
        if self.request.user.is_authenticated:
            return redirect('usuarios:acceso_denegado')
        return super().handle_no_permission()


class DashboardView(BibliotecarioContextMixin, TemplateView):
    template_name = 'libros/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Estadísticas generales
        context['total_libros'] = Libro.objects.count()
        context['total_autores'] = Autor.objects.count()
        context['total_generos'] = Genero.objects.count()
        context['total_calificaciones'] = Calificación.objects.count()
        
        # Top 5 géneros por cantidad de libros
        generos_count = Genero.objects.annotate(
            num_libros=Count('libros')
        ).order_by('-num_libros')[:5]
        context['generos_populares'] = generos_count
        
        # Top 5 autores por cantidad de libros
        autores_count = Autor.objects.annotate(
            num_libros=Count('libros')
        ).order_by('-num_libros')[:5]
        context['autores_populares'] = autores_count
        
        # Promedio de calificaciones
        context['promedio_calificaciones'] = Calificación.objects.aggregate(
            promedio=Avg('puntaje')
        )['promedio'] or 0
        
        # Libros mejor calificados
        libros_calificados = Libro.objects.annotate(
            promedio_cal=Avg('calificaciones__puntaje'),
            num_calificaciones=Count('calificaciones')
        ).filter(num_calificaciones__gt=0).order_by('-promedio_cal', '-num_calificaciones')[:5]
        context['libros_mejor_calificados'] = libros_calificados
        
        # Rutas a gráficos de análisis (si existen)
        # Los gráficos están en el directorio media
        grafico_promedios_path = os.path.join(settings.MEDIA_ROOT, 'grafico_promedios_por_genero.png')
        grafico_distribucion_path = os.path.join(settings.MEDIA_ROOT, 'grafico_distribucion_puntajes.png')
        grafico_recomendados_path = os.path.join(settings.MEDIA_ROOT, 'grafico_libros_recomendados.png')
        
        # Usar rutas URL relativas si los archivos existen
        if os.path.exists(grafico_promedios_path):
            context['grafico_promedios'] = settings.MEDIA_URL + 'grafico_promedios_por_genero.png'
        else:
            context['grafico_promedios'] = None
            
        if os.path.exists(grafico_distribucion_path):
            context['grafico_distribucion'] = settings.MEDIA_URL + 'grafico_distribucion_puntajes.png'
        else:
            context['grafico_distribucion'] = None
            
        if os.path.exists(grafico_recomendados_path):
            context['grafico_recomendados'] = settings.MEDIA_URL + 'grafico_libros_recomendados.png'
        else:
            context['grafico_recomendados'] = None
        
        return context


@csrf_exempt
def obtener_libros_mejor_calificados(request):
    """Endpoint JSON para obtener los libros mejor calificados con paginación."""
    from django.core.paginator import Paginator
    
    libros_calificados = Libro.objects.annotate(
        promedio_cal=Avg('calificaciones__puntaje'),
        num_calificaciones=Count('calificaciones')
    ).filter(num_calificaciones__gt=0).order_by('-promedio_cal', '-num_calificaciones')
    
    # Paginación: 5 libros por página
    paginator = Paginator(libros_calificados, 5)
    page_number = request.GET.get('page', 1)
    
    try:
        page_obj = paginator.page(page_number)
    except:
        page_obj = paginator.page(1)
    
    libros_data = [
        {
            'titulo': libro.titulo,
            'promedio': round(float(libro.promedio_cal), 1),
            'num_calificaciones': libro.num_calificaciones
        }
        for libro in page_obj
    ]
    
    return JsonResponse({
        'libros': libros_data,
        'has_previous': page_obj.has_previous(),
        'has_next': page_obj.has_next(),
        'current_page': page_obj.number,
        'num_pages': paginator.num_pages,
        'total_count': paginator.count
    })


class ListaLibrosView(BibliotecarioContextMixin, ListView):
    model = Libro
    template_name = 'libros/lista_libros.html'
    context_object_name = 'libros'
    paginate_by = 10  # 10 libros por página

    def _remove_accents(self, text):
        """Elimina acentos de un texto para búsqueda sin acentos"""
        if not text:
            return text
        try:
            # Normalizar a NFD (decompose) y remover diacríticos
            nfd = unicodedata.normalize('NFD', str(text))
            # Remover caracteres de combinación (diacríticos)
            return ''.join(char for char in nfd if unicodedata.category(char) != 'Mn')
        except:
            return text
    
    def _generate_accented_variants(self, text):
        """Genera variantes comunes con acentos para una palabra sin acentos"""
        if not text:
            return []
        
        # Mapeo de vocales sin acento a variantes con acento
        replacements = {
            'a': ['á', 'à', 'ä', 'â'],
            'e': ['é', 'è', 'ë', 'ê'],
            'i': ['í', 'ì', 'ï', 'î'],
            'o': ['ó', 'ò', 'ö', 'ô'],
            'u': ['ú', 'ù', 'ü', 'û'],
        }
        
        variants = []
        text_lower = text.lower()
        
        # Generar variantes reemplazando la primera vocal sin acento por cada variante con acento
        for i, char in enumerate(text_lower):
            if char in replacements:
                for accented in replacements[char]:
                    variant = text_lower[:i] + accented + text_lower[i+1:]
                    variants.append(variant)
                    # También con mayúscula inicial
                    if i == 0:
                        variants.append(variant.capitalize())
        
        return variants[:10]  # Limitar a 10 variantes para no sobrecargar
    
    def get_queryset(self):
        queryset = Libro.objects.select_related('autor').prefetch_related('generos').all()
        
        # Obtener el término de búsqueda
        query = self.request.GET.get('q', '').strip()
        # Obtener filtro por letra inicial
        letra = self.request.GET.get('letra', '').strip()
        
        # IMPORTANTE: Aplicar filtro por letra inicial PRIMERO
        # Filtro por letra inicial (insensible a mayúsculas/minúsculas)
        if letra and len(letra) == 1:
            # Normalizar la letra (convertir a mayúscula)
            letra_normalizada = letra.upper().strip()
            # Filtrar libros que empiecen con esta letra (case-insensitive)
            # istartswith ya es insensible a mayúsculas/minúsculas
            queryset = queryset.filter(titulo__istartswith=letra_normalizada)
        
        # Búsqueda por palabras clave en el título (y otros campos) - sin acentos
        # Esta búsqueda se aplica SOBRE el resultado del filtro de letra
        if query:
            # Dividir la búsqueda en palabras clave
            palabras = query.split()
            if palabras:
                # Lista para acumular las condiciones de cada palabra
                condiciones_palabras = []
                
                # Para cada palabra, buscar con y sin acentos
                for palabra in palabras:
                    palabra_limpia = palabra.strip()
                    if not palabra_limpia:
                        continue
                    
                    # Remover acentos de la palabra de búsqueda para obtener variantes
                    palabra_sin_acento = self._remove_accents(palabra_limpia)
                    
                    # Crear condición para esta palabra (debe aparecer en algún campo)
                    # Buscamos tanto la palabra original como sin acentos
                    # Esto permite encontrar "Cómo" buscando "como" y viceversa
                    palabra_q = Q()
                    
                    # Estrategia: buscar siempre la palabra original Y sin acentos
                    # Esto permite encontrar "Cómo" buscando "como" y viceversa
                    
                    # 1. Buscar la palabra original (como la escribió el usuario)
                    palabra_q |= (
                        Q(titulo__icontains=palabra_limpia) |
                        Q(autor__nombre__icontains=palabra_limpia) |
                        Q(generos__nombre__icontains=palabra_limpia) |
                        Q(isbn__icontains=palabra_limpia)
                    )
                    
                    # 2. Si la palabra sin acentos es diferente, también buscarla
                    # Esto encuentra "cómo" cuando se busca "como"
                    if palabra_sin_acento and palabra_sin_acento != palabra_limpia:
                        palabra_q |= (
                            Q(titulo__icontains=palabra_sin_acento) |
                            Q(autor__nombre__icontains=palabra_sin_acento) |
                            Q(generos__nombre__icontains=palabra_sin_acento)
                        )
                    
                    # 3. Si la palabra NO tiene acentos, generar y buscar variantes con acentos
                    # Esto encuentra "Cómo" cuando se busca "como"
                    if palabra_sin_acento.lower() == palabra_limpia.lower():
                        variantes = self._generate_accented_variants(palabra_limpia)
                        for variante in variantes:
                            if variante:  # Solo si la variante no está vacía
                                palabra_q |= (
                                    Q(titulo__icontains=variante) |
                                    Q(autor__nombre__icontains=variante) |
                                    Q(generos__nombre__icontains=variante)
                                )
                    
                    # Agregar esta condición a la lista (cada palabra debe aparecer)
                    condiciones_palabras.append(palabra_q)
                
                # Combinar todas las condiciones: todas las palabras deben aparecer (AND)
                if condiciones_palabras:
                    q_final = reduce(operator.and_, condiciones_palabras)
                    queryset = queryset.filter(q_final).distinct()
            
            # Guardar búsqueda en sesión (historial de búsquedas)
            if 'busquedas_recientes' not in self.request.session:
                self.request.session['busquedas_recientes'] = []
            
            busquedas = self.request.session['busquedas_recientes']
            # Agregar si no está ya en la lista y si no está vacía
            if query and query not in busquedas:
                busquedas.insert(0, query)
                # Mantener solo las últimas 10 búsquedas
                busquedas = busquedas[:10]
                self.request.session['busquedas_recientes'] = busquedas
                self.request.session.modified = True
        
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Add flag to check if PDF file exists
        for libro in context['libros']:
            if libro.pdf_url:
                pdf_path = os.path.join(settings.MEDIA_ROOT, str(libro.pdf_url))
                libro.pdf_exists = os.path.exists(pdf_path)
            else:
                libro.pdf_exists = False
        
        # Preservar el término de búsqueda
        context['query'] = self.request.GET.get('q', '')
        context['letra'] = self.request.GET.get('letra', '')
        
        # Obtener búsquedas recientes de la sesión
        context['busquedas_recientes'] = self.request.session.get('busquedas_recientes', [])
        
        # Generar lista de letras del alfabeto
        context['alfabeto'] = [chr(i) for i in range(65, 91)]  # A-Z
        
        return context


class DetalleLibroView(BibliotecarioContextMixin, DetailView):
    model = Libro
    template_name = 'libros/detalle_libro.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        libro = context['libro']
        # Check if PDF file exists
        if libro.pdf_url:
            pdf_path = os.path.join(settings.MEDIA_ROOT, str(libro.pdf_url))
            libro.pdf_exists = os.path.exists(pdf_path)
        else:
            libro.pdf_exists = False
        
        # Calculate rating stats
        calificaciones = libro.calificaciones.all()
        total_votos = calificaciones.count()
        promedio = calificaciones.aggregate(promedio=Avg('puntaje'))['promedio'] if total_votos > 0 else 0
        
        # Get user's rating if authenticated
        calificacion_usuario = None
        if self.request.user.is_authenticated:
            try:
                calificacion_usuario = calificaciones.get(usuario=self.request.user)
            except Calificación.DoesNotExist:
                pass
        
        context['total_votos'] = total_votos
        context['promedio_calificacion'] = round(promedio, 2) if promedio else 0
        context['calificacion_usuario'] = calificacion_usuario
        
        # Obtener recomendaciones de la comunidad para este libro
        recomendaciones_libro = Recomendacion.objects.filter(libro=libro).select_related('usuario').prefetch_related('etiquetas').order_by('-votos_positivos', '-fecha')[:5]
        context['recomendaciones_libro'] = recomendaciones_libro
        
        # Obtener votos del usuario actual para las recomendaciones
        if self.request.user.is_authenticated:
            context['mis_votos_libro'] = {
                str(v['recomendacion_id']): v['positivo']
                for v in VotoRecomendacion.objects.filter(
                    recomendacion__libro=libro, usuario=self.request.user
                ).values('recomendacion_id', 'positivo')
            }
            context['mis_votos_libro_json'] = json.dumps(context['mis_votos_libro'])
        else:
            context['mis_votos_libro'] = {}
            context['mis_votos_libro_json'] = '{}'
        
        return context


@csrf_exempt
def guardar_calificacion(request, libro_id):
    """Endpoint para guardar o actualizar una calificación."""
    import logging
    logger = logging.getLogger(__name__)
    
    logger.info(f"guardar_calificacion called: method={request.method}, libro_id={libro_id}, user={request.user}")
    logger.info(f"POST data: {request.POST}")
    
    # Check authentication
    if not request.user.is_authenticated:
        logger.warning("User not authenticated")
        return JsonResponse({'error': 'Autenticación requerida'}, status=401)
    
    # Only accept POST
    if request.method != 'POST':
        return JsonResponse({'error': 'Método no permitido'}, status=405)
    
    try:
        libro = Libro.objects.get(pk=libro_id)
        logger.info(f"Libro found: {libro}")
    except Libro.DoesNotExist:
        logger.error(f"Libro {libro_id} not found")
        return JsonResponse({'error': 'Libro no encontrado'}, status=404)
    
    try:
        puntaje = int(request.POST.get('puntaje'))
        logger.info(f"Puntaje: {puntaje}")
        if not (0 <= puntaje <= 5):
            return JsonResponse({'error': 'Puntaje debe estar entre 0 y 5'}, status=400)
    except (ValueError, TypeError) as e:
        logger.error(f"Error parsing puntaje: {e}")
        return JsonResponse({'error': 'Puntaje inválido'}, status=400)
    
    try:
        # Si el puntaje es 0, eliminar la calificación
        if puntaje == 0:
            Calificación.objects.filter(libro=libro, usuario=request.user).delete()
            logger.info("Calificación eliminada")
        else:
            # Get or create calificación
            calificacion, created = Calificación.objects.get_or_create(
                libro=libro,
                usuario=request.user,
                defaults={'puntaje': puntaje}
            )
            
            # Update if already exists
            if not created:
                calificacion.puntaje = puntaje
                calificacion.save()
                logger.info(f"Calificación actualizada: {calificacion.puntaje}")
        
        # Calculate new stats
        total_votos = libro.calificaciones.count()
        promedio = libro.calificaciones.aggregate(promedio=Avg('puntaje'))['promedio']
        
        return JsonResponse({
            'success': True,
            'calificacion': puntaje,
            'total_votos': total_votos,
            'promedio': round(promedio, 2) if promedio else 0
        })
    except Exception as e:
        logger.error(f"Exception in guardar_calificacion: {e}")
        return JsonResponse({'error': str(e)}, status=500)


@csrf_exempt
def registrar_descarga(request, libro_id):
    """Endpoint para registrar una descarga."""
    # Check authentication
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Autenticación requerida'}, status=401)
    
    # Only accept POST
    if request.method != 'POST':
        return JsonResponse({'error': 'Método no permitido'}, status=405)
    
    try:
        libro = Libro.objects.get(pk=libro_id)
    except Libro.DoesNotExist:
        return JsonResponse({'error': 'Libro no encontrado'}, status=404)
    
    try:
        # Create download record
        descarga = Descarga.objects.create(
            libro=libro,
            usuario=request.user
        )
        return JsonResponse({'success': True, 'descarga_id': descarga.id})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


def descargar_libro(request, libro_id):
    """Endpoint para descargar un libro PDF."""
    try:
        libro = Libro.objects.get(pk=libro_id)
    except Libro.DoesNotExist:
        return JsonResponse({'error': 'Libro no encontrado'}, status=404)
    
    # Verificar que el archivo existe
    if not libro.pdf_url:
        return JsonResponse({'error': 'Archivo no disponible'}, status=404)
    
    pdf_path = os.path.join(settings.MEDIA_ROOT, str(libro.pdf_url))
    if not os.path.exists(pdf_path):
        return JsonResponse({'error': 'Archivo no encontrado en el servidor'}, status=404)
    
    # Registrar la descarga si el usuario está autenticado
    if request.user.is_authenticated:
        Descarga.objects.create(libro=libro, usuario=request.user)
    
    # Enviar el archivo como descarga
    response = FileResponse(open(pdf_path, 'rb'), content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="{libro.get_filename()}"'
    return response


class CrearLibroView(EsBibliotecarioMixin, CreateView):
    model = Libro
    form_class = LibroForm
    template_name = 'libros/formulario_libro.html'
    success_url = reverse_lazy('libros:lista')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Agrupar géneros por categoría (usando OrderedDict para mantener el orden)
        from collections import OrderedDict
        generos_por_categoria = OrderedDict()
        for categoria_key, categoria_label in Genero.CATEGORIAS:
            generos_por_categoria[categoria_key] = {
                'label': categoria_label,
                'generos': Genero.objects.filter(categoria=categoria_key).order_by('nombre')
            }
        context['generos_por_categoria'] = generos_por_categoria
        return context

    def form_valid(self, form):
        form.instance.usuario_subio = self.request.user
        return super().form_valid(form)


class ActualizarLibroView(EsBibliotecarioMixin, UpdateView):
    model = Libro
    form_class = LibroForm
    template_name = 'libros/formulario_libro.html'
    success_url = reverse_lazy('libros:lista')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Agrupar géneros por categoría (usando OrderedDict para mantener el orden)
        from collections import OrderedDict
        generos_por_categoria = OrderedDict()
        for categoria_key, categoria_label in Genero.CATEGORIAS:
            generos_por_categoria[categoria_key] = {
                'label': categoria_label,
                'generos': Genero.objects.filter(categoria=categoria_key).order_by('nombre')
            }
        context['generos_por_categoria'] = generos_por_categoria
        return context


class EliminarLibroView(EsBibliotecarioMixin, DeleteView):
    model = Libro
    template_name = 'libros/confirmar_eliminacion.html'
    success_url = reverse_lazy('libros:lista')


class DevolucionView(BibliotecarioContextMixin, TemplateView):
    """Vista para procesar devoluciones de libros."""
    template_name = 'libros/devolucion.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['form'] = DevolucionForm()
        context['mensaje'] = None
        context['tipo_mensaje'] = None
        context['prestamo_info'] = None
        context['mostrar_info'] = False
        return context
    
    def get(self, request, *args, **kwargs):
        context = self.get_context_data()
        # Si hay parámetros de búsqueda, mostrar información del préstamo
        usuario_id = request.GET.get('usuario_id')
        libro_id = request.GET.get('libro_id')
        
        if usuario_id and libro_id:
            try:
                from django.contrib.auth.models import User
                usuario = User.objects.get(pk=int(usuario_id))
                libro = Libro.objects.get(pk=int(libro_id))
                prestamo = Prestamo.objects.filter(
                    libro=libro,
                    usuario=usuario,
                    estado__in=['prestado', 'vencido']
                ).first()
                
                if prestamo:
                    context['prestamo_info'] = prestamo
                    context['mostrar_info'] = True
                    context['form'] = DevolucionForm(initial={
                        'folio_usuario': usuario_id,
                        'libro_id': libro_id
                    })
            except (ValueError, User.DoesNotExist, Libro.DoesNotExist):
                pass
        
        return render(request, self.template_name, context)
    
    def post(self, request, *args, **kwargs):
        form = DevolucionForm(request.POST)
        context = self.get_context_data()
        context['form'] = form
        
        if form.is_valid():
            try:
                prestamo = form.procesar_devolucion()
                
                # Construir mensaje con detalles de multas
                mensaje = f'✅ Libro "{prestamo.libro.titulo}" devuelto exitosamente por {prestamo.usuario.username}.'
                
                detalles_multas = []
                if prestamo.multa_retraso > 0:
                    detalles_multas.append(f'Multa por retraso: ${prestamo.multa_retraso:.2f} ({prestamo.dias_retraso} días)')
                if prestamo.multa_danio > 0:
                    detalles_multas.append(f'Multa por daños: ${prestamo.multa_danio:.2f}')
                
                if detalles_multas:
                    mensaje += '\n\n💰 Multas aplicadas:\n' + '\n'.join(f'  • {detalle}' for detalle in detalles_multas)
                    if prestamo.multa_total > 0:
                        mensaje += f'\n\n💵 Total a pagar: ${prestamo.multa_total:.2f}'
                
                context['mensaje'] = mensaje
                context['tipo_mensaje'] = 'success'
                context['prestamo_devuelto'] = prestamo
                # Limpiar el formulario después de éxito
                context['form'] = DevolucionForm()
            except ValidationError as e:
                context['mensaje'] = f'❌ Error: {str(e)}'
                context['tipo_mensaje'] = 'error'
        
        return render(request, self.template_name, context)


class PrestamoView(BibliotecarioContextMixin, TemplateView):
    """Vista para crear nuevos préstamos de libros."""
    template_name = 'libros/prestamo.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['form'] = PrestamoForm()
        context['mensaje'] = None
        context['tipo_mensaje'] = None
        return context
    
    def post(self, request, *args, **kwargs):
        form = PrestamoForm(request.POST)
        context = self.get_context_data()
        context['form'] = form
        
        if form.is_valid():
            try:
                prestamo = form.crear_prestamo()
                context['mensaje'] = f'✅ Libro "{prestamo.libro.titulo}" prestado exitosamente a {prestamo.usuario.username}. Fecha de devolución: {prestamo.fecha_devolucion_esperada.strftime("%d/%m/%Y")}.'
                context['tipo_mensaje'] = 'success'
                # Limpiar el formulario después de éxito
                context['form'] = PrestamoForm()
            except ValidationError as e:
                # Manejar ValidationError - extraer el mensaje correctamente
                mensaje_error = ''
                
                # ValidationError puede tener diferentes estructuras
                # Primero intentar obtener los mensajes directamente
                if hasattr(e, 'messages') and e.messages:
                    if isinstance(e.messages, (list, tuple)):
                        mensaje_error = ' '.join(str(msg) for msg in e.messages)
                    else:
                        mensaje_error = str(e.messages)
                elif hasattr(e, 'message_list') and e.message_list:
                    mensaje_error = ' '.join(str(msg) for msg in e.message_list)
                elif hasattr(e, 'message'):
                    mensaje_error = str(e.message)
                else:
                    # Si no tiene atributos específicos, convertir a string
                    mensaje_str = str(e)
                    # Si viene como lista en string, extraer el contenido
                    if mensaje_str.startswith('[') and mensaje_str.endswith(']'):
                        import ast
                        try:
                            mensajes = ast.literal_eval(mensaje_str)
                            if isinstance(mensajes, (list, tuple)) and len(mensajes) > 0:
                                mensaje_error = ' '.join(str(m) for m in mensajes)
                            else:
                                mensaje_error = str(mensajes)
                        except (ValueError, SyntaxError):
                            # Si falla el parsing, limpiar manualmente
                            mensaje_error = mensaje_str.strip('[]').strip("'\"")
                    else:
                        mensaje_error = mensaje_str
                
                # Limpiar el mensaje de espacios extra
                mensaje_error = mensaje_error.strip()
                
                context['mensaje'] = f'❌ {mensaje_error}'
                context['tipo_mensaje'] = 'error'
            except Exception as e:
                # Manejar otros errores inesperados
                context['mensaje'] = f'❌ Error inesperado: {str(e)}'
                context['tipo_mensaje'] = 'error'
        else:
            # Si el formulario no es válido, mostrar errores de validación
            errores = []
            for field, errors in form.errors.items():
                for error in errors:
                    errores.append(f"{form.fields[field].label if field in form.fields else field}: {error}")
            if errores:
                context['mensaje'] = '❌ ' + ' '.join(errores)
                context['tipo_mensaje'] = 'error'
        
        return render(request, self.template_name, context)


class ConsultarPrestamosView(LoginRequiredMixin, TemplateView):
    """Vista para que los usuarios consulten sus préstamos activos y finalizados."""
    template_name = 'libros/consultar_prestamos.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        try:
            # Verificar que el usuario esté autenticado
            if not self.request.user.is_authenticated:
                context['prestamos_activos'] = Prestamo.objects.none()
                context['prestamos_finalizados'] = Prestamo.objects.none()
                context['total_prestamos'] = 0
                context['hay_prestamos'] = False
                context['error'] = True
                context['mensaje_error'] = 'Debes iniciar sesión para ver tus préstamos.'
                return context
            
            usuario_actual = self.request.user
            
            # Verificar si el usuario es bibliotecario/admin
            es_bibliotecario = usuario_actual.groups.filter(name='AdminBibliotecario').exists()
            
            # Si es bibliotecario, mostrar TODOS los préstamos
            # Si no, mostrar solo los préstamos del usuario actual
            if es_bibliotecario:
                prestamos = Prestamo.objects.all().select_related('libro', 'usuario').order_by('-fecha_prestamo')
                context['es_bibliotecario'] = True
                context['mostrar_todos'] = True
            else:
                prestamos = Prestamo.objects.filter(usuario=usuario_actual).select_related('libro').order_by('-fecha_prestamo')
                context['es_bibliotecario'] = False
                context['mostrar_todos'] = False
            
            # Separar por estado - usar list() para evaluar el queryset
            prestamos_activos_list = list(prestamos.filter(estado__in=['prestado', 'vencido']))
            prestamos_finalizados_list = list(prestamos.filter(estado='devuelto'))
            
            context['prestamos_activos'] = prestamos_activos_list
            context['prestamos_finalizados'] = prestamos_finalizados_list
            context['total_prestamos'] = prestamos.count()
            context['hay_prestamos'] = len(prestamos_activos_list) > 0 or len(prestamos_finalizados_list) > 0
            context['usuario_actual'] = usuario_actual.username
            context['usuario_id'] = usuario_actual.id
            context['total_activos'] = len(prestamos_activos_list)
            context['total_finalizados'] = len(prestamos_finalizados_list)
            context['error'] = False
        except Exception as e:
            # Manejar errores en la consulta
            import traceback
            context['prestamos_activos'] = []
            context['prestamos_finalizados'] = []
            context['total_prestamos'] = 0
            context['hay_prestamos'] = False
            context['error'] = True
            context['mensaje_error'] = f'Error al obtener préstamos: {str(e)}'
        return context


class ListaUsuariosView(BibliotecarioContextMixin, ListView):
    """Vista para listar usuarios con búsqueda."""
    model = User
    template_name = 'libros/lista_usuarios.html'
    context_object_name = 'usuarios'
    paginate_by = 10
    
    def get_queryset(self):
        from usuarios.models import Perfil
        
        # Ordenar por fecha de creación descendente (más recientes primero) y luego por username
        queryset = User.objects.all().order_by('-date_joined', 'username')
        query = self.request.GET.get('q', '').strip()
        
        if query:
            queryset = queryset.filter(
                Q(username__icontains=query) |
                Q(first_name__icontains=query) |
                Q(last_name__icontains=query) |
                Q(email__icontains=query)
            ).distinct()
            # Búsqueda en perfiles si existen
            perfiles_ids = Perfil.objects.filter(
                Q(apellido_paterno__icontains=query) |
                Q(apellido_materno__icontains=query)
            ).values_list('usuario_id', flat=True)
            if perfiles_ids:
                queryset = queryset | User.objects.filter(id__in=perfiles_ids)
        
        return queryset.distinct()
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['query'] = self.request.GET.get('q', '')
        return context


class CrearUsuarioView(EsBibliotecarioMixin, CreateView):
    """Vista para crear nuevos usuarios."""
    model = User
    form_class = CrearUsuarioForm
    template_name = 'libros/formulario_usuario.html'
    success_url = reverse_lazy('libros:lista_usuarios')
    
    def form_valid(self, form):
        user = form.save()
        messages.success(self.request, f'Usuario "{user.username}" creado exitosamente.')
        # Redirigir a la lista de usuarios, asegurando que se muestre el usuario recién creado
        return redirect('libros:lista_usuarios')


class ActualizarUsuarioView(EsBibliotecarioMixin, UpdateView):
    """Vista para editar usuarios existentes."""
    model = User
    form_class = EditarUsuarioForm
    template_name = 'libros/formulario_usuario.html'
    success_url = reverse_lazy('libros:lista_usuarios')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['editar'] = True
        return context
    
    def form_valid(self, form):
        user = form.save()
        messages.success(self.request, f'Usuario "{user.username}" actualizado exitosamente.')
        return super().form_valid(form)


class EliminarUsuarioView(EsBibliotecarioMixin, DeleteView):
    """Vista para eliminar usuarios."""
    model = User
    template_name = 'libros/confirmar_eliminacion_usuario.html'
    success_url = reverse_lazy('libros:lista_usuarios')
    context_object_name = 'usuario'
    
    def delete(self, request, *args, **kwargs):
        usuario = self.get_object()
        username = usuario.username
        messages.success(self.request, f'Usuario "{username}" eliminado exitosamente.')
        return super().delete(request, *args, **kwargs)


class ListaAutoresView(BibliotecarioContextMixin, ListView):
    model = Autor
    template_name = 'autores/lista_autores.html'
    context_object_name = 'autores'
    paginate_by = 10  # 10 autores por página


class CrearAutorView(EsBibliotecarioMixin, CreateView):
    model = Autor
    form_class = AutorForm
    template_name = 'autores/formulario_autor.html'
    success_url = reverse_lazy('libros:lista_autores')


class ActualizarAutorView(EsBibliotecarioMixin, UpdateView):
    model = Autor
    form_class = AutorForm
    template_name = 'autores/formulario_autor.html'
    success_url = reverse_lazy('libros:lista_autores')


class EliminarAutorView(EsBibliotecarioMixin, DeleteView):
    model = Autor
    template_name = 'autores/confirmar_eliminacion.html'
    success_url = reverse_lazy('libros:lista_autores')


class ListaDescargasView(LoginRequiredMixin, ListView):
    model = Descarga
    template_name = 'libros/lista_descargas.html'
    context_object_name = 'descargas'
    paginate_by = 15  # 15 descargas por página

    def get_queryset(self):
        # Mostrar solo las descargas del usuario actual
        queryset = Descarga.objects.filter(usuario=self.request.user).select_related('libro', 'libro__autor')
        
        # Búsqueda por título de libro o autor
        query = self.request.GET.get('q')
        if query:
            queryset = queryset.filter(
                Q(libro__titulo__icontains=query) |
                Q(libro__autor__nombre__icontains=query)
            )
        
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Agregar información de bibliotecario
        user = self.request.user
        context['es_bibliotecario'] = bool(
            user.is_authenticated and user.groups.filter(name='AdminBibliotecario').exists()
        )
        # Preservar término de búsqueda
        context['query'] = self.request.GET.get('q', '')
        return context


class EliminarDescargaView(LoginRequiredMixin, DeleteView):
    model = Descarga
    success_url = reverse_lazy('libros:descargas')
    
    def get_queryset(self):
        # Solo permitir eliminar descargas del usuario actual
        return Descarga.objects.filter(usuario=self.request.user)
    
    def delete(self, request, *args, **kwargs):
        self.object = self.get_object()
        self.object.delete()
        return redirect(self.success_url)


class RecomendacionesView(LoginRequiredMixin, ListView):
    model = Recomendacion
    template_name = 'libros/recomendaciones.html'
    context_object_name = 'recomendaciones'
    paginate_by = 12  # 12 recomendaciones por página

    def get_queryset(self):
        # Mostrar todas las recomendaciones ordenadas por popularidad
        queryset = Recomendacion.objects.select_related('libro', 'libro__autor', 'usuario').prefetch_related('etiquetas').all()
        
        # Búsqueda por libro, motivo o etiquetas
        query = self.request.GET.get('q')
        if query:
            queryset = queryset.filter(
                Q(libro__titulo__icontains=query) |
                Q(libro__autor__nombre__icontains=query) |
                Q(motivo__icontains=query) |
                Q(etiquetas__nombre__icontains=query)
            ).distinct()
        
        # Filtro por etiqueta
        etiqueta_id = self.request.GET.get('etiqueta')
        if etiqueta_id:
            queryset = queryset.filter(etiquetas__id=etiqueta_id)
        
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Agregar información de bibliotecario
        user = self.request.user
        context['es_bibliotecario'] = bool(
            user.is_authenticated and user.groups.filter(name='AdminBibliotecario').exists()
        )
        # Preservar término de búsqueda
        context['query'] = self.request.GET.get('q', '')
        context['etiqueta_filtro'] = self.request.GET.get('etiqueta', '')
        # Obtener todas las etiquetas para el filtro
        context['todas_etiquetas'] = Etiqueta.objects.all()
        # Obtener recomendaciones del usuario actual
        if user.is_authenticated:
            context['mis_recomendaciones_ids'] = set(
                Recomendacion.objects.filter(usuario=user).values_list('pk', flat=True)
            )
            # Obtener votos del usuario (convertir IDs a strings para JSON)
            context['mis_votos'] = {
                str(v['recomendacion_id']): v['positivo']
                for v in VotoRecomendacion.objects.filter(usuario=user).values('recomendacion_id', 'positivo')
            }
        else:
            context['mis_recomendaciones_ids'] = set()
            context['mis_votos'] = {}
        
        # Convertir mis_votos a JSON para el template
        context['mis_votos_json'] = json.dumps(context['mis_votos'])
        
        return context


class CrearRecomendacionView(LoginRequiredMixin, CreateView):
    model = Recomendacion
    form_class = RecomendacionForm
    template_name = 'libros/formulario_recomendacion.html'

    def form_valid(self, form):
        form.instance.usuario = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy('libros:recomendaciones')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Agregar información de bibliotecario
        user = self.request.user
        context['es_bibliotecario'] = bool(
            user.is_authenticated and user.groups.filter(name='AdminBibliotecario').exists()
        )
        return context


class SobreNosotrosView(BibliotecarioContextMixin, TemplateView):
    template_name = 'libros/sobre_nosotros.html'


@csrf_exempt
def votar_recomendacion(request, recomendacion_id):
    """Endpoint para votar una recomendación (positivo o negativo)."""
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Autenticación requerida'}, status=401)
    
    if request.method != 'POST':
        return JsonResponse({'error': 'Método no permitido'}, status=405)
    
    try:
        recomendacion = Recomendacion.objects.get(pk=recomendacion_id)
    except Recomendacion.DoesNotExist:
        return JsonResponse({'error': 'Recomendación no encontrada'}, status=404)
    
    try:
        # Obtener el tipo de voto (positivo o negativo)
        es_positivo = request.POST.get('positivo', 'true').lower() == 'true'
        
        # Verificar si ya existe un voto
        try:
            voto_existente = VotoRecomendacion.objects.get(
                recomendacion=recomendacion,
                usuario=request.user
            )
            
            # Si ya votó del mismo tipo, eliminar el voto (toggle)
            if voto_existente.positivo == es_positivo:
                voto_existente.delete()
                if es_positivo:
                    recomendacion.votos_positivos -= 1
                else:
                    recomendacion.votos_negativos -= 1
            else:
                # Cambiar de voto positivo a negativo o viceversa
                voto_existente.delete()
                if voto_existente.positivo:
                    recomendacion.votos_positivos -= 1
                else:
                    recomendacion.votos_negativos -= 1
                
                VotoRecomendacion.objects.create(
                    recomendacion=recomendacion,
                    usuario=request.user,
                    positivo=es_positivo
                )
                if es_positivo:
                    recomendacion.votos_positivos += 1
                else:
                    recomendacion.votos_negativos += 1
        except VotoRecomendacion.DoesNotExist:
            # Crear nuevo voto
            VotoRecomendacion.objects.create(
                recomendacion=recomendacion,
                usuario=request.user,
                positivo=es_positivo
            )
            if es_positivo:
                recomendacion.votos_positivos += 1
            else:
                recomendacion.votos_negativos += 1
        
        recomendacion.save()
        
        # Obtener el voto actual (si existe)
        voto_actual = VotoRecomendacion.objects.filter(
            recomendacion=recomendacion, usuario=request.user
        ).first()
        
        return JsonResponse({
            'success': True,
            'votos_positivos': recomendacion.votos_positivos,
            'votos_negativos': recomendacion.votos_negativos,
            'puntaje_neto': recomendacion.puntaje_neto,
            'tiene_voto': voto_actual is not None,
            'tipo_voto': voto_actual.positivo if voto_actual else None
        })
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@extend_schema(
    request=RegistroSerializer,
    responses={
        201: RegistroResponseSerializer,
        400: OpenApiResponse(description='Errores de validación'),
    }
)
@api_view(['POST'])
def registro_view(request):
    serializer = RegistroSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response({'mensaje': 'Usuario creado correctamente'}, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@extend_schema(
    responses={
        200: AnalisisResponseSerializer,
        404: OpenApiResponse(description='No hay calificaciones cargadas'),
    }
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def analisis_view(request):
    calificaciones = Calificación.objects.select_related('libro', 'libro__autor').prefetch_related('libro__generos')

    if not calificaciones.exists():
        return JsonResponse({'error': 'No hay calificaciones cargadas'}, status=404)

    data = []
    for c in calificaciones:
        libro = c.libro
        generos = [g.nombre for g in libro.generos.all()]
        data.append({
            'Libro': libro.titulo,
            'Autor': str(libro.autor),
            'Géneros': ', '.join(generos),
            'Puntaje': c.puntaje
        })

    df = pd.DataFrame(data)

    # Guardar CSV
    csv_path = 'media/exports/calificaciones.csv'
    df.to_csv(csv_path, index=False)

    # Explosión por género
    df_exploded = df.copy()
    df_exploded['Géneros'] = df_exploded['Géneros'].str.split(', ')
    df_exploded = df_exploded.explode('Géneros')

    promedio_generos = df_exploded.groupby('Géneros')['Puntaje'].mean().sort_values(ascending=False)
    recomendados = df_exploded[df_exploded['Puntaje'] >= 4.5].groupby('Géneros')['Libro'].unique()

    # 📊 Gráfico de promedio por género
    plt.figure(figsize=(10, 5))
    promedio_generos.plot(kind='bar', color='skyblue')
    plt.title('Promedio de Puntaje por Género')
    plt.ylabel('Puntaje Promedio')
    plt.xlabel('Género')
    plt.tight_layout()
    buffer1 = io.BytesIO()
    plt.savefig(buffer1, format='png')
    buffer1.seek(0)
    grafico_genero_base64 = base64.b64encode(buffer1.read()).decode('utf-8')
    plt.close()

    # 📊 Gráfico de promedio por autor
    promedio_autores = df.groupby('Autor')['Puntaje'].mean().sort_values(ascending=False)
    plt.figure(figsize=(10, 6))
    promedio_autores.plot(kind='bar', color='orange')
    plt.title('Promedio de Puntaje por Autor')
    plt.ylabel('Puntaje Promedio')
    plt.xlabel('Autor')
    plt.xticks(rotation=90)
    plt.tight_layout()
    buffer2 = io.BytesIO()
    plt.savefig(buffer2, format='png')
    buffer2.seek(0)
    grafico_autor_base64 = base64.b64encode(buffer2.read()).decode('utf-8')
    plt.close()

    return JsonResponse({
        'total_calificaciones': len(df),
        'promedio_por_genero': promedio_generos.to_dict(),
        'promedio_por_autor': promedio_autores.to_dict(),
        'recomendados_por_genero': {k: list(v) for k, v in recomendados.to_dict().items()},
        'grafico_genero_base64': grafico_genero_base64,
        'grafico_autor_base64': grafico_autor_base64,
        'csv_path': csv_path
    })


# ==================== SISTEMA DE REPORTES ====================

from datetime import datetime, timedelta
from django.utils import timezone
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.pdfgen import canvas


def generar_pdf_reporte(titulo, datos, columnas, nombre_archivo, usuario):
    """Función auxiliar para generar PDFs de reportes."""
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="{nombre_archivo}"'
    
    # Configurar página A4 con márgenes adecuados
    doc = SimpleDocTemplate(
        response, 
        pagesize=A4,
        rightMargin=30,
        leftMargin=30,
        topMargin=30,
        bottomMargin=30
    )
    elements = []
    
    # Estilos
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=18,
        textColor=colors.HexColor('#1976d2'),
        spaceAfter=20,
        alignment=1  # Centrado
    )
    
    info_style = ParagraphStyle(
        'InfoStyle',
        parent=styles['Normal'],
        fontSize=10,
        spaceAfter=15,
        alignment=0  # Izquierda
    )
    
    # Título
    elements.append(Paragraph(titulo, title_style))
    elements.append(Spacer(1, 0.2*inch))
    
    # Información del reporte con hora local correcta
    # Obtener la hora actual usando timezone de Django
    now = timezone.now()
    # Formatear fecha y hora correctamente (formato 24 horas: HH:MM:SS)
    # Usar localtime() para convertir a la zona horaria local si está configurada
    from django.utils import timezone as tz_utils
    if hasattr(tz_utils, 'localtime'):
        try:
            now = tz_utils.localtime(now)
        except:
            pass
    
    fecha_generacion = now.strftime("%d/%m/%Y %H:%M:%S")
    info_text = f'<b>Fecha de generación:</b> {fecha_generacion}<br/>'
    info_text += f'<b>Generado por:</b> {usuario.get_full_name() or usuario.username}'
    elements.append(Paragraph(info_text, info_style))
    elements.append(Spacer(1, 0.15*inch))
    
    # Tabla de datos
    if datos:
        # Encabezados
        table_data = [columnas]
        
        # Crear estilo para celdas con texto largo
        cell_style = ParagraphStyle(
            'CellStyle',
            parent=styles['Normal'],
            fontSize=9,
            leading=11,
            alignment=0,  # Izquierda
            wordWrap='CJK',  # Permite ajuste de palabras
            spaceBefore=0,
            spaceAfter=0,
            leftIndent=0,
            rightIndent=0,
        )
        
        # Estilo para encabezados también
        header_style = ParagraphStyle(
            'HeaderStyle',
            parent=styles['Normal'],
            fontSize=10,
            leading=12,
            alignment=1,  # Centrado
            spaceBefore=0,
            spaceAfter=0,
        )
        
        # Convertir encabezados a Paragraph también
        header_row = [Paragraph(str(col), header_style) for col in columnas]
        table_data[0] = header_row
        
        # Filas de datos - convertir todas las celdas a Paragraph para mejor manejo de texto largo
        for fila in datos:
            fila_parsed = []
            for idx, celda in enumerate(fila):
                # Convertir todas las celdas a Paragraph para que el texto se ajuste correctamente
                celda_str = str(celda) if celda is not None else ''
                
                # Determinar si es una columna numérica o de texto
                # Las columnas numéricas generalmente están al final o tienen nombres específicos
                es_numerica = any(keyword in columnas[idx].lower() for keyword in ['total', 'activos', 'devueltos', 'multa', 'retraso', 'días'])
                
                if es_numerica:
                    # Para columnas numéricas, usar estilo centrado
                    num_style = ParagraphStyle(
                        'NumStyle',
                        parent=cell_style,
                        alignment=1,  # Centrado
                    )
                    fila_parsed.append(Paragraph(celda_str, num_style))
                else:
                    # Para columnas de texto (Libro, Autor, Usuario), usar estilo izquierda
                    fila_parsed.append(Paragraph(celda_str, cell_style))
            table_data.append(fila_parsed)
        
        # Calcular ancho de página disponible (A4 width - márgenes)
        available_width = A4[0] - 60  # 30px margen izquierdo + 30px margen derecho
        num_cols = len(columnas)
        
        # Calcular anchos de columna de manera inteligente según el tipo de reporte
        # Dar más espacio a columnas con texto largo (Libro, Autor)
        if num_cols == 5 and 'Libro' in columnas and 'Autor' in columnas:
            # Para reporte de libros más prestados: dar más espacio a Libro y Autor
            libro_idx = columnas.index('Libro')
            autor_idx = columnas.index('Autor')
            col_widths = [available_width / num_cols] * num_cols
            # Aumentar ancho de Libro y Autor
            col_widths[libro_idx] = available_width * 0.30  # 30% para Libro
            col_widths[autor_idx] = available_width * 0.25    # 25% para Autor
            # Distribuir el resto entre las otras columnas
            resto = available_width - col_widths[libro_idx] - col_widths[autor_idx]
            otras_cols = [i for i in range(num_cols) if i not in [libro_idx, autor_idx]]
            ancho_otras = resto / len(otras_cols)
            for idx in otras_cols:
                col_widths[idx] = ancho_otras
        elif num_cols <= 4:
            col_widths = [available_width / num_cols] * num_cols
        elif num_cols <= 6:
            # Para más columnas, usar tamaños proporcionales
            col_widths = [available_width / num_cols] * num_cols
        else:
            # Para muchas columnas, usar tamaño mínimo
            min_col_width = 1.2 * inch
            col_widths = [min_col_width] * num_cols
        
        # Crear tabla con anchos de columna definidos
        table = Table(table_data, colWidths=col_widths, repeatRows=1)
        
        # Estilos mejorados para la tabla
        table_style = TableStyle([
            # Encabezado
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1976d2')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            ('VALIGN', (0, 0), (-1, 0), 'MIDDLE'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
            ('TOPPADDING', (0, 0), (-1, 0), 10),
            
            # Cuerpo de la tabla
            ('BACKGROUND', (0, 1), (-1, -1), colors.white),
            ('TEXTCOLOR', (0, 1), (-1, -1), colors.black),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('ALIGN', (0, 1), (-1, -1), 'LEFT'),  # Alinear a la izquierda para mejor lectura
            ('VALIGN', (0, 1), (-1, -1), 'TOP'),   # Alinear arriba para texto multilínea
            ('LEFTPADDING', (0, 0), (-1, -1), 8),
            ('RIGHTPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 1), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 1), (-1, -1), 8),
            
            # Bordes
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('LINEBELOW', (0, 0), (-1, 0), 1, colors.HexColor('#1976d2')),
            
            # Alternar colores de fila
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f5f5f5')]),
        ])
        
        table.setStyle(table_style)
        elements.append(table)
        
        # Agregar información del total al final
        elements.append(Spacer(1, 0.2*inch))
        total_text = f'<b>Total de registros:</b> {len(datos)}'
        elements.append(Paragraph(total_text, info_style))
    else:
        elements.append(Paragraph('<b>No se encontraron datos para el rango especificado.</b>', styles['Normal']))
    
    # Funciones para agregar números de página
    def add_page_number(canvas, doc):
        """Agrega número de página al pie de página."""
        page_num = canvas.getPageNumber()
        text = f"Página {page_num}"
        canvas.saveState()
        canvas.setFont('Helvetica', 9)
        canvas.setFillColor(colors.grey)
        # Centrar el número de página en la parte inferior
        canvas.drawCentredString(A4[0] / 2.0, 0.75 * inch, text)
        canvas.restoreState()
    
    # Generar PDF con manejo de páginas múltiples y números de página
    doc.build(elements, onFirstPage=add_page_number, onLaterPages=add_page_number)
    return response


class ReportesView(EsBibliotecarioMixin, TemplateView):
    """Vista para generar reportes administrativos."""
    template_name = 'libros/reportes.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['form'] = ReporteForm()
        return context
    
    def post(self, request, *args, **kwargs):
        form = ReporteForm(request.POST)
        context = self.get_context_data()
        context['form'] = form
        
        if not form.is_valid():
            context['error'] = 'Por favor, corrija los errores en el formulario.'
            return render(request, self.template_name, context)
        
        tipo_reporte = form.cleaned_data['tipo_reporte']
        fecha_inicio = form.cleaned_data.get('fecha_inicio')
        fecha_fin = form.cleaned_data.get('fecha_fin')
        formato_salida = form.cleaned_data['formato_salida']
        ordenar_por = form.cleaned_data.get('ordenar_por', 'fecha')
        
        try:
            # Generar reporte según el tipo
            if tipo_reporte == 'prestamos_fecha':
                datos, columnas, titulo = self._generar_reporte_prestamos_fecha(fecha_inicio, fecha_fin, ordenar_por)
            elif tipo_reporte == 'usuarios_multas':
                datos, columnas, titulo = self._generar_reporte_usuarios_multas(ordenar_por)
            elif tipo_reporte == 'libros_mas_prestados':
                datos, columnas, titulo = self._generar_reporte_libros_mas_prestados()
            elif tipo_reporte == 'devoluciones_tardias':
                datos, columnas, titulo = self._generar_reporte_devoluciones_tardias(fecha_inicio, fecha_fin, ordenar_por)
            else:
                context['error'] = 'Tipo de reporte no válido.'
                return render(request, self.template_name, context)
            
            # Verificar si hay datos
            if not datos:
                context['sin_datos'] = True
                context['mensaje'] = 'No se encontraron datos para el rango especificado.'
                return render(request, self.template_name, context)
            
            # Generar salida según formato
            if formato_salida == 'pdf':
                nombre_archivo = f'reporte_{tipo_reporte}_{timezone.now().strftime("%Y%m%d_%H%M%S")}.pdf'
                return generar_pdf_reporte(titulo, datos, columnas, nombre_archivo, request.user)
            else:
                # Mostrar en pantalla
                context['datos'] = datos
                context['columnas'] = columnas
                context['titulo'] = titulo
                context['mostrar_reporte'] = True
                return render(request, self.template_name, context)
                
        except Exception as e:
            context['error'] = f'Error al generar el reporte: {str(e)}'
            return render(request, self.template_name, context)
    
    def _generar_reporte_prestamos_fecha(self, fecha_inicio, fecha_fin, ordenar_por):
        """Genera reporte de préstamos por rango de fechas."""
        from django.utils import timezone
        from datetime import timedelta
        
        # Si no se especifican fechas, usar rango por defecto (últimos 30 días)
        if not fecha_inicio:
            fecha_fin = timezone.now().date()
            fecha_inicio = fecha_fin - timedelta(days=30)
        elif not fecha_fin:
            fecha_fin = timezone.now().date()
        
        prestamos = Prestamo.objects.filter(
            fecha_prestamo__date__gte=fecha_inicio,
            fecha_prestamo__date__lte=fecha_fin
        ).select_related('libro', 'usuario', 'libro__autor')
        
        # Ordenar
        if ordenar_por == 'usuario':
            prestamos = prestamos.order_by('usuario__username', '-fecha_prestamo')
        elif ordenar_por == 'libro':
            prestamos = prestamos.order_by('libro__titulo', '-fecha_prestamo')
        else:
            prestamos = prestamos.order_by('-fecha_prestamo')
        
        columnas = ['Fecha Préstamo', 'Usuario', 'Libro', 'Autor', 'Estado', 'Fecha Devolución Esperada']
        datos = []
        
        for prestamo in prestamos:
            datos.append([
                prestamo.fecha_prestamo.strftime("%d/%m/%Y %H:%M"),
                prestamo.usuario.username,
                prestamo.libro.titulo,
                prestamo.libro.autor.nombre,
                prestamo.get_estado_display(),
                prestamo.fecha_devolucion_esperada.strftime("%d/%m/%Y")
            ])
        
        titulo = f'Reporte de Préstamos del {fecha_inicio.strftime("%d/%m/%Y")} al {fecha_fin.strftime("%d/%m/%Y")}'
        return datos, columnas, titulo
    
    def _generar_reporte_usuarios_multas(self, ordenar_por):
        """Genera reporte de usuarios con multas."""
        from django.db.models import F
        prestamos = Prestamo.objects.filter(
            multa_retraso__gt=0
        ) | Prestamo.objects.filter(
            multa_danio__gt=0
        )
        prestamos = prestamos.distinct().select_related('libro', 'usuario')
        
        # Ordenar
        if ordenar_por == 'multa':
            prestamos = prestamos.annotate(
                total_multas=F('multa_retraso') + F('multa_danio')
            ).order_by('-total_multas', 'usuario__username')
        elif ordenar_por == 'usuario':
            prestamos = prestamos.annotate(
                total_multas=F('multa_retraso') + F('multa_danio')
            ).order_by('usuario__username', '-total_multas')
        elif ordenar_por == 'libro':
            prestamos = prestamos.annotate(
                total_multas=F('multa_retraso') + F('multa_danio')
            ).order_by('libro__titulo', '-total_multas')
        else:
            prestamos = prestamos.annotate(
                total_multas=F('multa_retraso') + F('multa_danio')
            ).order_by('-fecha_prestamo', '-total_multas')
        
        columnas = ['Usuario', 'Libro', 'Multa Retraso', 'Multa Daños', 'Total Multa', 'Pagada']
        datos = []
        
        for prestamo in prestamos:
            datos.append([
                prestamo.usuario.username,
                prestamo.libro.titulo,
                f'${prestamo.multa_retraso:.2f}',
                f'${prestamo.multa_danio:.2f}',
                f'${prestamo.multa_total:.2f}',
                'Sí' if prestamo.multa_pagada else 'No'
            ])
        
        titulo = 'Reporte de Usuarios con Multas'
        return datos, columnas, titulo
    
    def _generar_reporte_libros_mas_prestados(self):
        """Genera reporte de libros más prestados."""
        from django.db.models import Count
        
        libros = Libro.objects.annotate(
            total_prestamos=Count('prestamos')
        ).filter(total_prestamos__gt=0).order_by('-total_prestamos', 'titulo')[:20]
        
        columnas = ['Libro', 'Autor', 'Total Préstamos', 'Préstamos Activos', 'Préstamos Devueltos']
        datos = []
        
        for libro in libros:
            activos = libro.prestamos.filter(estado__in=['prestado', 'vencido']).count()
            devueltos = libro.prestamos.filter(estado='devuelto').count()
            
            datos.append([
                libro.titulo,
                libro.autor.nombre,
                str(libro.total_prestamos),
                str(activos),
                str(devueltos)
            ])
        
        titulo = 'Reporte de Libros Más Prestados'
        return datos, columnas, titulo
    
    def _generar_reporte_devoluciones_tardias(self, fecha_inicio, fecha_fin, ordenar_por):
        """Genera reporte de devoluciones tardías."""
        from django.db.models import F
        from django.utils import timezone
        from datetime import timedelta
        
        # Si no se especifican fechas, usar rango por defecto (últimos 30 días)
        if not fecha_inicio:
            fecha_fin = timezone.now().date()
            fecha_inicio = fecha_fin - timedelta(days=30)
        elif not fecha_fin:
            fecha_fin = timezone.now().date()
        
        prestamos = Prestamo.objects.filter(
            estado='devuelto',
            fecha_devolucion_real__date__gte=fecha_inicio,
            fecha_devolucion_real__date__lte=fecha_fin
        ).filter(
            fecha_devolucion_real__date__gt=F('fecha_devolucion_esperada')
        ).select_related('libro', 'usuario')
        
        # Ordenar
        if ordenar_por == 'usuario':
            prestamos = prestamos.order_by('usuario__username', '-fecha_devolucion_real')
        elif ordenar_por == 'libro':
            prestamos = prestamos.order_by('libro__titulo', '-fecha_devolucion_real')
        else:
            prestamos = prestamos.order_by('-fecha_devolucion_real')
        
        columnas = ['Usuario', 'Libro', 'Fecha Devolución Esperada', 'Fecha Devolución Real', 'Días Retraso', 'Multa']
        datos = []
        
        for prestamo in prestamos:
            dias_retraso = prestamo.dias_retraso
            datos.append([
                prestamo.usuario.username,
                prestamo.libro.titulo,
                prestamo.fecha_devolucion_esperada.strftime("%d/%m/%Y"),
                prestamo.fecha_devolucion_real.strftime("%d/%m/%Y %H:%M") if prestamo.fecha_devolucion_real else 'N/A',
                str(dias_retraso),
                f'${prestamo.multa_retraso:.2f}'
            ])
        
        titulo = f'Reporte de Devoluciones Tardías del {fecha_inicio.strftime("%d/%m/%Y")} al {fecha_fin.strftime("%d/%m/%Y")}'
        return datos, columnas, titulo