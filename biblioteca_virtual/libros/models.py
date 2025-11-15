from django.db import models
from django.contrib.auth.models import User
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator, FileExtensionValidator

from .constants import MAX_FILE_SIZE_PDF, MAX_FILE_SIZE_IMAGE, ALLOWED_PDF_EXTENSIONS, ALLOWED_IMAGE_EXTENSIONS

class Autor(models.Model):
    nombre = models.CharField(max_length=100, db_index=True)
    nacionalidad = models.CharField(max_length=100, blank=True, null=True)
    biografia = models.TextField(blank=True, null=True)
    foto = models.ImageField(
        upload_to='autores/',
        blank=True,
        null=True,
        validators=[
            FileExtensionValidator(allowed_extensions=ALLOWED_IMAGE_EXTENSIONS),
        ],
        help_text=f'Formatos: {", ".join(ALLOWED_IMAGE_EXTENSIONS).upper()}. Máximo 5MB.'
    )

    def __str__(self):
        return self.nombre
    
    class Meta:
        indexes = [
            models.Index(fields=['nombre']),
        ]

class Genero(models.Model):
    CATEGORIAS = [
        ('narrativos', 'Narrativos'),
        ('liricos', 'Desarrollo personal'),
        ('dramaticos', 'Dramáticos'),
        ('didacticos', 'Autoayuda financiera'),
    ]
    
    nombre = models.CharField(max_length=50, unique=True)
    categoria = models.CharField(max_length=20, choices=CATEGORIAS, default='narrativos')

    def __str__(self):
        return self.nombre
    
    class Meta:
        ordering = ['categoria', 'nombre']

class Libro(models.Model):
    titulo = models.CharField(max_length=200, db_index=True)
    fecha_emision = models.DateField(db_index=True)
    descripcion = models.TextField()
    isbn = models.CharField(max_length=13, unique=True, db_index=True)
    editorial = models.CharField(max_length=100)
    idioma = models.CharField(max_length=50)
    paginas = models.PositiveIntegerField(blank=True, null=True, help_text='Número total de páginas del libro')
    pdf_url = models.FileField(
        upload_to='libros/pdf/',
        validators=[
            FileExtensionValidator(allowed_extensions=ALLOWED_PDF_EXTENSIONS),
        ],
        help_text='Solo archivos PDF. Máximo 50MB.'
    )
    imagen_portada = models.ImageField(
        upload_to='libros/portadas/',
        blank=True,
        null=True,
        validators=[
            FileExtensionValidator(allowed_extensions=ALLOWED_IMAGE_EXTENSIONS),
        ],
        help_text=f'Formatos: {", ".join(ALLOWED_IMAGE_EXTENSIONS).upper()}. Máximo 5MB.'
    )

    autor = models.ForeignKey(Autor, on_delete=models.CASCADE, related_name='libros')
    generos = models.ManyToManyField(Genero, related_name='libros')
    usuario_subio = models.ForeignKey(User, on_delete=models.CASCADE)

    def __str__(self):
        return self.titulo
    
    class Meta:
        indexes = [
            models.Index(fields=['titulo', 'fecha_emision']),
            models.Index(fields=['autor', 'fecha_emision']),
            models.Index(fields=['isbn']),
        ]
    
    def get_filename(self):
        """Retorna el nombre del archivo PDF."""
        import os
        if self.pdf_url:
            return os.path.basename(self.pdf_url.name)
        return None
    

class Reseña(models.Model):
    libro = models.ForeignKey(Libro, on_delete=models.CASCADE, related_name='resenas')
    usuario = models.ForeignKey(User, on_delete=models.CASCADE)
    comentario = models.TextField()
    positiva = models.BooleanField(default=False)
    fecha = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'Reseña de {self.usuario.username} en {self.libro.titulo}'

class Calificación(models.Model):
    libro = models.ForeignKey('Libro', on_delete=models.CASCADE, related_name='calificaciones')
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='calificaciones')
    puntaje = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    comentario = models.TextField(blank=True)
    fecha = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('libro', 'usuario')  # Un usuario no puede calificar el mismo libro dos veces

    def __str__(self):
        return f"{self.puntaje}⭐ por {self.usuario.username} a {self.libro.titulo}"


class Descarga(models.Model):
    libro = models.ForeignKey(Libro, on_delete=models.CASCADE, related_name='descargas')
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='descargas')
    fecha = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-fecha']  # Más recientes primero
        indexes = [
            models.Index(fields=['usuario', '-fecha']),
        ]
    
    def __str__(self):
        return f"{self.usuario.username} descargó {self.libro.titulo} el {self.fecha.strftime('%d/%m/%Y')}"


class Etiqueta(models.Model):
    """Etiquetas temáticas para categorizar recomendaciones."""
    nombre = models.CharField(max_length=50, unique=True)
    descripcion = models.TextField(blank=True, null=True, help_text='Descripción opcional de la etiqueta')
    color = models.CharField(max_length=7, default='#9c27b0', help_text='Color en hexadecimal para la etiqueta')
    
    class Meta:
        ordering = ['nombre']
        verbose_name = 'Etiqueta'
        verbose_name_plural = 'Etiquetas'
    
    def __str__(self):
        return self.nombre


