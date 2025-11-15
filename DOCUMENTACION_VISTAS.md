# Documentación Completa de Vistas - Biblioteca Virtual

**Proyecto:** Biblioteca Virtual  
**Materia:** Programación IV  
**Universidad:** UNINORTE  
**Profesor:** Moisés Villalba  
**Integrantes:** Camila Benitez, Marian Romero, Milagros Acosta, Nilsa Palacios, Ana

---

## Tabla de Contenidos

1. [Introducción](#introducción)
2. [Vistas Basadas en Clases (CBV) - Libros](#vistas-basadas-en-clases-cbv---libros)
3. [Vistas Basadas en Funciones (FBV) - Libros](#vistas-basadas-en-funciones-fbv---libros)
4. [ViewSets de Django REST Framework](#viewsets-de-django-rest-framework)
5. [Vistas de Usuarios](#vistas-de-usuarios)
6. [Mixins y Clases Auxiliares](#mixins-y-clases-auxiliares)

---

## Introducción

Este proyecto utiliza Django como framework principal, implementando tanto vistas basadas en clases (Class-Based Views) como vistas basadas en funciones (Function-Based Views). Además, utiliza Django REST Framework para la creación de APIs RESTful.

**Total de Vistas:** 31 vistas
- 14 Vistas basadas en clases (CBV) en `libros`
- 8 Vistas basadas en funciones (FBV) en `libros`
- 5 ViewSets de DRF
- 4 Vistas basadas en clases (CBV) en `usuarios`

---

## Vistas Basadas en Clases (CBV) - Libros

### 1. DashboardView

**Ubicación:** `biblioteca_virtual/libros/views.py`  
**Tipo:** `TemplateView`  
**URL:** `/` (raíz del sitio)  
**Nombre de URL:** `libros:dashboard`  
**Template:** `libros/dashboard.html`  
**Mixins:** `BibliotecarioContextMixin`

#### Descripción
Vista principal del panel de control que muestra estadísticas generales de la biblioteca virtual. Es la página de inicio para usuarios autenticados.

#### Funcionalidad
- Muestra estadísticas generales:
  - Total de libros en el sistema
  - Total de autores registrados
  - Total de géneros disponibles
  - Total de calificaciones realizadas
- Presenta los Top 5:
  - Géneros más populares (por cantidad de libros)
  - Autores más prolíficos (por cantidad de libros)
  - Libros mejor calificados (por promedio de calificaciones)
- Calcula y muestra el promedio general de calificaciones
- Verifica la existencia de gráficos de análisis generados y los incluye en el contexto si están disponibles

#### Métodos Sobrescritos
- `get_context_data(**kwargs)`: Agrega todas las estadísticas al contexto del template

#### Variables de Contexto
- `total_libros`: Número total de libros
- `total_autores`: Número total de autores
- `total_generos`: Número total de géneros
- `total_calificaciones`: Número total de calificaciones
- `generos_populares`: QuerySet con los 5 géneros más populares
- `autores_populares`: QuerySet con los 5 autores más populares
- `promedio_calificaciones`: Diccionario con el promedio calculado
- `libros_mejor_calificados`: QuerySet con los 5 libros mejor calificados
- `grafico_promedios`: URL del gráfico de promedios por género (si existe)
- `grafico_distribucion`: URL del gráfico de distribución de puntajes (si existe)
- `grafico_recomendados`: URL del gráfico de libros recomendados (si existe)

---

### 2. ListaLibrosView

**Ubicación:** `biblioteca_virtual/libros/views.py`  
**Tipo:** `ListView`  
**URL:** `/libros/`  
**Nombre de URL:** `libros:lista`  
**Template:** `libros/lista_libros.html`  
**Modelo:** `Libro`  
**Mixins:** `BibliotecarioContextMixin`  
**Paginación:** 10 libros por página

#### Descripción
Vista que muestra una lista paginada de todos los libros disponibles en el sistema con funcionalidad de búsqueda avanzada.

#### Funcionalidad
- Lista todos los libros con paginación (10 por página)
- Permite búsqueda por múltiples criterios:
  - Título (búsqueda parcial, insensible a mayúsculas/minúsculas)
  - ISBN (búsqueda parcial)
  - Autor (búsqueda por nombre, insensible a mayúsculas/minúsculas)
  - Género (búsqueda por nombre de género)
- Verifica la existencia física de los archivos PDF para cada libro
- Optimiza las consultas usando `select_related` y `prefetch_related`

#### Métodos Sobrescritos
- `get_queryset()`: Filtra los libros según el parámetro de búsqueda `q` usando Q objects
- `get_context_data(**kwargs)`: Agrega la verificación de existencia de PDFs y el término de búsqueda al contexto

#### Variables de Contexto
- `libros`: QuerySet paginado de libros
- `query`: Término de búsqueda utilizado
- `is_paginated`: Booleano que indica si hay paginación
- `page_obj`: Objeto de página para navegación
- Cada libro tiene `pdf_exists`: Booleano que indica si el archivo PDF existe físicamente

---

### 3. DetalleLibroView

**Ubicación:** `biblioteca_virtual/libros/views.py`  
**Tipo:** `DetailView`  
**URL:** `/libro/<int:pk>/`  
**Nombre de URL:** `libros:detalle`  
**Template:** `libros/detalle_libro.html`  
**Modelo:** `Libro`  
**Mixins:** `BibliotecarioContextMixin`

#### Descripción
Vista que muestra los detalles completos de un libro específico, incluyendo calificaciones, recomendaciones y estadísticas.

#### Funcionalidad
- Muestra información completa del libro:
  - Título, autor, ISBN, editorial, idioma
  - Fecha de emisión, número de páginas
  - Descripción completa
  - Portada del libro (si existe)
  - Enlace para descargar el PDF
- Calcula estadísticas de calificaciones:
  - Promedio de calificaciones
  - Total de votos recibidos
- Muestra la calificación del usuario actual (si está autenticado)
- Lista las 5 recomendaciones más votadas para ese libro
- Verifica la existencia física del archivo PDF
- Muestra los votos del usuario actual sobre las recomendaciones

#### Métodos Sobrescritos
- `get_context_data(**kwargs)`: Agrega estadísticas de calificaciones, recomendaciones y votos del usuario

#### Variables de Contexto
- `libro`: Instancia del modelo Libro
- `libro.pdf_exists`: Booleano que indica si el PDF existe
- `total_votos`: Número total de calificaciones
- `promedio_calificacion`: Promedio redondeado a 2 decimales
- `calificacion_usuario`: Calificación del usuario actual (None si no ha calificado)
- `recomendaciones_libro`: Lista de las 5 recomendaciones más votadas
- `mis_votos_libro`: Diccionario con los votos del usuario sobre recomendaciones
- `mis_votos_libro_json`: JSON stringificado de los votos del usuario

---

### 4. CrearLibroView

**Ubicación:** `biblioteca_virtual/libros/views.py`  
**Tipo:** `CreateView`  
**URL:** `/libro/nuevo/`  
**Nombre de URL:** `libros:crear`  
**Template:** `libros/libro_form.html`  
**Modelo:** `Libro`  
**Formulario:** `LibroForm`  
**Mixins:** `EsBibliotecarioMixin`

#### Descripción
Vista para crear un nuevo libro en el sistema. Solo accesible para usuarios con rol de bibliotecario.

#### Funcionalidad
- Permite crear un nuevo libro con todos sus datos:
  - Información básica (título, descripción, ISBN, etc.)
  - Asociación con autor y géneros
  - Subida de archivo PDF
  - Subida de imagen de portada
- Valida los archivos según las restricciones:
  - PDF: máximo 50MB, solo formato PDF
  - Imagen: máximo 5MB, formatos JPG, JPEG, PNG, WEBP
- Asigna automáticamente el usuario que subió el libro
- Redirige al detalle del libro después de crearlo exitosamente

#### Restricciones de Permisos
- Solo usuarios del grupo `AdminBibliotecario` pueden acceder
- Requiere autenticación

---

### 5. ActualizarLibroView

**Ubicación:** `biblioteca_virtual/libros/views.py`  
**Tipo:** `UpdateView`  
**URL:** `/libro/<int:pk>/editar/`  
**Nombre de URL:** `libros:editar`  
**Template:** `libros/libro_form.html`  
**Modelo:** `Libro`  
**Formulario:** `LibroForm`  
**Mixins:** `EsBibliotecarioMixin`

#### Descripción
Vista para editar un libro existente. Solo accesible para bibliotecarios.

#### Funcionalidad
- Permite modificar todos los campos de un libro existente
- Mantiene las validaciones de archivos
- Permite actualizar el PDF y la portada si es necesario
- Preserva la relación con el usuario que subió originalmente el libro

#### Restricciones de Permisos
- Solo usuarios del grupo `AdminBibliotecario` pueden acceder
- Requiere autenticación

---

### 6. EliminarLibroView

**Ubicación:** `biblioteca_virtual/libros/views.py`  
**Tipo:** `DeleteView`  
**URL:** `/libro/<int:pk>/eliminar/`  
**Nombre de URL:** `libros:eliminar`  
**Template:** `libros/libro_confirm_delete.html`  
**Modelo:** `Libro`  
**Mixins:** `EsBibliotecarioMixin`

#### Descripción
Vista para eliminar un libro del sistema. Solo accesible para bibliotecarios.

#### Funcionalidad
- Muestra una confirmación antes de eliminar
- Elimina el libro y sus relaciones (cascada)
- Elimina los archivos físicos asociados (PDF y portada)
- Redirige a la lista de libros después de eliminar

#### Restricciones de Permisos
- Solo usuarios del grupo `AdminBibliotecario` pueden acceder
- Requiere autenticación

---

### 7. ListaAutoresView

**Ubicación:** `biblioteca_virtual/libros/views.py`  
**Tipo:** `ListView`  
**URL:** `/autores/`  
**Nombre de URL:** `libros:lista_autores`  
**Template:** `libros/lista_autores.html`  
**Modelo:** `Autor`  
**Mixins:** `BibliotecarioContextMixin`

#### Descripción
Vista que lista todos los autores registrados en el sistema.

#### Funcionalidad
- Muestra todos los autores con su información básica
- Incluye foto del autor (si existe)
- Muestra la cantidad de libros de cada autor
- Permite navegar a los detalles de cada autor

---

### 8. CrearAutorView

**Ubicación:** `biblioteca_virtual/libros/views.py`  
**Tipo:** `CreateView`  
**URL:** `/autor/nuevo/`  
**Nombre de URL:** `libros:crear_autor`  
**Template:** `libros/autor_form.html`  
**Modelo:** `Autor`  
**Formulario:** `AutorForm`  
**Mixins:** `EsBibliotecarioMixin`

#### Descripción
Vista para crear un nuevo autor en el sistema.

#### Funcionalidad
- Permite registrar un nuevo autor con:
  - Nombre, nacionalidad, biografía
  - Foto del autor (opcional, máximo 5MB)
- Valida la imagen según las restricciones establecidas

---

### 9. ActualizarAutorView

**Ubicación:** `biblioteca_virtual/libros/views.py`  
**Tipo:** `UpdateView`  
**URL:** `/autor/<int:pk>/editar/`  
**Nombre de URL:** `libros:editar_autor`  
**Template:** `libros/autor_form.html`  
**Modelo:** `Autor`  
**Formulario:** `AutorForm`  
**Mixins:** `EsBibliotecarioMixin`

#### Descripción
Vista para editar la información de un autor existente.

---

### 10. EliminarAutorView

**Ubicación:** `biblioteca_virtual/libros/views.py`  
**Tipo:** `DeleteView`  
**URL:** `/autor/<int:pk>/eliminar/`  
**Nombre de URL:** `libros:eliminar_autor`  
**Template:** `libros/autor_confirm_delete.html`  
**Modelo:** `Autor`  
**Mixins:** `EsBibliotecarioMixin`

#### Descripción
Vista para eliminar un autor del sistema.

#### Advertencia
Eliminar un autor puede afectar los libros asociados dependiendo de la configuración de `on_delete` en el modelo.

---

### 11. ListaDescargasView

**Ubicación:** `biblioteca_virtual/libros/views.py`  
**Tipo:** `ListView`  
**URL:** `/descargas/`  
**Nombre de URL:** `libros:descargas`  
**Template:** `libros/lista_descargas.html`  
**Modelo:** `Descarga`  
**Mixins:** `LoginRequiredMixin`

#### Descripción
Vista que muestra el historial de descargas del usuario actual.

#### Funcionalidad
- Lista todos los libros que el usuario ha descargado
- Muestra la fecha y hora de cada descarga
- Filtra automáticamente solo las descargas del usuario logueado
- Permite acceder nuevamente a los libros descargados

---

### 12. RecomendacionesView

**Ubicación:** `biblioteca_virtual/libros/views.py`  
**Tipo:** `TemplateView` o `ListView`  
**URL:** `/recomendaciones/`  
**Nombre de URL:** `libros:recomendaciones`  
**Template:** `libros/recomendaciones.html`  
**Mixins:** `BibliotecarioContextMixin`

#### Descripción
Vista que muestra las recomendaciones de la comunidad.

#### Funcionalidad
- Muestra todas las recomendaciones realizadas por usuarios
- Ordena por popularidad (votos positivos) y fecha
- Permite filtrar por libro o usuario
- Muestra las etiquetas temáticas de cada recomendación
- Permite votar las recomendaciones (si está autenticado)

---

### 13. CrearRecomendacionView

**Ubicación:** `biblioteca_virtual/libros/views.py`  
**Tipo:** `CreateView`  
**URL:** `/recomendacion/nueva/`  
**Nombre de URL:** `libros:crear_recomendacion`  
**Template:** `libros/recomendacion_form.html`  
**Modelo:** `Recomendacion`  
**Formulario:** `RecomendacionForm`  
**Mixins:** `LoginRequiredMixin`

#### Descripción
Vista para que los usuarios creen recomendaciones sobre libros.

#### Funcionalidad
- Permite a los usuarios recomendar un libro
- Solicita una explicación del por qué recomienda el libro
- Permite asociar etiquetas temáticas
- Asigna automáticamente el usuario que crea la recomendación

---

### 14. SobreNosotrosView

**Ubicación:** `biblioteca_virtual/libros/views.py`  
**Tipo:** `TemplateView`  
**URL:** `/sobre-nosotros/`  
**Nombre de URL:** `libros:sobre_nosotros`  
**Template:** `libros/sobre_nosotros.html`  
**Mixins:** `BibliotecarioContextMixin`

#### Descripción
Vista estática que muestra información sobre el proyecto y el equipo de desarrollo.

#### Funcionalidad
- Muestra información sobre el proyecto:
  - Misión y valores
  - Características principales
  - Stack tecnológico utilizado
- Presenta información del equipo:
  - Materia: Programación IV
  - Profesor: Moisés Villalba
  - Lista de integrantes del grupo

---

## Vistas Basadas en Funciones (FBV) - Libros

### 15. descargar_libro

**Ubicación:** `biblioteca_virtual/libros/views.py`  
**Tipo:** Función  
**URL:** `/libro/<int:libro_id>/descargar/`  
**Nombre de URL:** `libros:descargar`  
**Método HTTP:** GET  
**Permisos:** Requiere autenticación

#### Descripción
Función que permite descargar el archivo PDF de un libro y registra la descarga en el sistema.

#### Funcionalidad
- Verifica que el usuario esté autenticado
- Busca el libro por ID
- Verifica que el archivo PDF exista físicamente
- Genera una respuesta de descarga usando `FileResponse`
- Registra la descarga en la base de datos asociada al usuario y libro
- Establece el nombre del archivo para la descarga
- Maneja errores si el libro no existe o el archivo no está disponible

#### Parámetros
- `request`: Objeto HttpRequest
- `libro_id`: ID del libro a descargar

#### Respuesta
- `FileResponse`: Archivo PDF para descarga
- `HttpResponse` con error 404: Si el libro no existe
- `HttpResponse` con error 403: Si el usuario no está autenticado

---

### 16. guardar_calificacion

**Ubicación:** `biblioteca_virtual/libros/views.py`  
**Tipo:** Función  
**URL:** `/libro/<int:libro_id>/calificar/`  
**Nombre de URL:** `libros:guardar_calificacion`  
**Método HTTP:** POST  
**Permisos:** Requiere autenticación  
**Decorador:** `@csrf_exempt`

#### Descripción
Endpoint AJAX que permite a los usuarios calificar un libro con un puntaje de 1 a 5 estrellas.

#### Funcionalidad
- Verifica que el usuario esté autenticado
- Valida que la petición sea POST
- Obtiene el libro por ID
- Extrae el puntaje del POST (debe estar entre 1 y 5)
- Crea o actualiza la calificación del usuario para ese libro
- Calcula el nuevo promedio después de guardar
- Retorna una respuesta JSON con el resultado

#### Parámetros POST
- `puntaje`: Entero entre 1 y 5

#### Respuesta JSON
```json
{
    "success": true,
    "puntaje": 5,
    "promedio": 4.5,
    "total_votos": 10
}
```

#### Logging
Registra información sobre las llamadas a esta función para debugging.

---

### 17. registrar_descarga

**Ubicación:** `biblioteca_virtual/libros/views.py`  
**Tipo:** Función  
**URL:** `/api/registrar-descarga/`  
**Método HTTP:** POST  
**Permisos:** Requiere autenticación  
**Decorador:** `@api_view(['POST'])`, `@permission_classes([IsAuthenticated])`

#### Descripción
Endpoint API REST que registra una descarga cuando el usuario descarga un libro.

#### Funcionalidad
- Verifica la autenticación mediante token JWT
- Obtiene el ID del libro desde el body de la petición
- Crea un registro de descarga asociado al usuario y libro
- Retorna una respuesta JSON con los detalles de la descarga

#### Body de la Petición
```json
{
    "libro_id": 1
}
```

#### Respuesta
- `201 Created`: Descarga registrada exitosamente
- `400 Bad Request`: Si falta el libro_id
- `404 Not Found`: Si el libro no existe

---

### 18. votar_recomendacion

**Ubicación:** `biblioteca_virtual/libros/views.py`  
**Tipo:** Función  
**URL:** `/recomendacion/<int:recomendacion_id>/votar/`  
**Nombre de URL:** `libros:votar_recomendacion`  
**Método HTTP:** POST  
**Permisos:** Requiere autenticación  
**Decorador:** `@csrf_exempt`

#### Descripción
Endpoint AJAX que permite a los usuarios votar positiva o negativamente una recomendación.

#### Funcionalidad
- Verifica que el usuario esté autenticado
- Obtiene la recomendación por ID
- Extrae el tipo de voto desde el POST (`positivo`: true/false)
- Crea o actualiza el voto del usuario
- Actualiza el contador de votos positivos de la recomendación
- Retorna una respuesta JSON con el estado del voto

#### Parámetros POST
- `positivo`: Booleano (true para voto positivo, false para negativo)

#### Respuesta JSON
```json
{
    "success": true,
    "voto_actual": true,
    "votos_positivos": 15
}
```

---

### 19. analisis_view

**Ubicación:** `biblioteca_virtual/libros/views.py`  
**Tipo:** Función  
**URL:** `/api/analisis/`  
**Método HTTP:** GET  
**Permisos:** Autenticación opcional  
**Decorador:** `@api_view(['GET'])`

#### Descripción
Endpoint API que proporciona análisis estadísticos de las calificaciones en el sistema.

#### Funcionalidad
- Obtiene todas las calificaciones del sistema
- Calcula promedios por género
- Calcula promedios por autor
- Identifica libros recomendados por género (puntaje >= 4.5)
- Genera gráficos usando matplotlib:
  - Gráfico de barras: Promedio por género
  - Gráfico de barras: Promedio por autor
- Convierte los gráficos a base64 para inclusión en JSON
- Genera un archivo CSV con los datos de calificaciones
- Retorna todos los datos en formato JSON

#### Respuesta JSON
```json
{
    "total_calificaciones": 150,
    "promedio_por_genero": {
        "Ficción": 4.2,
        "Ciencia": 4.5
    },
    "promedio_por_autor": {
        "Autor 1": 4.3
    },
    "recomendados_por_genero": {
        "Ficción": ["Libro 1", "Libro 2"]
    },
    "grafico_genero_base64": "data:image/png;base64,...",
    "grafico_autor_base64": "data:image/png;base64,...",
    "csv_path": "/path/to/calificaciones.csv"
}
```

---

### 20. obtener_libros_mejor_calificados

**Ubicación:** `biblioteca_virtual/libros/views.py`  
**Tipo:** Función  
**URL:** `/api/libros-mejor-calificados/`  
**Método HTTP:** GET  
**Decorador:** `@csrf_exempt`

#### Descripción
Endpoint JSON que devuelve una lista paginada de los libros mejor calificados.

#### Funcionalidad
- Consulta los libros que tienen al menos una calificación
- Calcula el promedio de calificaciones para cada libro
- Ordena por promedio descendente y luego por cantidad de calificaciones
- Implementa paginación (5 libros por página)
- Retorna datos en formato JSON incluyendo información de paginación

#### Parámetros de Consulta
- `page`: Número de página (por defecto: 1)

#### Respuesta JSON
```json
{
    "libros": [
        {
            "id": 1,
            "titulo": "Libro Ejemplo",
            "autor": "Autor Ejemplo",
            "promedio": 4.8,
            "num_calificaciones": 25
        }
    ],
    "has_previous": false,
    "has_next": true,
    "current_page": 1,
    "num_pages": 5,
    "total_count": 23
}
```

---

### 21. registro_view

**Ubicación:** `biblioteca_virtual/libros/views.py`  
**Tipo:** Función  
**URL:** `/api/registro/`  
**Método HTTP:** POST  
**Decorador:** `@api_view(['POST'])`

#### Descripción
Endpoint API para registro de nuevos usuarios a través de la API REST.

#### Funcionalidad
- Valida los datos de registro usando un serializer
- Crea un nuevo usuario
- Crea un perfil asociado al usuario
- Retorna los datos del usuario creado

#### Body de la Petición
```json
{
    "username": "nuevo_usuario",
    "email": "usuario@ejemplo.com",
    "password": "password123",
    "password2": "password123"
}
```

---

## ViewSets de Django REST Framework

### 22. AutorViewSet

**Ubicación:** `biblioteca_virtual/libros/views.py`  
**Tipo:** `ModelViewSet`  
**URL Base:** `/api/autores/`  
**Permisos:** `IsAuthenticatedOrReadOnly`  
**Parsers:** `MultiPartParser`, `FormParser`, `JSONParser`

#### Descripción
ViewSet completo para CRUD de autores a través de la API REST.

#### Endpoints Automáticos
- `GET /api/autores/`: Lista todos los autores
- `POST /api/autores/`: Crea un nuevo autor
- `GET /api/autores/{id}/`: Obtiene un autor específico
- `PUT /api/autores/{id}/`: Actualiza completamente un autor
- `PATCH /api/autores/{id}/`: Actualiza parcialmente un autor
- `DELETE /api/autores/{id}/`: Elimina un autor

#### Funcionalidad Especial
- **Serializer dinámico**: Usa `AutorWriteSerializer` para crear/actualizar y `AutorReadSerializer` para lectura
- **Soporte multipart**: Permite subir fotos de autores usando `multipart/form-data`
- **Soporte JSON**: También acepta datos en formato JSON

---

### 23. GeneroViewSet

**Ubicación:** `biblioteca_virtual/libros/views.py`  
**Tipo:** `ModelViewSet`  
**URL Base:** `/api/generos/`  
**Permisos:** `IsAuthenticatedOrReadOnly`

#### Descripción
ViewSet completo para CRUD de géneros literarios.

#### Endpoints Automáticos
- `GET /api/generos/`: Lista todos los géneros
- `POST /api/generos/`: Crea un nuevo género
- `GET /api/generos/{id}/`: Obtiene un género específico
- `PUT /api/generos/{id}/`: Actualiza completamente un género
- `PATCH /api/generos/{id}/`: Actualiza parcialmente un género
- `DELETE /api/generos/{id}/`: Elimina un género

---

### 24. LibroViewSet

**Ubicación:** `biblioteca_virtual/libros/views.py`  
**Tipo:** `ModelViewSet`  
**URL Base:** `/api/libros/`  
**Permisos:** `IsAuthenticatedOrReadOnly`  
**Paginación:** `LibroPagination` (10 por página, máximo 100)

#### Descripción
ViewSet completo para CRUD de libros con funcionalidades avanzadas.

#### Endpoints Automáticos
- `GET /api/libros/`: Lista todos los libros (con filtros y paginación)
- `POST /api/libros/`: Crea un nuevo libro
- `GET /api/libros/{id}/`: Obtiene un libro específico
- `PUT /api/libros/{id}/`: Actualiza completamente un libro
- `PATCH /api/libros/{id}/`: Actualiza parcialmente un libro
- `DELETE /api/libros/{id}/`: Elimina un libro

#### Filtros Disponibles
- `?titulo=palabra` o `?q=palabra`: Búsqueda por título
- `?autor_id=1`: Filtra por autor
- `?genero_id=1`: Filtra por género

#### Acciones Personalizadas (Custom Actions)

##### a) `/api/libros/{id}/generos/` (POST)
Asigna géneros a un libro existente.

**Body:**
```json
{
    "generos_id": [1, 2, 3]
}
```

##### b) `/api/libros/{id}/pdf/` (POST)
Sube o actualiza el archivo PDF de un libro.

**Body:** `multipart/form-data` con campo `archivo`

##### c) `/api/libros/{id}/portada/` (POST)
Sube o actualiza la imagen de portada de un libro.

**Body:** `multipart/form-data` con campo `archivo`

##### d) `/api/libros/{id}/calificaciones/` (GET, POST)
- **GET**: Obtiene todas las calificaciones de un libro
- **POST**: Crea una nueva calificación para el libro

##### e) `/api/libros/{id}/promedio/` (GET)
Obtiene el promedio de calificaciones de un libro.

**Respuesta:**
```json
{
    "libro": 1,
    "promedio": 4.5
}
```

##### f) `/api/libros/estadisticas/` (GET)
Obtiene estadísticas generales de todos los libros.

**Respuesta:**
```json
{
    "total": 120,
    "por_genero": {
        "Ficción": 50,
        "Ciencia": 30
    },
    "promedio_calificaciones": 4.2
}
```

##### g) `/api/libros/export/` (GET)
Exporta la lista de libros a formato CSV.

**Parámetros:**
- `?formato=csv` (actualmente solo CSV es soportado)

**Respuesta:** Archivo CSV para descarga

#### Optimizaciones
- Usa `select_related('autor', 'usuario_subio')` para optimizar consultas
- Usa `prefetch_related('generos', 'calificaciones')` para relaciones many-to-many

---

### 25. ResenaViewSet

**Ubicación:** `biblioteca_virtual/libros/views.py`  
**Tipo:** `ModelViewSet`  
**URL Base:** `/api/resenas/`  
**Permisos:** `IsAuthenticatedOrReadOnly`

#### Descripción
ViewSet completo para CRUD de reseñas de libros.

#### Endpoints Automáticos
- `GET /api/resenas/`: Lista todas las reseñas
- `POST /api/resenas/`: Crea una nueva reseña
- `GET /api/resenas/{id}/`: Obtiene una reseña específica
- `PUT /api/resenas/{id}/`: Actualiza completamente una reseña
- `PATCH /api/resenas/{id}/`: Actualiza parcialmente una reseña
- `DELETE /api/resenas/{id}/`: Elimina una reseña

---

### 26. CalificacionViewSet

**Ubicación:** `biblioteca_virtual/libros/views.py`  
**Tipo:** `ModelViewSet`  
**URL Base:** `/api/calificaciones/`  
**Permisos:** `IsAuthenticatedOrReadOnly`

#### Descripción
ViewSet completo para CRUD de calificaciones de libros.

#### Endpoints Automáticos
- `GET /api/calificaciones/`: Lista todas las calificaciones
- `POST /api/calificaciones/`: Crea una nueva calificación
- `GET /api/calificaciones/{id}/`: Obtiene una calificación específica
- `PUT /api/calificaciones/{id}/`: Actualiza completamente una calificación
- `PATCH /api/calificaciones/{id}/`: Actualiza parcialmente una calificación
- `DELETE /api/calificaciones/{id}/`: Elimina una calificación

#### Funcionalidad Especial
- **Auto-asignación de usuario**: En `perform_create`, asigna automáticamente el usuario autenticado
- **Optimización**: Usa `select_related('libro', 'usuario')` para optimizar consultas

---

## Vistas de Usuarios

### 27. RegistroUsuarioView

**Ubicación:** `biblioteca_virtual/usuarios/views.py`  
**Tipo:** `CreateView`  
**URL:** `/usuarios/registro/`  
**Nombre de URL:** `usuarios:registro`  
**Template:** `usuarios/registro.html`  
**Formulario:** `RegistroForm`  
**URL de Éxito:** `usuarios:login`

#### Descripción
Vista para el registro de nuevos usuarios en el sistema.

#### Funcionalidad
- Permite a los usuarios crear una cuenta nueva
- Valida los datos del formulario:
  - Username único
  - Email válido
  - Contraseñas coincidentes
- Crea el usuario y su perfil asociado
- Redirige al login después del registro exitoso

---

### 28. LoginUsuarioView

**Ubicación:** `biblioteca_virtual/usuarios/views.py`  
**Tipo:** `LoginView` (de Django)  
**URL:** `/usuarios/login/`  
**Nombre de URL:** `usuarios:login`  
**Template:** `usuarios/login.html`  
**Formulario:** `LoginForm`

#### Descripción
Vista para autenticación de usuarios existentes.

#### Funcionalidad
- Permite a los usuarios iniciar sesión
- Valida credenciales (username y password)
- Crea una sesión para el usuario autenticado
- Redirige según el parámetro `next` o a la página por defecto
- **Rate Limiting**: Implementado a nivel de REST Framework (5 intentos por minuto)

---

### 29. LogoutUsuarioView

**Ubicación:** `biblioteca_virtual/usuarios/views.py`  
**Tipo:** `LogoutView` (de Django)  
**URL:** `/usuarios/logout/`  
**Nombre de URL:** `usuarios:logout`  
**Página de Redirección:** `usuarios:login`

#### Descripción
Vista para cerrar sesión de usuarios autenticados.

#### Funcionalidad
- Cierra la sesión del usuario actual
- Limpia los datos de sesión
- Redirige a la página de login

---

### 30. AccesoDenegadoView

**Ubicación:** `biblioteca_virtual/usuarios/views.py`  
**Tipo:** `TemplateView`  
**URL:** `/usuarios/acceso-denegado/`  
**Nombre de URL:** `usuarios:acceso_denegado`  
**Template:** `usuarios/acceso_denegado.html`

#### Descripción
Vista estática que se muestra cuando un usuario intenta acceder a una sección restringida sin permisos.

#### Funcionalidad
- Muestra un mensaje explicando que no tiene permisos
- Proporciona un enlace para volver al catálogo de libros

---

### 31. perfil_usuario

**Ubicación:** `biblioteca_virtual/usuarios/views.py`  
**Tipo:** Función  
**URL:** `/usuarios/perfil/`  
**Nombre de URL:** `usuarios:perfil`  
**Template:** `usuarios/perfil.html`  
**Decorador:** `@login_required`

#### Descripción
Vista para que los usuarios puedan ver y editar su perfil personal.

#### Funcionalidad
- Muestra la información del perfil del usuario actual
- Permite editar:
  - Información básica del usuario (nombre, apellido, email, username)
  - Información del perfil (biografía, avatar)
- Crea automáticamente un perfil si el usuario no tiene uno
- Valida que el username no esté en uso por otro usuario
- Guarda los cambios y redirige al mismo perfil

#### Métodos HTTP
- **GET**: Muestra el formulario con los datos actuales
- **POST**: Procesa y guarda los cambios

---

## Mixins y Clases Auxiliares

### BibliotecarioContextMixin

**Ubicación:** `biblioteca_virtual/libros/views.py`

#### Descripción
Mixin que agrega información sobre si el usuario actual es bibliotecario al contexto de todas las vistas que lo utilizan.

#### Funcionalidad
- Verifica si el usuario está autenticado
- Verifica si el usuario pertenece al grupo `AdminBibliotecario`
- Agrega `es_bibliotecario` al contexto (booleano)

#### Uso
Se utiliza en múltiples vistas para mostrar/ocultar elementos de interfaz según los permisos del usuario.

---

### EsBibliotecarioMixin

**Ubicación:** `biblioteca_virtual/libros/views.py`  
**Hereda de:** `LoginRequiredMixin`, `UserPassesTestMixin`

#### Descripción
Mixin que restringe el acceso a vistas solo para usuarios con rol de bibliotecario.

#### Funcionalidad
- Verifica que el usuario esté autenticado (`LoginRequiredMixin`)
- Verifica que el usuario pertenezca al grupo `AdminBibliotecario` (`UserPassesTestMixin`)
- Redirige a la página de acceso denegado si el usuario no tiene permisos

#### Uso
Se utiliza en todas las vistas de creación, edición y eliminación de libros y autores.

---

### LibroPagination

**Ubicación:** `biblioteca_virtual/libros/views.py`  
**Tipo:** `PageNumberPagination`

#### Descripción
Clase de paginación personalizada para la API de libros.

#### Configuración
- `page_size`: 10 elementos por página
- `page_size_query_param`: `page_size` (permite al cliente especificar el tamaño)
- `max_page_size`: 100 (máximo permitido)

---

## Resumen de URLs y Endpoints

### URLs HTML (Vistas de Templates)

| URL | Vista | Nombre | Acceso |
|-----|-------|--------|--------|
| `/` | DashboardView | `libros:dashboard` | Público |
| `/libros/` | ListaLibrosView | `libros:lista` | Público |
| `/libro/<id>/` | DetalleLibroView | `libros:detalle` | Público |
| `/libro/nuevo/` | CrearLibroView | `libros:crear` | Bibliotecario |
| `/libro/<id>/editar/` | ActualizarLibroView | `libros:editar` | Bibliotecario |
| `/libro/<id>/eliminar/` | EliminarLibroView | `libros:eliminar` | Bibliotecario |
| `/autores/` | ListaAutoresView | `libros:lista_autores` | Público |
| `/autor/nuevo/` | CrearAutorView | `libros:crear_autor` | Bibliotecario |
| `/autor/<id>/editar/` | ActualizarAutorView | `libros:editar_autor` | Bibliotecario |
| `/autor/<id>/eliminar/` | EliminarAutorView | `libros:eliminar_autor` | Bibliotecario |
| `/descargas/` | ListaDescargasView | `libros:descargas` | Autenticado |
| `/recomendaciones/` | RecomendacionesView | `libros:recomendaciones` | Público |
| `/recomendacion/nueva/` | CrearRecomendacionView | `libros:crear_recomendacion` | Autenticado |
| `/sobre-nosotros/` | SobreNosotrosView | `libros:sobre_nosotros` | Público |
| `/usuarios/registro/` | RegistroUsuarioView | `usuarios:registro` | Público |
| `/usuarios/login/` | LoginUsuarioView | `usuarios:login` | Público |
| `/usuarios/logout/` | LogoutUsuarioView | `usuarios:logout` | Autenticado |
| `/usuarios/perfil/` | perfil_usuario | `usuarios:perfil` | Autenticado |
| `/usuarios/acceso-denegado/` | AccesoDenegadoView | `usuarios:acceso_denegado` | Público |

### Endpoints API REST

| URL | Método | ViewSet/View | Acceso |
|-----|--------|--------------|--------|
| `/api/autores/` | GET, POST | AutorViewSet | Autenticado (POST) |
| `/api/autores/<id>/` | GET, PUT, PATCH, DELETE | AutorViewSet | Autenticado (PUT, PATCH, DELETE) |
| `/api/generos/` | GET, POST | GeneroViewSet | Autenticado (POST) |
| `/api/generos/<id>/` | GET, PUT, PATCH, DELETE | GeneroViewSet | Autenticado (PUT, PATCH, DELETE) |
| `/api/libros/` | GET, POST | LibroViewSet | Autenticado (POST) |
| `/api/libros/<id>/` | GET, PUT, PATCH, DELETE | LibroViewSet | Autenticado (PUT, PATCH, DELETE) |
| `/api/libros/<id>/generos/` | POST | LibroViewSet (acción) | Autenticado |
| `/api/libros/<id>/pdf/` | POST | LibroViewSet (acción) | Autenticado |
| `/api/libros/<id>/portada/` | POST | LibroViewSet (acción) | Autenticado |
| `/api/libros/<id>/calificaciones/` | GET, POST | LibroViewSet (acción) | Autenticado (POST) |
| `/api/libros/<id>/promedio/` | GET | LibroViewSet (acción) | Público |
| `/api/libros/estadisticas/` | GET | LibroViewSet (acción) | Público |
| `/api/libros/export/` | GET | LibroViewSet (acción) | Público |
| `/api/resenas/` | GET, POST | ResenaViewSet | Autenticado (POST) |
| `/api/resenas/<id>/` | GET, PUT, PATCH, DELETE | ResenaViewSet | Autenticado (PUT, PATCH, DELETE) |
| `/api/calificaciones/` | GET, POST | CalificacionViewSet | Autenticado (POST) |
| `/api/calificaciones/<id>/` | GET, PUT, PATCH, DELETE | CalificacionViewSet | Autenticado (PUT, PATCH, DELETE) |
| `/api/analisis/` | GET | analisis_view | Público |
| `/api/registrar-descarga/` | POST | registrar_descarga | Autenticado |
| `/api/registro/` | POST | registro_view | Público |

### Endpoints AJAX/Funcionales

| URL | Método | Función | Acceso |
|-----|--------|---------|--------|
| `/libro/<id>/calificar/` | POST | guardar_calificacion | Autenticado |
| `/libro/<id>/descargar/` | GET | descargar_libro | Autenticado |
| `/recomendacion/<id>/votar/` | POST | votar_recomendacion | Autenticado |
| `/api/libros-mejor-calificados/` | GET | obtener_libros_mejor_calificados | Público |

---

## Notas Técnicas Importantes

### Autenticación y Permisos

1. **Autenticación Web**: Se utiliza el sistema de sesiones de Django para las vistas HTML.
2. **Autenticación API**: Se utiliza JWT (JSON Web Tokens) mediante `rest_framework_simplejwt`.
3. **Permisos**:
   - `IsAuthenticatedOrReadOnly`: Permite lectura pública, escritura solo autenticada
   - `LoginRequiredMixin`: Requiere autenticación para vistas HTML
   - `EsBibliotecarioMixin`: Requiere pertenecer al grupo `AdminBibliotecario`

### Optimizaciones de Consultas

- **select_related**: Se utiliza para relaciones ForeignKey (evita N+1 queries)
- **prefetch_related**: Se utiliza para relaciones ManyToMany (optimiza consultas)
- **Índices de base de datos**: Los modelos tienen índices en campos frecuentemente consultados

### Validación de Archivos

- **PDF**: Máximo 50MB, solo formato PDF
- **Imágenes**: Máximo 5MB, formatos: JPG, JPEG, PNG, WEBP
- Las validaciones se realizan tanto en modelos como en formularios

### Rate Limiting

- Implementado a nivel de REST Framework
- Límites:
  - Anónimos: 100 requests/hora
  - Autenticados: 1000 requests/hora
  - Login: 5 requests/minuto

---

## Conclusión

Esta documentación cubre las 31 vistas del proyecto Biblioteca Virtual, proporcionando información detallada sobre cada una, incluyendo su propósito, funcionalidad, parámetros, respuestas y restricciones de acceso. El sistema está diseñado para ser escalable, seguro y fácil de mantener, utilizando las mejores prácticas de Django y Django REST Framework.

---


