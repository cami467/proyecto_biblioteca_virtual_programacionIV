# Documentación Técnica Completa - Biblioteca Virtual
 
**Proyecto:** Sistema de Gestión de Biblioteca Virtual  
**Stack Tecnológico:** Django 5.2.4 + Django REST Framework + PostgreSQL + Bootstrap 5

---

## Índice

1. [Arquitectura General](#arquitectura-general)
2. [Backend - Django](#backend---django)
3. [Frontend - Templates HTML](#frontend---templates-html)
4. [API REST](#api-rest)
5. [Base de Datos](#base-de-datos)
6. [Seguridad y Autenticación](#seguridad-y-autenticación)
7. [Funcionalidades Principales](#funcionalidades-principales)
8. [Despliegue](#despliegue)

---

## Arquitectura General

### Stack Tecnológico

**Backend:**
- Django 5.2.4 - Framework web Python
- Django REST Framework 3.15+ - API REST
- PostgreSQL 15+ - Base de datos relacional
- Simple JWT - Autenticación por tokens
- Pillow - Procesamiento de imágenes
- fpdf - Generación de PDFs
- Faker - Generación de datos de prueba

**Frontend:**
- HTML5 + CSS3
- Bootstrap 5.3.2 - Framework CSS
- JavaScript (Vanilla ES6+)
- Chart.js - Gráficos estadísticos

**Herramientas de Desarrollo:**
- Pandas - Análisis de datos
- matplotlib - Visualización
- seaborn - Gráficos estadísticos
- drf-spectacular - Documentación API (Swagger)

### Estructura del Proyecto

```
biblioteca_virtual/
├── biblioteca_virtual/          # Configuración principal
│   ├── settings.py              # Configuración Django
│   ├── urls.py                  # URLs principales
│   └── wsgi.py                  # WSGI config
├── libros/                      # App principal
│   ├── models.py                # Modelos de BD
│   ├── views.py                 # Vistas (HTML + API)
│   ├── serializers.py           # Serializadores API
│   ├── urls.py                  # URLs de la app
│   ├── forms.py                 # Formularios
│   ├── admin.py                 # Admin Django
│   ├── migrations/              # Migraciones BD
│   └── templates/               # Templates HTML
│       └── libros/
│           ├── dashboard.html
│           ├── lista_libros.html
│           ├── detalle_libro.html
│           ├── formulario_libro.html
│           ├── lista_autores.html
│           ├── formulario_autor.html
│           ├── confirmar_eliminacion.html
│           ├── lista_descargas.html
│           ├── recomendaciones.html
│           └── formulario_recomendacion.html
├── usuarios/                    # App de usuarios
│   ├── views.py
│   ├── urls.py
│   └── templates/
│       ├── login.html
│       ├── registro.html
│       └── perfil.html
├── media/                       # Archivos subidos
│   ├── libros/
│   │   ├── pdf/
│   │   └── portadas/
│   └── autores/
├── static/                      # Archivos estáticos
├── requirements.txt             # Dependencias Python
├── manage.py                    # CLI Django
├── crear_usuarios_admin.py      # Script usuarios
├── make_proyecto.py             # Script datos prueba
├── generar_resenas.py           # Script reseñas
└── README.md                    # Documentación general
```

---

## Backend - Django

### Modelos de Datos

#### 1. Autor
```python
class Autor(models.Model):
    nombre = CharField(max_length=100)
    nacionalidad = CharField(max_length=100, blank=True, null=True)
    biografia = TextField(blank=True, null=True)
    foto = ImageField(upload_to='autores/', blank=True, null=True)
```

**Relaciones:**
- One-to-Many con `Libro` (un autor tiene muchos libros)

**Validaciones:**
- `nombre` es requerido

#### 2. Genero
```python
class Genero(models.Model):
    nombre = CharField(max_length=50, unique=True)
```

**Relaciones:**
- Many-to-Many con `Libro`

#### 3. Libro
```python
class Libro(models.Model):
    titulo = CharField(max_length=200)
    fecha_emision = DateField()
    descripcion = TextField()
    isbn = CharField(max_length=13, unique=True)
    editorial = CharField(max_length=100)
    idioma = CharField(max_length=50)
    paginas = PositiveIntegerField(blank=True, null=True)
    pdf_url = FileField(upload_to='libros/pdf/')
    imagen_portada = ImageField(upload_to='libros/portadas/', blank=True, null=True)
    autor = ForeignKey(Autor, on_delete=CASCADE, related_name='libros')
    generos = ManyToManyField(Genero, related_name='libros')
    usuario_subio = ForeignKey(User, on_delete=CASCADE)
```

**Métodos:**
- `get_filename()`: Retorna el nombre del archivo PDF

**Validaciones:**
- `isbn` es único
- `titulo`, `fecha_emision`, `descripcion`, `isbn`, `editorial`, `idioma`, `autor` son requeridos

#### 4. Calificacion
```python
class Calificación(models.Model):
    libro = ForeignKey(Libro, on_delete=CASCADE, related_name='calificaciones')
    usuario = ForeignKey(User, on_delete=CASCADE, related_name='calificaciones')
    puntaje = PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    comentario = TextField(blank=True)
    fecha = DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('libro', 'usuario')
```

**Validaciones:**
- `puntaje` entre 1 y 5
- Un usuario solo puede calificar un libro una vez

#### 5. Reseña
```python
class Reseña(models.Model):
    libro = ForeignKey(Libro, on_delete=CASCADE, related_name='resenas')
    usuario = ForeignKey(User, on_delete=CASCADE)
    comentario = TextField()
    positiva = BooleanField(default=False)
    fecha = DateTimeField(auto_now_add=True)
```

#### 6. Descarga
```python
class Descarga(models.Model):
    libro = ForeignKey(Libro, on_delete=CASCADE, related_name='descargas')
    usuario = ForeignKey(User, on_delete=CASCADE, related_name='descargas')
    fecha = DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-fecha']
        indexes = [models.Index(fields=['usuario', '-fecha'])]
```

#### 7. Etiqueta
```python
class Etiqueta(models.Model):
    nombre = CharField(max_length=50, unique=True)
    descripcion = TextField(blank=True, null=True)
    color = CharField(max_length=7, default='#9c27b0')
    
    class Meta:
        ordering = ['nombre']
```

#### 8. Recomendacion
```python
class Recomendacion(models.Model):
    libro = ForeignKey(Libro, on_delete=CASCADE, related_name='recomendaciones_comunidad')
    usuario = ForeignKey(User, on_delete=CASCADE, related_name='recomendaciones_comunidad')
    motivo = TextField()
    etiquetas = ManyToManyField(Etiqueta, related_name='recomendaciones', blank=True)
    fecha = DateTimeField(auto_now_add=True)
    votos_positivos = PositiveIntegerField(default=0)
    votos_negativos = PositiveIntegerField(default=0)
    
    class Meta:
        ordering = ['-votos_positivos', '-fecha']
        indexes = [
            models.Index(fields=['libro', '-votos_positivos']),
            models.Index(fields=['usuario', '-fecha']),
        ]
    
    @property
    def puntaje_neto(self):
        return self.votos_positivos - self.votos_negativos
```

#### 9. VotoRecomendacion
```python
class VotoRecomendacion(models.Model):
    recomendacion = ForeignKey(Recomendacion, on_delete=CASCADE, related_name='votos')
    usuario = ForeignKey(User, on_delete=CASCADE, related_name='votos_recomendaciones')
    positivo = BooleanField()
    fecha = DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('recomendacion', 'usuario')
```

### Vistas HTML (Class-Based Views)

#### 1. DashboardView
```python
class DashboardView(BibliotecarioContextMixin, TemplateView):
    template_name = 'libros/dashboard.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Agregar estadísticas, gráficos, libros mejor calificados
        return context
```
**URL:** `/`  
**Autenticación:** No requerida  
**Funcionalidad:** Muestra estadísticas generales del sistema

#### 2. ListaLibrosView
```python
class ListaLibrosView(BibliotecarioContextMixin, ListView):
    model = Libro
    template_name = 'libros/lista_libros.html'
    context_object_name = 'libros'
    paginate_by = 10
    
    def get_queryset(self):
        # Filtrado por título, autor, ISBN, género
        return queryset
```
**URL:** `/libros/`  
**Funcionalidad:** Lista todos los libros con búsqueda y paginación

#### 3. DetalleLibroView
```python
class DetalleLibroView(BibliotecarioContextMixin, DetailView):
    model = Libro
    template_name = 'libros/detalle_libro.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Calificaciones, recomendaciones, estadísticas
        return context
```
**URL:** `/libro/<int:pk>/`  
**Funcionalidad:** Muestra detalles completos del libro

#### 4. CrearLibroView / ActualizarLibroView
```python
class CrearLibroView(EsBibliotecarioMixin, CreateView):
    model = Libro
    form_class = LibroForm
    template_name = 'libros/formulario_libro.html'
    success_url = reverse_lazy('libros:lista')
```
**URL:** `/libro/nuevo/`, `/libro/<int:pk>/editar/`  
**Autenticación:** Requerida (solo bibliotecarios)  
**Funcionalidad:** Crear/editar libros

#### 5. EliminarLibroView
```python
class EliminarLibroView(EsBibliotecarioMixin, DeleteView):
    model = Libro
    template_name = 'libros/confirmar_eliminacion.html'
    success_url = reverse_lazy('libros:lista')
```
**URL:** `/libro/<int:pk>/eliminar/`

#### 6. RecomendacionesView
```python
class RecomendacionesView(LoginRequiredMixin, ListView):
    model = Recomendacion
    template_name = 'libros/recomendaciones.html'
    context_object_name = 'recomendaciones'
    paginate_by = 12
    
    def get_queryset(self):
        # Filtrado por libro, autor, motivo, etiquetas
        return queryset
```
**URL:** `/recomendaciones/`  
**Autenticación:** Requerida

### Vistas API (ViewSets)

#### 1. LibroViewSet
```python
class LibroViewSet(ModelViewSet):
    queryset = Libro.objects.all()
    serializer_class = LibroReadSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    pagination_class = LibroPagination
    
    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return LibroWriteSerializer
        return LibroReadSerializer
```
**Endpoints:**
- `GET /api/libros/` - Listar (con paginación)
- `POST /api/libros/` - Crear
- `GET /api/libros/<id>/` - Detalle
- `PUT/PATCH /api/libros/<id>/` - Actualizar
- `DELETE /api/libros/<id>/` - Eliminar

#### 2. AutorViewSet
```python
class AutorViewSet(ModelViewSet):
    queryset = Autor.objects.all()
    serializer_class = AutorReadSerializer
    
    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return AutorWriteSerializer
        return AutorReadSerializer
```

#### 3. GeneroViewSet
```python
class GeneroViewSet(ModelViewSet):
    queryset = Genero.objects.all()
    serializer_class = GeneroSerializer
```

### Mixins y Utilitarios

#### EsBibliotecarioMixin
```python
class EsBibliotecarioMixin(UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_authenticated and \
               self.request.user.groups.filter(name='AdminBibliotecario').exists()
    
    def handle_no_permission(self):
        return redirect('usuarios:acceso_denegado')
```

#### BibliotecarioContextMixin
```python
class BibliotecarioContextMixin:
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.user.is_authenticated:
            context['es_bibliotecario'] = self.request.user.groups.filter(
                name='AdminBibliotecario'
            ).exists()
        else:
            context['es_bibliotecario'] = False
        return context
```

---

## Frontend - Templates HTML

### Diseño General

**Colores principales:**
- Background: `linear-gradient(135deg, #f3e5f5 0%, #e3f2fd 100%)`
- Primario: `#2196f3`
- Secundario: `#9c27b0`
- Éxito: `#4caf50`
- Peligro: `#f44336`

**Tipografía:**
- Fuente: `'Segoe UI', Tahoma, Geneva, Verdana, sans-serif`
- Títulos: `32px, bold`
- Subtítulos: `16px, medium`
- Cuerpo: `14-15px, regular`

### Componentes Comunes

#### 1. Sidebar Navegación
```html
<div class="sidebar" id="sidebar">
    <div class="sidebar-header">
        <div class="logo">
            <!-- Logo con cuadrados de colores -->
        </div>
        <button class="toggle-sidebar" id="toggleSidebar">☰</button>
    </div>
    <ul class="nav-menu">
        <!-- Enlaces de navegación -->
    </ul>
    <div class="user-profile">
        <!-- Información del usuario -->
    </div>
</div>
```

**Características:**
- Colapsable (botón hamburguesa)
- Estado guardado en localStorage
- Ancho: 280px expandido, 80px colapsado
- Transiciones suaves CSS

#### 2. Card de Estadísticas
```html
<div class="stat-card">
    <div class="stat-icon">📚</div>
    <div class="stat-label">Total Libros</div>
    <div class="stat-value">{{ total_libros }}</div>
</div>
```

#### 3. Tabla de Datos
```html
<div class="table-container">
    <table class="table">
        <thead>
            <tr>
                <th>Portada</th>
                <th>Título</th>
                <th>Autor</th>
                <!-- Más columnas -->
            </tr>
        </thead>
        <tbody>
            {% for item in items %}
            <!-- Filas -->
            {% endfor %}
        </tbody>
    </table>
</div>
```

#### 4. Sistema de Calificación (Estrellas)
```html
<div class="rating-component">
    <div class="rating-stars">
        <!-- 5 botones de estrella SVG -->
    </div>
    <div class="rating-stats">
        <span class="average">{{ promedio_calificacion|floatformat:1 }}</span>
        <span class="votes">({{ total_votos }} votos)</span>
    </div>
</div>
```

**JavaScript:**
```javascript
function enviarCalificacion(puntaje) {
    fetch(`/libro/${libroId}/calificar/`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
        body: `puntaje=${puntaje}`
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            actualizarInterfaz(data);
        }
    });
}
```

#### 5. Paginación
```html
<nav aria-label="Navegación de páginas">
    <ul class="pagination justify-content-center">
        {% if page_obj.has_previous %}
            <li class="page-item">
                <a class="page-link" href="?page={{ page_obj.previous_page_number }}">
                    ← Anterior
                </a>
            </li>
        {% endif %}
        <!-- Números de página -->
        {% if page_obj.has_next %}
            <li class="page-item">
                <a class="page-link" href="?page={{ page_obj.next_page_number }}">
                    Siguiente →
                </a>
            </li>
        {% endif %}
    </ul>
</nav>
```

### Páginas Principales

#### 1. Dashboard (`dashboard.html`)
**Componentes:**
- Box de bienvenida personalizado
- Grid de estadísticas (Libros, Autores, Géneros, Calificaciones)
- Sección de gráficos de análisis
- Lista de libros mejor calificados (con auto-refresh)
- Sidebar colapsable

**JavaScript:**
- Auto-refresh cada 30 segundos
- Actualización on tab focus
- Escucha eventos de calificación guardada
- Paginación AJAX para libros mejor calificados

#### 2. Lista de Libros (`lista_libros.html`)
**Características:**
- Búsqueda en tiempo real
- Paginación (10 por página)
- Tabla responsive
- Botones de acción: Ver, Descargar, Editar, Eliminar
- Botón "Añadir Libro" (solo admin)

**Filtros:**
- Por título
- Por autor
- Por ISBN
- Por género

#### 3. Detalle de Libro (`detalle_libro.html`)
**Secciones:**
- Información básica (portada, título, autor)
- Sistema de calificación interactivo
- Descripción
- Metadatos (editorial, ISBN, idioma, páginas, géneros)
- Botones de acción (Descargar, Editar, Eliminar)
- Recomendaciones de la comunidad
- Enlaces relacionados

#### 4. Recomendaciones (`recomendaciones.html`)
**Características:**
- Grid de tarjetas de recomendaciones
- Filtros por etiquetas
- Búsqueda avanzada
- Sistema de votación (👍/👎)
- Información del recomendador
- Paginación (12 por página)

**JavaScript:**
```javascript
function votar(recomendacionId, esPositivo) {
    fetch(`/recomendaciones/${recomendacionId}/votar/`, {
        method: 'POST',
        body: `positivo=${esPositivo}`
    })
    .then(response => response.json())
    .then(data => {
        actualizarContadores(data);
        actualizarEstadoVisual(data);
    });
}
```

### Formularios

Todos los formularios incluyen:
- Validación HTML5 y Django
- Campos requeridos marcados con `*`
- Mensajes de error claros
- Estilos consistentes con Bootstrap + CSS personalizado
- Botones de acción (Guardar, Cancelar)

**Ejemplo (Formulario Libro):**
```html
<form method="post" enctype="multipart/form-data">
    {% csrf_token %}
    <div class="form-group">
        <label class="form-label">
            Título <span class="required-field">*</span>
        </label>
        {{ form.titulo }}
        {% if form.titulo.errors %}
            <div class="error-message">{{ form.titulo.errors }}</div>
        {% endif %}
    </div>
    <!-- Más campos -->
</form>
```

---

## API REST

### Autenticación

**Endpoint:** `POST /api/token/`
```json
Request:
{
    "username": "bibliotecario",
    "password": "password123"
}

Response:
{
    "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc...",
    "access": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

**Refresh Token:** `POST /api/token/refresh/`
```json
{
    "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

### Endpoints Principales

#### 1. Libros

**Listar libros:** `GET /api/libros/`
```json
Response:
{
    "count": 120,
    "next": "http://127.0.0.1:8000/api/libros/?page=2",
    "previous": null,
    "results": [
        {
            "id": 1,
            "titulo": "El Quijote",
            "fecha_emision": "1605-01-16",
            "descripcion": "Novela española...",
            "isbn": "9788467028360",
            "editorial": "Editorial Castalia",
            "idioma": "Español",
            "paginas": 1020,
            "pdf_url": "/media/libros/pdf/quijote.pdf",
            "imagen_portada": "/media/libros/portadas/quijote.jpg",
            "autor": "Miguel de Cervantes",
            "autor_id": 1,
            "generos": ["Novela", "Clásico"],
            "generos_id": [1, 2],
            "usuario_subio": "bibliotecario"
        }
    ]
}
```

**Filtros:**
- `?autor_id=1` - Libros de un autor
- `?q=palabra` - Búsqueda por título
- `?page_size=20` - Tamaño de página
- `?page=2` - Número de página

**Crear libro:** `POST /api/libros/`
```json
{
    "titulo": "Nuevo Libro",
    "fecha_emision": "2024-01-15",
    "descripcion": "Descripción...",
    "isbn": "1234567890123",
    "editorial": "Editorial",
    "idioma": "Español",
    "paginas": 300,
    "autor_id": 1,
    "generos_id": [1, 2]
}
```
**Nota:** Archivos PDF y portadas se envían como `multipart/form-data`

#### 2. Autores

**Listar:** `GET /api/autores/`
```json
[
    {
        "id": 1,
        "nombre": "Miguel de Cervantes",
        "nacionalidad": "Española",
        "biografia": "Escritor español...",
        "foto": "/media/autores/cervantes.jpg",
        "total_libros": 5
    }
]
```

#### 3. Géneros

**Listar:** `GET /api/generos/`
```json
[
    {
        "id": 1,
        "nombre": "Novela"
    },
    {
        "id": 2,
        "nombre": "Ciencia Ficción"
    }
]
```

#### 4. Análisis

**Endpoint:** `GET /api/analisis/`
```json
{
    "promedios_por_genero": {
        "Novela": 4.2,
        "Ciencia Ficción": 4.5
    },
    "libros_recomendados": [
        {
            "titulo": "Libro A",
            "promedio": 4.8
        }
    ],
    "promedios_por_autor": {
        "Autor X": 4.3
    }
}
```

#### 5. Libros Mejor Calificados

**Endpoint:** `GET /api/libros-mejor-calificados/`
```json
{
    "libros": [
        {
            "id": 1,
            "titulo": "Mejor Libro",
            "autor_nombre": "Autor",
            "promedio_cal": 4.8,
            "num_calificaciones": 25,
            "imagen_portada": "/media/libros/portadas/libro.jpg"
        }
    ],
    "has_previous": false,
    "has_next": true,
    "current_page": 1,
    "num_pages": 3,
    "total_count": 45
}
```

**Paginación:** 5 libros por página

### Headers Requeridos

Para endpoints que requieren autenticación:
```
Authorization: Bearer <access_token>
Content-Type: application/json
```

---

## Base de Datos

### Esquema Relacional

```
User (Django)
├── Libr (ForeignKey)
├── Calificación (ForeignKey)
├── Reseña (ForeignKey)
├── Descarga (ForeignKey)
├── Recomendacion (ForeignKey)
└── VotoRecomendacion (ForeignKey)

Autor
└── Libro (OneToMany)

Libro
├── Autor (ForeignKey)
├── Genero (ManyToMany)
├── Calificación (OneToMany)
├── Reseña (OneToMany)
├── Descarga (OneToMany)
└── Recomendacion (OneToMany)

Genero
└── Libro (ManyToMany)

Calificación
└── Libro (ForeignKey)

Reseña
└── Libro (ForeignKey)

Descarga
└── Libro (ForeignKey)

Etiqueta
└── Recomendacion (ManyToMany)

Recomendacion
├── Libro (ForeignKey)
├── Usuario (ForeignKey)
├── Etiqueta (ManyToMany)
└── VotoRecomendacion (OneToMany)

VotoRecomendacion
├── Recomendacion (ForeignKey)
└── Usuario (ForeignKey)
```

### Índices Optimizados

```python
# Descarga
Index(fields=['usuario', '-fecha'])

# Recomendacion
Index(fields=['libro', '-votos_positivos'])
Index(fields=['usuario', '-fecha'])
```

### Constraints

```python
# Calificación
unique_together = ('libro', 'usuario')

# VotoRecomendacion
unique_together = ('recomendacion', 'usuario')

# Libro
isbn: unique=True
```

---

## Seguridad y Autenticación

### Grupos de Usuarios

1. **AdminBibliotecario**
   - Puede crear, editar, eliminar libros y autores
   - Acceso al panel de administración Django
   - Gestión de usuarios

2. **Lector**
   - Puede ver todos los contenidos públicos
   - Puede calificar libros
   - Puede crear recomendaciones
   - Puede votar recomendaciones
   - Puede descargar libros

### Permisos por Vista

```python
# Acceso público
- Dashboard (/)
- Lista de libros (/libros/)
- Detalle de libro (/libro/<id>/)
- API listado (GET /api/libros/)

# Autenticación requerida
- Recomendaciones (/recomendaciones/)
- Calificar libro
- Votar recomendación
- Crear recomendación

# Solo bibliotecarios
- Crear/editar/eliminar libros
- Crear/editar/eliminar autores
- Panel de admin Django
```

### CSRF Protection

Todos los formularios incluyen `{% csrf_token %}`

Para APIs con `@csrf_exempt`:
- Endpoints AJAX específicos
- Validación manual de sesión
- Logs de auditoría

### Validaciones

**Backend:**
- Django forms validation
- Model validation (validators)
- Unique constraints
- Foreign key integrity

**Frontend:**
- HTML5 validation
- JavaScript validation
- Mensajes de error claros

---

## Funcionalidades Principales

### 1. Gestión de Libros

**Crear:**
1. Autenticarse como bibliotecario
2. Acceder a `/libro/nuevo/`
3. Llenar formulario (título, autor, géneros, PDF, portada)
4. Guardar

**Editar:**
1. Ir a detalle del libro
2. Clic en "Editar Libro"
3. Modificar campos
4. Guardar cambios

**Eliminar:**
1. Clic en "Eliminar"
2. Confirmar eliminación
3. El libro y sus relaciones se eliminan en cascade

### 2. Calificación de Libros

**Proceso:**
1. Ir a detalle del libro
2. Clic en estrella deseada (1-5)
3. La calificación se guarda automáticamente
4. El promedio se actualiza en tiempo real
5. Se refleja en dashboard automáticamente

**Características:**
- Un usuario = una calificación por libro
- Puntaje 0 para eliminar calificación
- Actualización automática en dashboard

### 3. Sistema de Recomendaciones

**Crear recomendación:**
1. Ir a `/recomendaciones/`
2. Clic en "Nueva Recomendación"
3. Seleccionar libro
4. Escribir motivo
5. Seleccionar etiquetas (opcional)
6. Guardar

**Votar:**
1. Ver recomendación
2. Clic en 👍 o 👎
3. El voto se registra
4. Los contadores se actualizan
5. Re-click en el mismo botón = eliminar voto
6. Click en botón diferente = cambiar voto

**Ordenamiento:**
- Por votos positivos (desc)
- Por fecha (desc)

### 4. Descargas

**Registro:**
1. Usuario autenticado hace clic en "Descargar PDF"
2. El archivo se descarga
3. Se registra en BD automáticamente
4. Aparece en "/descargas/"

**Tracking:**
- Historial completo por usuario
- Búsqueda por título/autor
- Paginación (15 por página)

### 5. Análisis de Datos

**Dashboard:**
- Estadísticas generales
- Gráficos PNG generados con matplotlib
- Top 10 libros mejor calificados
- Auto-refresh cada 30 segundos

**API:**
- Promedios por género/autor
- Libros recomendados (≥ 4.5)
- Exportación CSV

---

## Despliegue

### Requisitos del Sistema

- Python 3.11+
- PostgreSQL 15+
- Memoria: Mínimo 2GB RAM
- Espacio: 1GB+ para media files

### Configuración

**1. Variables de Entorno:**
```bash
# settings.py
SECRET_KEY = os.environ.get('SECRET_KEY')
DEBUG = os.environ.get('DEBUG', 'False') == 'True'
ALLOWED_HOSTS = os.environ.get('ALLOWED_HOSTS', '').split(',')
```

**2. Base de Datos:**
```bash
python manage.py migrate
python manage.py createsuperuser
python crear_usuarios_admin.py
```

**3. Archivos Estáticos:**
```bash
python manage.py collectstatic
```

**4. Scripts de Datos:**
```bash
python make_proyecto.py
python generar_resenas.py
```

### Nginx + Gunicorn

**Gunicorn:**
```bash
gunicorn biblioteca_virtual.wsgi:application \
  --bind 0.0.0.0:8000 \
  --workers 3 \
  --timeout 120
```

**Nginx:**
```nginx
server {
    listen 80;
    server_name biblioteca.example.com;
    
    location /media/ {
        alias /path/to/media/;
    }
    
    location /static/ {
        alias /path/to/static/;
    }
    
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### Docker (Opcional)

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["gunicorn", "biblioteca_virtual.wsgi:application"]
```

---

## Testing

### Tests Unitarios

```bash
python manage.py test libros
python manage.py test usuarios
```

### Tests de Integración

```bash
python manage.py test --pattern="integration*"
```

### Pruebas Manuales

1. **Libros:** Crear, editar, eliminar, buscar, filtrar
2. **Calificaciones:** Calificar, eliminar, actualizar
3. **Recomendaciones:** Crear, votar, filtrar, buscar
4. **Descargas:** Descargar, ver historial
5. **Permisos:** Verificar acceso restringido

---

## Mantenimiento

### Backup

```bash
# Base de datos
pg_dump biblioteca_db > backup_$(date +%Y%m%d).sql

# Media files
tar -czf media_backup_$(date +%Y%m%d).tar.gz media/
```

### Logs

**Ubicación:** `/var/log/gunicorn/`
**Rotación:** Diaria
**Retención:** 30 días

### Actualizaciones

```bash
git pull origin main
pip install -r requirements.txt
python manage.py migrate
python manage.py collectstatic --noinput
sudo systemctl restart gunicorn
```

---

## Contacto y Soporte
  
**Proyecto:** Programa Final de Programación IV  
**Universidad:** Universidad Tecnológica

**Recursos:**
- Documentación Django: https://docs.djangoproject.com/
- Django REST Framework: https://www.django-rest-framework.org/
- Bootstrap: https://getbootstrap.com/

---

## Licencia

Este proyecto es de código abierto para fines educativos.

**Herramientas utilizadas (todas open source):**
- Python (PSF License)
- Django (BSD)
- PostgreSQL (PostgreSQL License)
- Pandas, matplotlib, seaborn (BSD)
- Bootstrap (MIT)
- Simple JWT (MIT)

---

**Fin de la Documentación Técnica**

