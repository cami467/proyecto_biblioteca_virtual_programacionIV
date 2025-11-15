# 📚 Biblioteca Virtual - Sistema de Gestión Bibliotecaria

## Propósito General

**Biblioteca Virtual** es un sistema web completo diseñado para modernizar y automatizar la gestión de bibliotecas, permitiendo administrar de manera eficiente libros, préstamos, usuarios y recursos digitales. El sistema facilita tanto la gestión física como digital de una biblioteca, mejorando la experiencia tanto para bibliotecarios como para usuarios finales.

### Objetivos Principales

- ✅ **Digitalizar** la gestión de préstamos y devoluciones
- ✅ **Centralizar** el catálogo de libros y autores
- ✅ **Automatizar** el cálculo de multas y seguimiento de préstamos
- ✅ **Facilitar** el acceso a recursos digitales (PDFs)
- ✅ **Mejorar** la experiencia del usuario con interfaz intuitiva

---

## Características Principales

### Para Usuarios Regulares
- 📖 Consulta del catálogo completo de libros
- 📥 Descarga de libros en formato PDF
- 📋 Consulta de préstamos personales
- ⭐ Sistema de calificaciones y reseñas
- 💡 Recomendaciones de libros
- 👤 Gestión de perfil personal

### Para Administradores/Bibliotecarios
- 📚 Gestión completa de libros (crear, editar, eliminar)
- 👨‍💼 Gestión de autores
- 🔄 Procesamiento de préstamos y devoluciones
- 💰 Cálculo automático de multas por retraso y daños
- 👥 Administración de usuarios
- 📊 Panel de control con estadísticas del sistema
- 📈 Visualización de descargas y actividad

---

## Tecnologías Utilizadas

### Backend (Servidor)

**Framework Principal:**
- **Django 5.2.4** - Framework web de alto nivel en Python
  - Arquitectura MVT (Modelo-Vista-Template)
  - ORM para gestión de base de datos
  - Sistema de autenticación integrado

**API REST:**
- **Django REST Framework 3.16.0** - Construcción de API RESTful
- **Simple JWT 5.5.0** - Autenticación mediante tokens JWT
- **DRF Spectacular 0.27.2** - Documentación automática de API (Swagger)

**Base de Datos:**
- **PostgreSQL 15+** - Base de datos relacional robusta y escalable
- **psycopg2** - Adaptador de Python para PostgreSQL

### Frontend (Interfaz de Usuario)

- **HTML5** - Estructura de páginas
- **CSS3** - Estilos y diseño responsive
- **Bootstrap 5.3.2** - Framework CSS para diseño moderno y responsive
- **JavaScript** - Interactividad y validaciones del lado del cliente

### Procesamiento de Datos

- **Pandas 2.3.1** - Análisis y manipulación de datos
- **NumPy 2.3.1** - Cálculos numéricos
- **Scikit-learn 1.7.0** - Machine Learning (para recomendaciones)
- **Matplotlib/Seaborn** - Visualización de datos y gráficos

### Herramientas Adicionales

- **Pillow 11.3.0** - Procesamiento de imágenes (portadas de libros)
- **Python-dateutil** - Manejo avanzado de fechas
- **Cryptography** - Seguridad y encriptación
- **Django-allauth** - Autenticación social

### Lenguaje de Programación

- **Python 3.11+** - Lenguaje principal del proyecto

---

## Arquitectura del Sistema

### Patrón de Diseño: MVT (Modelo-Vista-Template)

```
┌─────────────────────────────────────────┐
│         CLIENTE (Navegador)             │
│  HTML + CSS + JavaScript + Bootstrap    │
└──────────────┬──────────────────────────┘
               │ HTTP Requests
               ▼
┌─────────────────────────────────────────┐
│         SERVIDOR DJANGO                  │
│  ┌──────────┐  ┌──────────┐  ┌─────────┐│
│  │ Templates│  │  Views   │  │ Models  ││
│  │  (HTML)  │◄─│ (Lógica) │◄─│ (Datos) ││
│  └──────────┘  └──────────┘  └────┬────┘│
└────────────────────────────────────┼────┘
                                     │ ORM
                                     ▼
                          ┌──────────────────┐
                          │   PostgreSQL     │
                          │   Base de Datos  │
                          └──────────────────┘
```