class Recomendacion(models.Model):
    """Recomendaciones comunitarias de libros con etiquetas y votos."""
    libro = models.ForeignKey(Libro, on_delete=models.CASCADE, related_name='recomendaciones_comunidad')
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='recomendaciones_comunidad')
    motivo = models.TextField(help_text='¿Por qué recomiendas este libro?')
    etiquetas = models.ManyToManyField(Etiqueta, related_name='recomendaciones', blank=True, help_text='Etiquetas temáticas')
    fecha = models.DateTimeField(auto_now_add=True)
    
    # Estadísticas
    votos_positivos = models.PositiveIntegerField(default=0)
    votos_negativos = models.PositiveIntegerField(default=0)
    
    class Meta:
        ordering = ['-votos_positivos', '-fecha']
        verbose_name = 'Recomendación'
        verbose_name_plural = 'Recomendaciones'
        indexes = [
            models.Index(fields=['libro', '-votos_positivos']),
            models.Index(fields=['usuario', '-fecha']),
        ]
    
    def __str__(self):
        return f"Recomendación de {self.usuario.username} para {self.libro.titulo}"
    
    @property
    def puntaje_neto(self):
        """Retorna el puntaje neto (votos positivos - votos negativos)."""
        return self.votos_positivos - self.votos_negativos


class VotoRecomendacion(models.Model):
    """Votos de usuarios sobre recomendaciones."""
    recomendacion = models.ForeignKey(Recomendacion, on_delete=models.CASCADE, related_name='votos')
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='votos_recomendaciones')
    positivo = models.BooleanField(help_text='True si es voto positivo, False si es negativo')
    fecha = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('recomendacion', 'usuario')
        verbose_name = 'Voto de Recomendación'
        verbose_name_plural = 'Votos de Recomendaciones'
    
    def __str__(self):
        tipo = "positivo" if self.positivo else "negativo"
        return f"Voto {tipo} de {self.usuario.username} en {self.recomendacion.libro.titulo}"


class Prestamo(models.Model):
    """Modelo para gestionar préstamos y devoluciones de libros."""
    ESTADOS = [
        ('prestado', 'Prestado'),
        ('devuelto', 'Devuelto'),
        ('vencido', 'Vencido'),
    ]
    
    ESTADOS_FISICOS = [
        ('buen_estado', 'Buen estado'),
        ('danado', 'Dañado'),
        ('paginas_faltantes', 'Páginas faltantes'),
        ('mojado', 'Mojado'),
        ('otro', 'Otro'),
    ]
    
    libro = models.ForeignKey(Libro, on_delete=models.CASCADE, related_name='prestamos')
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='prestamos')
    fecha_prestamo = models.DateTimeField(auto_now_add=True)
    fecha_devolucion_esperada = models.DateField(help_text='Fecha límite para devolver el libro')
    fecha_devolucion_real = models.DateTimeField(null=True, blank=True, help_text='Fecha real en que se devolvió el libro')
    estado = models.CharField(max_length=20, choices=ESTADOS, default='prestado')
    estado_fisico = models.CharField(max_length=30, choices=ESTADOS_FISICOS, blank=True, null=True, help_text='Estado físico del libro al devolver')
    observaciones = models.TextField(blank=True, null=True, help_text='Observaciones sobre el préstamo o devolución')
    multa_retraso = models.DecimalField(max_digits=10, decimal_places=2, default=0, help_text='Multa por retraso en días')
    multa_danio = models.DecimalField(max_digits=10, decimal_places=2, default=0, help_text='Multa por daños al libro')
    multa_pagada = models.BooleanField(default=False, help_text='Indica si la multa ha sido pagada')
    
    class Meta:
        ordering = ['-fecha_prestamo']
        verbose_name = 'Préstamo'
        verbose_name_plural = 'Préstamos'
        indexes = [
            models.Index(fields=['usuario', '-fecha_prestamo']),
            models.Index(fields=['libro', 'estado']),
            models.Index(fields=['estado', '-fecha_prestamo']),
        ]
    
    def __str__(self):
        return f"Préstamo de {self.libro.titulo} a {self.usuario.username}"
    
    def marcar_devuelto(self, estado_fisico=None, observaciones=None, multa_danio=0):
        """Marca el préstamo como devuelto."""
        from django.utils import timezone
        from datetime import timedelta
        
        self.estado = 'devuelto'
        self.fecha_devolucion_real = timezone.now()
        
        if estado_fisico:
            self.estado_fisico = estado_fisico
        if observaciones:
            self.observaciones = observaciones
        if multa_danio:
            self.multa_danio = multa_danio
        
        # Calcular multa por retraso (si hay)
        if self.fecha_devolucion_real.date() > self.fecha_devolucion_esperada:
            dias_retraso = (self.fecha_devolucion_real.date() - self.fecha_devolucion_esperada).days
            # Tarifa: $10 por día de retraso (puedes ajustar esto)
            self.multa_retraso = dias_retraso * 10
        
        self.save()
    
    @property
    def dias_retraso(self):
        """Retorna los días de retraso si el préstamo está vencido."""
        from django.utils import timezone
        if self.estado == 'devuelto' and self.fecha_devolucion_real:
            if self.fecha_devolucion_real.date() > self.fecha_devolucion_esperada:
                return (self.fecha_devolucion_real.date() - self.fecha_devolucion_esperada).days
        elif self.estado in ['prestado', 'vencido']:
            if timezone.now().date() > self.fecha_devolucion_esperada:
                return (timezone.now().date() - self.fecha_devolucion_esperada).days
        return 0
    
    @property
    def multa_total(self):
        """Retorna la multa total (retraso + daños)."""
        return self.multa_retraso + self.multa_danio
    
    @property
    def dias_prestado(self):
        """Retorna los días que lleva prestado el libro."""
        from django.utils import timezone
        if self.fecha_devolucion_real:
            delta = self.fecha_devolucion_real.date() - self.fecha_prestamo.date()
        else:
            delta = timezone.now().date() - self.fecha_prestamo.date()
        return delta.days
    
    @property
    def esta_vencido(self):
        """Verifica si el préstamo está vencido."""
        from django.utils import timezone
        if self.estado == 'devuelto':
            return False
        return timezone.now().date() > self.fecha_devolucion_esperada