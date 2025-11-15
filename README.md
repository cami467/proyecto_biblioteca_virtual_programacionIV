# PROYECTO: Biblioteca Virtual 
# INTEGRANTES:
# Camila Benitez
# Marian Romero
# Milagros Acosta
# Nilsa Palacios
# Ana Denis

Proyecto final para la materia de Programación IV – Universidad UNINORTE. Este proyecto implementa una plataforma en Django para registrar, listar y analizar libros, autores, calificaciones y reseñas, con autenticación por token y soporte de análisis de datos en Google Colab.


## 1. Versiones de Herramientas

- Python: 3.11+
- Django: 5.2.4
- PostgreSQL: 15+
- Pandas: 2.x
- matplotlib: 3.x
- seaborn: 0.13.x
- djangorestframework: 3.15+
- Simple JWT: 5.x
- Faker: 24.10
- fpdf, Pillow (para generación de libros PDF y portadas)


## 2. Instalaciones y Configuración

### Crear entorno virtual:
```bash
python -m venv env
source env/bin/activate   # Linux/macOS
.\env\Scripts\Activate.ps1     # Windows
```

### Instalar dependencias:
```bash
pip install -r requirements.txt

pip install matplotlib
```


### Crear proyecto y app Django:
```bash
django-admin startproject biblioteca_virtual
cd biblioteca_virtual
python manage.py startapp libros
```

### Configurar base de datos (PostgreSQL):
Editar en `settings.py`:
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'biblioteca_db',
        'USER': 'postgres',
        'PASSWORD': '1996',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

### Ejecutar migraciones:
```bash
python manage.py migrate
```

### Crear usuarios de administración:
```bash
python crear_usuarios_admin.py
```

## 3. Explicación del Programa

Este sistema permite:
- Registrar autores y libros con PDF y portada.
- Guardar calificaciones y reseñas.
- Autenticarse con tokens JWT.
- Listar libros y aplicar filtros por género o autor.
- Analizar puntuaciones promedio por género/autor.
- Generar gráficas y exportar datos para Colab.

Incluye endpoints para autenticación, registro, análisis y sugerencias, además de scripts generadores automáticos de contenido de prueba.

---

## 4. Registro de Libros (código y prueba Postman)

### Endpoint:
`POST /api/libros/` *(requiere autenticación con token)*

### Ejemplo JSON:
```json
{
  "titulo": "La Sombra del Viento",
  "fecha_emision": "2020-10-10",
  "descripcion": "Novela gótica ambientada en Barcelona.",
  "isbn": "1234567890123",
  "editorial": "Planeta",
  "idioma": "Español",
  "autor_id": 1,
  "generos_id": [1, 3]
}
```

El archivo PDF y la portada se deben cargar con `multipart/form-data` en Postman.

---

## 5. Listado de Libros

### Endpoint:
`GET /api/libros/`

Opciones de filtro:

- `?autor_id=1` → libros de un autor específico.
- `?q=palabra` → búsqueda por título.

**Paginación:**
- Por defecto: 10 libros por página.
- Personalizar: `?page_size=20` (máximo 100).
- Navegar: `?page=2`.

La vista HTML en `/libros/` también incluye paginación con 10 libros por página.

**Búsqueda (vista HTML):**
La barra de búsqueda permite filtrar libros por:
- Título
- Autor
- ISBN
- Género

La búsqueda es insensible a mayúsculas/minúsculas y funciona en tiempo real con paginación.

---

## 6. Scripts incluidos

### `make_proyecto.py`
Script que genera:
- 30 autores con fotos ficticias
- 120 libros con portadas y archivos PDF generados
- Asociación de libros con autores y géneros

### `generar_resenas_y_calificaciones.py`
Genera automáticamente:
- Usuarios ficticios
- Calificaciones de 1 a 5 estrellas
- Reseñas positivas/negativas simuladas

---

## 7. Análisis de Datos y Gráficos

