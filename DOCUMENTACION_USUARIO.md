# 📚 Documentación de Usuario - Biblioteca Virtual

## Tabla de Contenidos

1. [Introducción](#introducción)
2. [Acceso al Sistema](#acceso-al-sistema)
3. [Roles y Permisos](#roles-y-permisos)
4. [Panel de Control](#panel-de-control)
5. [Gestión de Libros](#gestión-de-libros)
6. [Gestión de Autores](#gestión-de-autores)
7. [Sistema de Préstamos](#sistema-de-préstamos)
8. [Devoluciones](#devoluciones)
9. [Consultar Préstamos](#consultar-préstamos)
10. [Gestión de Usuarios](#gestión-de-usuarios)
11. [Descargas](#descargas)
12. [Recomendaciones](#recomendaciones)
13. [Calificaciones y Reseñas](#calificaciones-y-reseñas)
14. [Perfil de Usuario](#perfil-de-usuario)
15. [Preguntas Frecuentes](#preguntas-frecuentes)

---

## 1. Introducción

La **Biblioteca Virtual** es un sistema de gestión bibliotecaria completo que permite administrar libros, préstamos, usuarios y más. Este sistema está diseñado para facilitar la gestión de una biblioteca digital y física.

### Características Principales

- ✅ Gestión completa de libros y autores
- ✅ Sistema de préstamos y devoluciones
- ✅ Control de usuarios y permisos
- ✅ Descargas de libros digitales
- ✅ Sistema de recomendaciones
- ✅ Calificaciones y reseñas
- ✅ Panel de control con estadísticas

---

## 2. Acceso al Sistema

### 2.1 Registro de Usuario

Para comenzar a usar el sistema, primero debes crear una cuenta:

1. **Accede a la página de registro**
   - Haz clic en el botón **"Registrarse"** en la página de inicio
   - O navega directamente a `/usuarios/registro/`

2. **Completa el formulario de registro**
   - **Nombre de Usuario**: Elige un nombre único para tu cuenta
   - **Correo Electrónico**: Ingresa tu email válido
   - **Contraseña**: Crea una contraseña segura (mínimo 8 caracteres)
   - **Confirmar Contraseña**: Vuelve a escribir tu contraseña

3. **Envío del formulario**
   - Haz clic en el botón **"Registrarse"**
   - Recibirás un mensaje de confirmación
   - Serás redirigido a la página de inicio de sesión

### 2.2 Inicio de Sesión

Para acceder al sistema:

1. **Accede a la página de login**
   - Navega a `/usuarios/login/`
   - O haz clic en **"Iniciar Sesión"** desde cualquier página

2. **Selecciona tu rol** ⚠️ **OBLIGATORIO**
   - **Administrador**: Si eres bibliotecario o administrador del sistema
   - **Usuario**: Si eres un usuario regular
   - ⚠️ **IMPORTANTE**: Debes seleccionar un rol antes de iniciar sesión

3. **Ingresa tus credenciales**
   - **Usuario o Email**: Ingresa tu nombre de usuario o correo electrónico
   - **Contraseña**: Ingresa tu contraseña
   - Puedes hacer clic en el ícono del ojo 👁️ para mostrar/ocultar la contraseña

4. **Inicia sesión**
   - Haz clic en el botón **"Login"**
   - Si las credenciales son correctas, serás redirigido al panel de control

### 2.3 Cerrar Sesión

Para salir del sistema:
- Haz clic en **"Cerrar sesión"** en el menú de navegación
- O navega a `/usuarios/logout/`

---

## 3. Roles y Permisos

El sistema tiene dos tipos de usuarios con diferentes permisos:

### 3.1 Usuario Regular (Lector)

**Permisos disponibles:**
- ✅ Ver lista de libros
- ✅ Ver detalles de libros
- ✅ Descargar libros
- ✅ Consultar sus propios préstamos
- ✅ Crear recomendaciones
- ✅ Calificar y reseñar libros
- ✅ Ver su perfil y editarlo
- ❌ No puede gestionar préstamos
- ❌ No puede gestionar usuarios
- ❌ No puede crear/editar/eliminar libros o autores

### 3.2 Administrador/Bibliotecario

**Permisos disponibles:**
- ✅ Todas las funciones de usuario regular
- ✅ **Panel de Control**: Ver estadísticas del sistema
- ✅ **Gestión de Libros**: Crear, editar, eliminar libros
- ✅ **Gestión de Autores**: Crear, editar, eliminar autores
- ✅ **Gestión de Préstamos**: Crear préstamos para cualquier usuario
- ✅ **Gestión de Devoluciones**: Procesar devoluciones de libros
- ✅ **Consultar Préstamos**: Ver TODOS los préstamos del sistema
- ✅ **Gestión de Usuarios**: Crear, editar, eliminar usuarios
- ✅ **Ver Descargas**: Ver todas las descargas del sistema

---

## 4. Panel de Control

El **Panel de Control** es la página principal del sistema y está disponible solo para administradores.

### 4.1 Acceso

- Navega a la página principal `/` cuando estés logueado como administrador
- O haz clic en **"Panel de Control"** en el menú lateral

### 4.2 Información Mostrada

El panel muestra estadísticas generales del sistema:

- **Total de Libros**: Cantidad total de libros en el catálogo
- **Total de Autores**: Número de autores registrados
- **Total de Géneros**: Cantidad de géneros literarios
- **Total de Calificaciones**: Número de calificaciones realizadas

### 4.3 Secciones Adicionales

- **Top 5 Géneros**: Los géneros más populares por cantidad de libros
- **Top 5 Autores**: Los autores con más libros en el sistema
- **Promedio de Calificaciones**: Calificación promedio de todos los libros
- **Libros Mejor Calificados**: Los 5 libros con mejor puntuación

---

## 5. Gestión de Libros

### 5.1 Ver Lista de Libros

**Disponible para**: Todos los usuarios

1. **Acceso**
   - Haz clic en **"Libros"** en el menú lateral
   - O navega a `/libros/`

2. **Funcionalidades**
   - **Búsqueda**: Usa el campo de búsqueda para encontrar libros por título, autor, género o ISBN
   - **Filtro por letra**: Haz clic en una letra para ver libros que empiezan con esa letra
   - **Paginación**: Navega entre páginas si hay muchos resultados
   - **Ver detalles**: Haz clic en el título de un libro para ver más información

### 5.2 Ver Detalles de un Libro

**Disponible para**: Todos los usuarios

1. **Acceso**
   - Haz clic en el título de un libro desde la lista
   - O navega a `/libro/<id>/`

2. **Información mostrada**
   - Título completo del libro
   - Autor y biografía
   - Descripción
   - Géneros literarios
   - Portada del libro
   - Información adicional (ISBN, editorial, idioma, fecha de emisión)
   - **Botón de descarga**: Si el libro tiene PDF disponible
   - **Calificaciones**: Promedio de calificaciones y número de reseñas
   - **Reseñas**: Lista de reseñas de otros usuarios

3. **Acciones disponibles**
   - **Descargar libro**: Si tienes permisos y el libro tiene PDF
   - **Calificar**: Dar una calificación de 1 a 5 estrellas
   - **Ver reseñas**: Leer reseñas de otros usuarios

### 5.3 Crear un Nuevo Libro

**Disponible para**: Solo Administradores

1. **Acceso**
   - Haz clic en **"Nuevo Libro"** en el menú lateral
   - O navega a `/libro/nuevo/`

2. **Completar el formulario**
   - **Título** ⚠️ **OBLIGATORIO**: Nombre completo del libro
   - **Autor** ⚠️ **OBLIGATORIO**: Selecciona un autor de la lista (o créalo primero)
   - **Descripción**: Resumen o sinopsis del libro
   - **ISBN**: Código ISBN del libro
   - **Editorial**: Nombre de la editorial
   - **Idioma**: Idioma del libro
   - **Fecha de Emisión**: Fecha de publicación
   - **Géneros**: Selecciona uno o más géneros literarios
     - Los géneros están organizados por categorías:
       - **Narrativos**: Novela, Cuento, Microrrelato, Fábula, Mito, Leyenda
       - **Desarrollo personal**: Crecimiento interior, Autoconocimiento, Inteligencia emocional, Mindfulness y meditación, Gestión del tiempo
       - **Autoayuda financiera**: Educación financiera, Mentalidad de abundancia, Finanzas personales, Libertad económica
   - **Portada**: Sube una imagen de la portada del libro
   - **PDF**: Sube el archivo PDF del libro (opcional)

3. **Guardar**
   - Haz clic en **"Guardar Libro"**
   - El libro será creado y aparecerá en la lista

### 5.4 Editar un Libro

**Disponible para**: Solo Administradores

1. **Acceso**
   - Desde la lista de libros, haz clic en **"Editar"** en el menú de acciones
   - O navega a `/libro/<id>/editar/`

2. **Modificar información**
   - El formulario se carga con la información actual del libro
   - Modifica los campos que desees cambiar
   - Puedes cambiar la portada o el PDF si es necesario

3. **Guardar cambios**
   - Haz clic en **"Actualizar Libro"**
   - Los cambios se guardarán inmediatamente

### 5.5 Eliminar un Libro

**Disponible para**: Solo Administradores

1. **Acceso**
   - Desde la lista de libros, haz clic en **"Eliminar"** en el menú de acciones
   - O navega a `/libro/<id>/eliminar/`

2. **Confirmar eliminación**
   - Se mostrará una página de confirmación
   - Verás los detalles del libro que se eliminará
   - ⚠️ **ADVERTENCIA**: Esta acción no se puede deshacer

3. **Confirmar**
   - Haz clic en **"Eliminar"** para confirmar
   - O haz clic en **"Cancelar"** para volver

---

## 6. Gestión de Autores

### 6.1 Ver Lista de Autores

**Disponible para**: Todos los usuarios

1. **Acceso**
   - Haz clic en **"Autores"** en el menú lateral
   - O navega a `/autores/`

2. **Funcionalidades**
   - Ver todos los autores registrados
   - Ver cantidad de libros por autor
   - Buscar autores por nombre
   - Ver detalles de cada autor

### 6.2 Ver Detalles de un Autor

1. **Acceso**
   - Haz clic en el nombre de un autor desde la lista

2. **Información mostrada**
   - Nombre completo
   - Nacionalidad
   - Biografía
   - Foto del autor
   - Lista de libros del autor

### 6.3 Crear un Nuevo Autor

**Disponible para**: Solo Administradores

1. **Acceso**
   - Haz clic en **"Nuevo Autor"** en el menú lateral
   - O navega a `/autores/nuevo/`

2. **Completar el formulario**
   - **Nombre** ⚠️ **OBLIGATORIO**: Nombre completo del autor
   - **Nacionalidad**: País de origen del autor
   - **Biografía**: Información sobre el autor
   - **Foto**: Sube una foto del autor

3. **Guardar**
   - Haz clic en **"Guardar Autor"**

### 6.4 Editar un Autor

**Disponible para**: Solo Administradores

1. **Acceso**
   - Desde la lista de autores, haz clic en **"Editar"**

2. **Modificar información**
   - Actualiza los campos necesarios
   - Puedes cambiar la foto si es necesario

3. **Guardar cambios**
   - Haz clic en **"Actualizar Autor"**

### 6.5 Eliminar un Autor

**Disponible para**: Solo Administradores

1. **Acceso**
   - Desde la lista de autores, haz clic en **"Eliminar"**

2. **Confirmar eliminación**
   - ⚠️ **ADVERTENCIA**: Si el autor tiene libros asociados, no podrás eliminarlo
   - Confirma la eliminación si estás seguro

---

## 7. Sistema de Préstamos

### 7.1 Crear un Préstamo

**Disponible para**: Solo Administradores

1. **Acceso**
   - Haz clic en **"Préstamo"** en el menú lateral
   - O navega a `/prestamos/`

2. **Completar el formulario**
   - **Usuario** ⚠️ **OBLIGATORIO**: Selecciona el usuario al que se prestará el libro
     - El dropdown muestra: `NombreUsuario - Nombre (ID: X)`
   - **Libro** ⚠️ **OBLIGATORIO**: Selecciona el libro a prestar
     - El dropdown muestra: `Título del Libro (ID: X)`
   - **Fecha de Devolución Esperada** ⚠️ **OBLIGATORIO**: Selecciona la fecha límite para devolver el libro
     - Usa el calendario para seleccionar la fecha

3. **Crear préstamo**
   - Haz clic en **"Prestar"**
   - Si el préstamo se crea exitosamente, verás un mensaje de confirmación con:
     - Nombre del libro prestado
     - Usuario al que se prestó
     - Fecha de devolución esperada

### 7.2 Validaciones del Sistema

El sistema valida automáticamente:

- ✅ Que el usuario exista en el sistema
- ✅ Que el libro exista en el sistema
- ✅ Que el usuario no tenga ya un préstamo activo del mismo libro
- ✅ Que se haya seleccionado una fecha de devolución válida

### 7.3 Mensajes de Error Comunes

- **"El usuario X ya tiene un préstamo activo del libro Y"**
  - El usuario debe devolver el libro antes de poder prestarlo nuevamente
  - Ve a la sección de Devoluciones para procesar la devolución

- **"No existe un usuario con ID X"**
  - Verifica que el usuario esté seleccionado correctamente

- **"No existe un libro con ID X"**
  - Verifica que el libro esté seleccionado correctamente

---

## 8. Devoluciones

### 8.1 Procesar una Devolución

**Disponible para**: Solo Administradores

1. **Acceso**
   - Haz clic en **"Devoluciones"** en el menú lateral
   - O navega a `/devoluciones/`

2. **Seleccionar préstamo**
   - **Usuario** ⚠️ **OBLIGATORIO**: Selecciona el usuario que devuelve el libro
     - Solo se muestran usuarios con préstamos activos
   - **Libro** ⚠️ **OBLIGATORIO**: Selecciona el libro que se devuelve
     - Solo se muestran libros prestados actualmente
   - Al seleccionar usuario y libro, se mostrará automáticamente la información del préstamo:
     - Datos del socio (usuario)
     - Datos del libro
     - Fecha de préstamo
     - Fecha de devolución esperada
     - Si está vencido, se mostrará el número de días de retraso y la multa estimada

3. **Registrar estado del libro**
   - **Estado Físico del Libro**: Selecciona el estado en que se devuelve:
     - ✅ **Buen estado**: El libro está en perfectas condiciones
     - ⚠️ **Dañado**: El libro tiene daños visibles
     - 📄 **Páginas faltantes**: Faltan páginas del libro
     - 💧 **Mojado**: El libro está mojado o húmedo
     - ❓ **Otro**: Otro tipo de daño (especificar en observaciones)
   - **Observaciones**: Describe cualquier detalle adicional sobre el estado del libro

4. **Multas (si aplican)**
   - **Multa por Retraso**: Se calcula automáticamente si el libro se devuelve después de la fecha esperada
     - Tarifa: $10 por cada día de retraso
   - **Multa por Daños**: Ingresa manualmente el monto si el libro tiene daños
     - Ejemplo: Si el libro está dañado, puedes aplicar una multa de $50

5. **Confirmar devolución**
   - Haz clic en **"Confirmar Devolución"**
   - El sistema procesará la devolución y mostrará un resumen con:
     - Confirmación de devolución exitosa
     - Detalles de multas aplicadas (si las hay)
     - Total a pagar (si hay multas)

### 8.2 Cálculo de Multas

El sistema calcula automáticamente las multas:

- **Multa por Retraso**: 
  - Se calcula si `Fecha de Devolución Real > Fecha de Devolución Esperada`
  - Fórmula: `Días de retraso × $10`
  - Ejemplo: 3 días de retraso = $30

- **Multa por Daños**:
  - Se aplica manualmente según el estado del libro
  - El bibliotecario decide el monto según la gravedad del daño

- **Total a Pagar**:
  - `Multa por Retraso + Multa por Daños`

### 8.3 Información del Préstamo

Cuando seleccionas usuario y libro, verás:

- **Información del Socio**:
  - Nombre de usuario
  - Nombre completo (si está disponible)
  - Email

- **Información del Libro**:
  - Título del libro
  - Fecha de préstamo
  - Fecha de devolución esperada

- **Si el préstamo está vencido**:
  - ⚠️ Mensaje de advertencia
  - Días de retraso
  - Multa estimada por retraso

---

## 9. Consultar Préstamos

### 9.1 Para Usuarios Regulares

**Disponible para**: Todos los usuarios autenticados

1. **Acceso**
   - Haz clic en **"Consultar Préstamos"** en el menú lateral
   - O navega a `/consultar-prestamos/`

2. **Información mostrada**
   - **Préstamos Activos**: Libros que tienes actualmente prestados
     - Título del libro
     - Fecha de préstamo
     - Fecha de devolución esperada
     - Estado (Prestado/Vencido)
   - **Préstamos Finalizados**: Libros que ya devolviste
     - Título del libro
     - Fecha de préstamo
     - Fecha de devolución esperada
     - Fecha de devolución real
     - Estado (Devuelto)

3. **Si no tienes préstamos**
   - Verás un mensaje indicando que no tienes préstamos registrados
   - Cuando solicites un préstamo, aparecerá aquí

### 9.2 Para Administradores

**Disponible para**: Solo Administradores

1. **Acceso**
   - Haz clic en **"Consultar Préstamos"** en el menú lateral

2. **Vista de Bibliotecario**
   - Verás un indicador: **"📚 Vista de Bibliotecario - Mostrando TODOS los préstamos"**
   - **Total de préstamos**: Todos los préstamos del sistema
   - **Activos**: Préstamos activos de todos los usuarios
   - **Finalizados**: Préstamos devueltos de todos los usuarios

3. **Información adicional**
   - **Columna "Usuario"**: Muestra qué usuario tiene cada préstamo
   - Puedes ver el nombre de usuario y nombre completo/email

4. **Uso práctico**
   - Útil para ver el estado general de préstamos
   - Identificar préstamos vencidos
   - Ver historial completo de préstamos

---

## 10. Gestión de Usuarios

**Disponible para**: Solo Administradores

### 10.1 Ver Lista de Usuarios

1. **Acceso**
   - Haz clic en **"Usuarios"** en el menú lateral
   - O navega a `/usuarios/`

2. **Funcionalidades**
   - Ver todos los usuarios registrados
   - **Búsqueda**: Buscar usuarios por:
     - Nombre de usuario
     - Email
     - Nombre completo
     - Apellido
   - Ver información de cada usuario:
     - Nombre de usuario
     - Email
     - Nombre completo
     - Fecha de registro
     - Rol (si es administrador o usuario regular)

3. **Acciones disponibles**
   - **Crear Usuario**: Botón para agregar nuevo usuario
   - **Editar**: Modificar información del usuario
   - **Eliminar**: Eliminar usuario del sistema

### 10.2 Crear un Nuevo Usuario

1. **Acceso**
   - Desde la lista de usuarios, haz clic en **"Crear Usuario"**
   - O navega a `/usuarios/nuevo/`

2. **Completar el formulario**
   - **Nombre** ⚠️ **OBLIGATORIO**: Nombre del usuario
   - **Apellido**: Apellido del usuario
   - **Correo Electrónico** ⚠️ **OBLIGATORIO**: Email del usuario
   - **Contraseña** ⚠️ **OBLIGATORIO**: Contraseña inicial
   - **Confirmar Contraseña** ⚠️ **OBLIGATORIO**: Repite la contraseña
   - **Rol**: Selecciona si será Administrador o Usuario regular

3. **Guardar**
   - Haz clic en **"Crear Usuario"**
   - El usuario será creado y podrá iniciar sesión inmediatamente

### 10.3 Editar un Usuario

1. **Acceso**
   - Desde la lista de usuarios, haz clic en **"Editar"** en las acciones

2. **Modificar información**
   - Puedes cambiar:
     - Nombre y apellido
     - Email
     - Contraseña (opcional)
     - Rol

3. **Guardar cambios**
   - Haz clic en **"Actualizar Usuario"**

### 10.4 Eliminar un Usuario

1. **Acceso**
   - Desde la lista de usuarios, haz clic en **"Eliminar"** en las acciones

2. **Confirmar eliminación**
   - ⚠️ **ADVERTENCIA**: Esta acción no se puede deshacer
   - Si el usuario tiene préstamos activos, deberás procesarlos primero
   - Confirma la eliminación si estás seguro

---

## 11. Descargas

### 11.1 Descargar un Libro

**Disponible para**: Todos los usuarios autenticados

1. **Acceso**
   - Ve a la página de detalles del libro
   - Si el libro tiene PDF disponible, verás un botón **"Descargar"**

2. **Descargar**
   - Haz clic en el botón **"Descargar"**
   - El archivo PDF se descargará automáticamente
   - El sistema registrará la descarga

### 11.2 Ver Historial de Descargas

**Disponible para**: 
- **Usuarios regulares**: Solo sus propias descargas
- **Administradores**: Todas las descargas del sistema

1. **Acceso**
   - Haz clic en **"Descargas"** en el menú lateral
   - O navega a `/descargas/`

2. **Información mostrada**
   - **Título del libro**: Libro descargado
   - **Usuario**: Quién descargó el libro
   - **Fecha de descarga**: Cuándo se descargó
   - **Acciones**: Eliminar registro de descarga (solo administradores)

### 11.3 Eliminar Registro de Descarga

**Disponible para**: Solo Administradores

1. **Acceso**
   - Desde la lista de descargas, haz clic en **"Eliminar"**

2. **Confirmar**
   - Esto solo elimina el registro, no el archivo PDF
   - Confirma si deseas eliminar el registro

---

## 12. Recomendaciones

### 12.1 Ver Recomendaciones

**Disponible para**: Todos los usuarios

1. **Acceso**
   - Haz clic en **"Recomendaciones"** en el menú lateral
   - O navega a `/recomendaciones/`

2. **Información mostrada**
   - Lista de todas las recomendaciones de libros
   - Cada recomendación muestra:
     - Título del libro recomendado
     - Usuario que hizo la recomendación
     - Motivo de la recomendación
     - Fecha de la recomendación
     - Número de votos (👍)

### 12.2 Crear una Recomendación

**Disponible para**: Todos los usuarios autenticados

1. **Acceso**
   - Haz clic en **"Nueva Recomendación"** en la página de recomendaciones
   - O navega a `/recomendaciones/nueva/`

2. **Completar el formulario**
   - **Libro** ⚠️ **OBLIGATORIO**: Selecciona el libro que quieres recomendar
   - **Motivo** ⚠️ **OBLIGATORIO**: Explica por qué recomiendas este libro
     - Sé descriptivo y ayuda a otros usuarios a decidir

3. **Guardar**
   - Haz clic en **"Crear Recomendación"**
   - Tu recomendación aparecerá en la lista

### 12.3 Votar Recomendaciones

**Disponible para**: Todos los usuarios autenticados

1. **Votar**
   - En la lista de recomendaciones, haz clic en el botón **👍** junto a una recomendación
   - Tu voto se registrará y el contador aumentará

2. **Ver más votadas**
   - Las recomendaciones con más votos aparecen primero
   - Esto ayuda a identificar los libros más recomendados

---

## 13. Calificaciones y Reseñas

### 13.1 Calificar un Libro

**Disponible para**: Todos los usuarios autenticados

1. **Acceso**
   - Ve a la página de detalles del libro
   - En la sección de calificaciones, verás estrellas (⭐)

2. **Calificar**
   - Haz clic en el número de estrellas que quieres dar (1 a 5)
   - Tu calificación se guardará automáticamente
   - El promedio de calificaciones se actualizará

3. **Ver calificaciones**
   - El promedio de calificaciones se muestra en la página del libro
   - También verás el número total de calificaciones

### 13.2 Ver Reseñas

**Disponible para**: Todos los usuarios

1. **Acceso**
   - En la página de detalles del libro, desplázate a la sección de reseñas

2. **Información mostrada**
   - Lista de reseñas escritas por otros usuarios
   - Cada reseña muestra:
     - Usuario que escribió la reseña
     - Calificación (estrellas)
     - Texto de la reseña
     - Fecha de publicación

### 13.3 Escribir una Reseña

**Disponible para**: Todos los usuarios autenticados

1. **Acceso**
   - En la página de detalles del libro, busca el formulario de reseña

2. **Escribir reseña**
   - **Calificación**: Selecciona de 1 a 5 estrellas
   - **Reseña**: Escribe tu opinión sobre el libro
   - Sé respetuoso y constructivo

3. **Publicar**
   - Haz clic en **"Publicar Reseña"**
   - Tu reseña aparecerá en la lista

---

## 14. Perfil de Usuario

### 14.1 Ver Perfil

**Disponible para**: Todos los usuarios autenticados

1. **Acceso**
   - Haz clic en **"Perfil"** en el menú de navegación
   - O navega a `/usuarios/perfil/`

2. **Información mostrada**
   - Nombre de usuario
   - Email
   - Nombre completo
   - Avatar (si tienes uno)
   - Biografía (si la has agregado)

### 14.2 Editar Perfil

1. **Acceso**
   - Desde tu perfil, el formulario está disponible para editar

2. **Modificar información**
   - **Nombre**: Cambia tu nombre
   - **Apellido**: Cambia tu apellido
   - **Email**: Actualiza tu correo electrónico
   - **Nombre de Usuario**: Cambia tu nombre de usuario (debe ser único)
   - **Biografía**: Agrega o modifica tu biografía
   - **Avatar**: Sube una foto de perfil

3. **Guardar cambios**
   - Haz clic en **"Guardar"**
   - Los cambios se aplicarán inmediatamente

---

## 15. Preguntas Frecuentes

### 15.1 ¿Cómo recupero mi contraseña?

Actualmente, el sistema no tiene una función de recuperación de contraseña implementada. Si olvidaste tu contraseña, contacta al administrador del sistema.

### 15.2 ¿Puedo tener múltiples préstamos activos?

Sí, puedes tener múltiples préstamos activos, pero **no puedes tener dos préstamos del mismo libro al mismo tiempo**. Debes devolver un libro antes de poder prestarlo nuevamente.

### 15.3 ¿Qué pasa si devuelvo un libro después de la fecha esperada?

El sistema calculará automáticamente una multa por retraso:
- **$10 por cada día de retraso**
- Ejemplo: Si devuelves un libro 3 días tarde, la multa será de $30

### 15.4 ¿Puedo descargar un libro sin prestarlo?

Sí, puedes descargar libros directamente desde la página de detalles si tienen PDF disponible. No necesitas tener un préstamo activo para descargar.

### 15.5 ¿Cómo cambio mi rol de usuario a administrador?

Solo un administrador existente puede cambiar tu rol. Contacta al administrador del sistema para solicitar el cambio.

### 15.6 ¿Qué géneros literarios están disponibles?

El sistema tiene géneros organizados en categorías:

- **Narrativos**: Novela, Cuento, Microrrelato, Fábula, Mito, Leyenda
- **Desarrollo personal**: Crecimiento interior, Autoconocimiento, Inteligencia emocional, Mindfulness y meditación, Gestión del tiempo
- **Autoayuda financiera**: Educación financiera, Mentalidad de abundancia, Finanzas personales, Libertad económica

### 15.7 ¿Puedo eliminar mi propia cuenta?

No, solo los administradores pueden eliminar cuentas de usuario. Si deseas eliminar tu cuenta, contacta al administrador.

### 15.8 ¿Qué información se muestra en el panel de control?

El panel de control (solo para administradores) muestra:
- Estadísticas generales (total de libros, autores, géneros, calificaciones)
- Top 5 géneros más populares
- Top 5 autores con más libros
- Promedio de calificaciones
- Libros mejor calificados

### 15.9 ¿Cómo funcionan las multas?

Las multas se aplican en dos casos:

1. **Multa por Retraso**: Automática cuando devuelves un libro después de la fecha esperada
   - Cálculo: Días de retraso × $10

2. **Multa por Daños**: Manual cuando el libro se devuelve en mal estado
   - El bibliotecario decide el monto según la gravedad del daño

### 15.10 ¿Puedo ver quién tiene prestado un libro?

Solo los administradores pueden ver todos los préstamos del sistema en la sección "Consultar Préstamos". Los usuarios regulares solo ven sus propios préstamos.

---

## Contacto y Soporte

Si tienes problemas o preguntas sobre el uso del sistema:

1. **Consulta esta documentación** primero
2. **Contacta al administrador** del sistema si necesitas ayuda adicional
3. **Revisa los mensajes de error** que aparecen en el sistema - suelen ser descriptivos y ayudan a identificar el problema

---

## Versión del Documento

- **Versión**: 1.0
- **Última actualización**: Noviembre 2025
- **Sistema**: Biblioteca Virtual v1.0

---

**¡Gracias por usar Biblioteca Virtual!** 📚✨