### Componentes Principales

1. **Models (Modelos)**: Definen la estructura de datos
   - Libro, Autor, Prestamo, Usuario, Calificacion, etc.

2. **Views (Vistas)**: Contienen la lógica de negocio
   - Vistas basadas en clases (Class-Based Views)
   - API REST con ViewSets

3. **Templates (Plantillas)**: Interfaz de usuario
   - HTML con Django Template Language
   - Diseño responsive con Bootstrap

4. **URLs (Rutas)**: Mapean URLs a vistas
   - Rutas para páginas web
   - Endpoints para API REST

---

## Funcionalidades Clave del Sistema

### 1. Gestión de Libros
- Catálogo completo con búsqueda avanzada
- Filtros por género, autor, título
- Subida de portadas e imágenes
- Gestión de archivos PDF

### 2. Sistema de Préstamos
- Registro de préstamos con validaciones
- Control de préstamos activos por usuario
- Cálculo automático de fechas de devolución
- Prevención de préstamos duplicados

### 3. Devoluciones y Multas
- Procesamiento de devoluciones
- Cálculo automático de multas por retraso ($10/día)
- Registro de estado físico del libro
- Multas por daños configurables

### 4. Autenticación y Seguridad
- Sistema de usuarios con roles (Administrador/Usuario)
- Autenticación mediante tokens JWT
- Protección CSRF
- Rate limiting para prevenir abusos

### 5. Análisis y Estadísticas
- Panel de control con métricas del sistema
- Top libros más calificados
- Estadísticas por género y autor
- Exportación de datos para análisis

---

## Ventajas del Sistema

### Para la Biblioteca
- ⚡ **Eficiencia**: Automatización de procesos manuales
- 📊 **Control**: Visibilidad completa del inventario y préstamos
- 💰 **Precisión**: Cálculo automático de multas sin errores
- 📈 **Escalabilidad**: Fácil agregar más libros y usuarios

### Para los Usuarios
- 🎯 **Accesibilidad**: Consulta desde cualquier dispositivo
- ⏱️ **Rapidez**: Búsqueda instantánea de libros
- 📱 **Conveniencia**: Descarga directa de PDFs
- ⭐ **Comunidad**: Sistema de recomendaciones y reseñas

### Técnicas
- 🔒 **Seguridad**: Autenticación robusta y protección de datos
- 🚀 **Rendimiento**: Optimización de consultas a base de datos
- 🔧 **Mantenibilidad**: Código organizado y documentado
- 📱 **Responsive**: Funciona en desktop, tablet y móvil

---

## Flujo de Trabajo Principal

### Proceso de Préstamo
```
1. Usuario solicita libro
   ↓
2. Bibliotecario verifica disponibilidad
   ↓
3. Sistema registra préstamo
   ↓
4. Usuario recibe libro físico o PDF
   ↓
5. Sistema calcula fecha de devolución
```

### Proceso de Devolución
```
1. Usuario devuelve libro
   ↓
2. Bibliotecario registra estado físico
   ↓
3. Sistema calcula multas (si aplican)
   ↓
4. Se registra la devolución
   ↓
5. Libro queda disponible nuevamente
```

---

## Conclusión

**Biblioteca Virtual** es una solución integral que moderniza la gestión bibliotecaria mediante tecnologías web modernas, ofreciendo una experiencia eficiente tanto para administradores como para usuarios finales. El sistema combina robustez técnica con facilidad de uso, estableciendo las bases para una biblioteca digital del siglo XXI.

---

**Desarrollado con:** Django | PostgreSQL | Bootstrap | Python  
**Versión:** 1.0  
**Año:** 2025

