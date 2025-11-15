from django.contrib import admin

from .models import Autor, Descarga, Etiqueta, Genero, Libro, Prestamo, Recomendacion, VotoRecomendacion


@admin.register(Libro)
class LibroAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'autor', 'isbn', 'fecha_emision')
    search_fields = ('titulo', 'isbn')
    list_filter = ('fecha_emision', 'generos')


@admin.register(Autor)
class AutorAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'nacionalidad')
    search_fields = ('nombre',)


@admin.register(Genero)
class GeneroAdmin(admin.ModelAdmin):
    list_display = ('nombre',)
    search_fields = ('nombre',)


@admin.register(Descarga)
class DescargaAdmin(admin.ModelAdmin):
    list_display = ('libro', 'usuario', 'fecha')
    search_fields = ('libro__titulo', 'usuario__username')
    list_filter = ('fecha',)
    readonly_fields = ('fecha',)
    date_hierarchy = 'fecha'


@admin.register(Etiqueta)
class EtiquetaAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'color', 'descripcion')
    search_fields = ('nombre', 'descripcion')
    list_filter = ('color',)


@admin.register(Recomendacion)
class RecomendacionAdmin(admin.ModelAdmin):
    list_display = ('libro', 'usuario', 'votos_positivos', 'votos_negativos', 'fecha')
    search_fields = ('libro__titulo', 'usuario__username', 'motivo')
    list_filter = ('fecha', 'etiquetas')
    readonly_fields = ('fecha',)
    date_hierarchy = 'fecha'
    filter_horizontal = ('etiquetas',)


@admin.register(VotoRecomendacion)
class VotoRecomendacionAdmin(admin.ModelAdmin):
    list_display = ('recomendacion', 'usuario', 'positivo', 'fecha')
    search_fields = ('recomendacion__libro__titulo', 'usuario__username')
    list_filter = ('positivo', 'fecha')
    readonly_fields = ('fecha',)


@admin.register(Prestamo)
class PrestamoAdmin(admin.ModelAdmin):
    list_display = ('libro', 'usuario', 'fecha_prestamo', 'fecha_devolucion_esperada', 'fecha_devolucion_real', 'estado')
    search_fields = ('libro__titulo', 'usuario__username', 'usuario__first_name', 'usuario__last_name')
    list_filter = ('estado', 'fecha_prestamo', 'fecha_devolucion_esperada')
    readonly_fields = ('fecha_prestamo', 'fecha_devolucion_real')
    date_hierarchy = 'fecha_prestamo'
    fieldsets = (
        ('Información del Préstamo', {
            'fields': ('libro', 'usuario', 'estado')
        }),
        ('Fechas', {
            'fields': ('fecha_prestamo', 'fecha_devolucion_esperada', 'fecha_devolucion_real')
        }),
        ('Observaciones', {
            'fields': ('observaciones',),
            'classes': ('wide',)
        }),
    )
