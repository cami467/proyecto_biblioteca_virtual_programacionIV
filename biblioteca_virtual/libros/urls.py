from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    ActualizarAutorView,
    ActualizarLibroView,
    ActualizarUsuarioView,
    AutorViewSet,
    CalificacionViewSet,
    ConsultarPrestamosView,
    CrearAutorView,
    CrearRecomendacionView,
    CrearLibroView,
    CrearUsuarioView,
    DashboardView,
    DetalleLibroView,
    DevolucionView,
    EliminarAutorView,
    EliminarDescargaView,
    EliminarLibroView,
    EliminarUsuarioView,
    GeneroViewSet,
    LibroViewSet,
    ListaAutoresView,
    ListaDescargasView,
    ListaLibrosView,
    ListaUsuariosView,
    PrestamoView,
    RecomendacionesView,
    ReportesView,
    ResenaViewSet,
    SobreNosotrosView,
    analisis_view,
    descargar_libro,
    guardar_calificacion,
    obtener_libros_mejor_calificados,
    registrar_descarga,
    registro_view,
    votar_recomendacion,
)

router = DefaultRouter()
router.register(r'autores', AutorViewSet)
router.register(r'generos', GeneroViewSet)
router.register(r'libros', LibroViewSet)
router.register(r'resenas', ResenaViewSet)
router.register(r'calificaciones', CalificacionViewSet)

urlpatterns = [
    # vistas HTML
    path('', DashboardView.as_view(), name='dashboard'),
    path('libros/', ListaLibrosView.as_view(), name='lista'),
    path('libro/<int:libro_id>/calificar/', guardar_calificacion, name='guardar_calificacion'),
    path('libro/<int:pk>/', DetalleLibroView.as_view(), name='detalle'),
    path('libro/nuevo/', CrearLibroView.as_view(), name='crear'),
    path('libro/<int:pk>/editar/', ActualizarLibroView.as_view(), name='editar'),
    path('libro/<int:pk>/eliminar/', EliminarLibroView.as_view(), name='eliminar'),
    path('prestamos/', PrestamoView.as_view(), name='prestamo'),
    path('consultar-prestamos/', ConsultarPrestamosView.as_view(), name='consultar_prestamos'),
    path('devoluciones/', DevolucionView.as_view(), name='devolucion'),
    path('usuarios/', ListaUsuariosView.as_view(), name='lista_usuarios'),
    path('usuarios/nuevo/', CrearUsuarioView.as_view(), name='crear_usuario'),
    path('usuarios/<int:pk>/editar/', ActualizarUsuarioView.as_view(), name='editar_usuario'),
    path('usuarios/<int:pk>/eliminar/', EliminarUsuarioView.as_view(), name='eliminar_usuario'),
    path('autores/', ListaAutoresView.as_view(), name='lista_autores'),
    path('autores/nuevo/', CrearAutorView.as_view(), name='crear_autor'),
    path('autores/<int:pk>/editar/', ActualizarAutorView.as_view(), name='editar_autor'),
    path('autores/<int:pk>/eliminar/', EliminarAutorView.as_view(), name='eliminar_autor'),
    path('descargas/', ListaDescargasView.as_view(), name='descargas'),
    path('descargas/<int:pk>/eliminar/', EliminarDescargaView.as_view(), name='eliminar_descarga'),
    path('recomendaciones/', RecomendacionesView.as_view(), name='recomendaciones'),
    path('recomendaciones/nueva/', CrearRecomendacionView.as_view(), name='crear_recomendacion'),
    path('recomendaciones/<int:recomendacion_id>/votar/', votar_recomendacion, name='votar_recomendacion'),
    path('sobre-nosotros/', SobreNosotrosView.as_view(), name='sobre_nosotros'),
    path('libro/<int:libro_id>/descargar/', descargar_libro, name='descargar_libro'),
    path('libro/<int:libro_id>/registrar-descarga/', registrar_descarga, name='registrar_descarga'),
    path('reportes/', ReportesView.as_view(), name='reportes'),

    # endpoints API
    path('api/', include(router.urls)),
    path('api/registro/', registro_view, name='registro'),
    path('api/analisis/', analisis_view, name='analisis'),
    path('api/libros-mejor-calificados/', obtener_libros_mejor_calificados, name='libros_mejor_calificados'),
]