### Script: `analisis.py`
Este script extrae datos de calificaciones y genera:
- Archivo `calificaciones.csv`
- Gráficos de barras (puntaje promedio por género)
- Boxplot de distribución por género
- Recomendaciones de libros con puntuación ≥ 4.5
![grafico_distribucion_puntajes](https://github.com/user-attachments/assets/faabff6d-adb9-4f98-b13e-d7a292537cd8)


### Endpoint: `/api/analisis/`
Devuelve JSON con:
- Promedios por autor/género
- Libros recomendados
- Gráficos en base64 listos para frontend
![grafico_libros_recomendados](https://github.com/user-attachments/assets/2c58a64d-6314-4bcc-a501-45ad3c93079a)
![grafico_promedios_por_genero](https://github.com/user-attachments/assets/8bd8b578-449b-4de4-92f9-0eaa22776546)

---

## 8. Sugerencias por Género

Tanto el endpoint `/api/analisis/` como el script de análisis identifican automáticamente los libros mejor puntuados por género para sugerencias dinámicas o dashboards.

---

## 9. Licencia de Herramientas

Este proyecto utiliza herramientas y librerías con licencias open source:

| Tecnología      | Licencia               |
|----------------|------------------------|
| Python         | PSF License            |
| Django         | BSD                    |
| PostgreSQL     | PostgreSQL License     |
| Pandas         | BSD                    |
| matplotlib     | PSF-based              |
| seaborn        | BSD                    |
| Faker          | MIT                    |
| fpdf           | LGPL                   |
| Pillow         | HPND                   |

---

## Ejecutar en local

```bash
python manage.py runserver
```

Luego visitar: http://127.0.0.1:8000/api/libros/

---

## 10. Sistema de Recomendaciones Comunitarias

### Descripción General
El sistema de recomendaciones permite a los usuarios compartir sus opiniones sobre libros con etiquetas temáticas y un sistema de votación positivo/negativo. Las recomendaciones se muestran en:
- Página principal de recomendaciones (`/recomendaciones/`)
- Detalle del libro individual
- Panel de usuario

### Modelos de Base de Datos

#### `Etiqueta`
Categorías temáticas para organizar recomendaciones:
- `nombre`: Nombre de la etiqueta (ej: "Fantasía", "Ciencia Ficción")
- `descripcion`: Descripción opcional
- `color`: Color hexadecimal para visualización (#9c27b0 por defecto)

#### `Recomendacion`
Recomendaciones de usuarios sobre libros:
- `libro`: Libro recomendado (ForeignKey)
- `usuario`: Usuario que recomienda (ForeignKey)
- `motivo`: Texto explicando por qué se recomienda
- `etiquetas`: Etiquetas temáticas (ManyToMany)
- `fecha`: Fecha de creación (automática)
- `votos_positivos`: Contador de votos positivos
- `votos_negativos`: Contador de votos negativos
- Propiedad `puntaje_neto`: votos_positivos - votos_negativos

### Endpoints Principales

#### Vista de Recomendaciones
- **URL:** `/recomendaciones/`
- **Método:** GET
- **Autenticación:** Requerida
- **Funcionalidad:** Lista todas las recomendaciones ordenadas por popularidad
- **Filtros:**
  - `?q=texto`: Búsqueda por título, autor, motivo o etiquetas
  - `?etiqueta=id`: Filtrar por etiqueta específica
- **Paginación:** 12 recomendaciones por página

#### Crear Recomendación
- **URL:** `/recomendaciones/nueva/`
- **Método:** GET (formulario), POST (guardar)
- **Autenticación:** Requerida
- **Campos:**
  - `libro`: Selección de libro existente
  - `motivo`: Texto explicativo (requerido)
  - `etiquetas`: Selección múltiple (opcional)

#### Votar Recomendación
- **URL:** `/recomendaciones/<id>/votar/`
- **Método:** POST
- **Autenticación:** Requerida
- **Parámetros:** `positivo=true` o `positivo=false`
- **Respuesta JSON:**
  ```json
  {
    "success": true,
    "votos_positivos": 10,
    "votos_negativos": 2,
    "puntaje_neto": 8,
    "tiene_voto": true,
    "tipo_voto": true
  }
  ```
- **Comportamiento:**
  - Primer voto: crea el voto
  - Mismo botón: elimina el voto (toggle)
  - Botón diferente: cambia el voto

### Configuración en Admin de Django

1. **Etiquetas:**
   - Acceso: `/admin/libros/etiqueta/`
   - Campos editables: nombre, descripción, color
   - Crear etiquetas como: "Aventura", "Romance", "Terror", etc.

2. **Recomendaciones:**
   - Acceso: `/admin/libros/recomendacion/`
   - Vista de todas las recomendaciones con votos y fecha
   - Filtros por fecha y etiquetas

3. **Votos:**
   - Acceso: `/admin/libros/votorecomendacion/`
   - Revisión de votos individuales
   - Búsqueda por recomendación o usuario

### Guía de Uso para Usuarios

#### Crear una Recomendación

1. Navegar a `/recomendaciones/`
2. Clic en "Nueva Recomendación"
3. Seleccionar el libro
4. Escribir el motivo de recomendación
5. Seleccionar etiquetas temáticas (opcional)
6. Clic en "Guardar Recomendación"

#### Votar Recomendaciones

- ** Voto Positivo:** Útil, te ayudó a decidir
- **Voto Negativo:** No es útil, no recomendado
- **Comportamiento:** Un solo voto por usuario. Clic para votar, otro clic para anular.

### Vistas y Componentes

#### Página Principal de Recomendaciones
- Grid de tarjetas con portada del libro
- Información del usuario que recomienda
- Etiquetas temáticas
- Contadores de votos
- Filtros por etiqueta y búsqueda

#### Detalle del Libro
- Sección "Recomendaciones de la Comunidad"
- Top 5 por popularidad
- Votación inline
- Link a todas las recomendaciones

#### Panel de Usuario
- Próxima actualización: mostrar recomendaciones del usuario

### Casos de Uso

#### Escenario 1: Nuevo Usuario
1. Usuario navega a `/recomendaciones/`
2. Ve lista vacía o ejemplos
3. Crea su primera recomendación
4. La comunidad puede votar

#### Escenario 2: Usuario Leído
1. Revisa recomendaciones existentes
2. Lee opiniones detalladas
3. Vota útil/no útil según experiencia
4. Busca por etiquetas de interés

#### Escenario 3: Administrador
1. Gestiona etiquetas en admin
2. Revisa recomendaciones reportadas
3. Monitorea tendencias de votación
4. Analiza libros más recomendados



