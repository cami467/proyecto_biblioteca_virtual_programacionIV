from django import forms
from django.core.exceptions import ValidationError

from django.contrib.auth.models import User
from usuarios.models import Perfil

from .models import Autor, Libro, Prestamo, Recomendacion
from .constants import MAX_FILE_SIZE_PDF, MAX_FILE_SIZE_IMAGE


def validate_file_size_pdf(file):
    """Validador para tamaño máximo de archivos PDF"""
    if file.size > MAX_FILE_SIZE_PDF:
        raise ValidationError(f'El archivo PDF no puede ser mayor a {MAX_FILE_SIZE_PDF / (1024*1024)}MB')


def validate_file_size_image(file):
    """Validador para tamaño máximo de archivos de imagen"""
    if file.size > MAX_FILE_SIZE_IMAGE:
        raise ValidationError(f'La imagen no puede ser mayor a {MAX_FILE_SIZE_IMAGE / (1024*1024)}MB')


class LibroForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            if isinstance(field.widget, forms.CheckboxSelectMultiple):
                field.widget.attrs.update({'class': ''})  # Remove default class to allow custom styling
                field.required = False  # Make generos field optional
            elif isinstance(field.widget, (forms.FileInput, forms.ClearableFileInput)):
                field.widget.attrs.update({'class': 'form-control'})
            else:
                field.widget.attrs.update({'class': 'form-control'})
            if field.required:
                field.widget.attrs['required'] = 'required'

    def clean_pdf_url(self):
        pdf = self.cleaned_data.get('pdf_url')
        if pdf:
            if not self.instance.pk or pdf != self.instance.pdf_url:
                validate_file_size_pdf(pdf)
        return pdf

    def clean_imagen_portada(self):
        imagen = self.cleaned_data.get('imagen_portada')
        if imagen:
            if not self.instance.pk or imagen != self.instance.imagen_portada:
                validate_file_size_image(imagen)
        return imagen

    class Meta:
        model = Libro
        fields = [
            'titulo',
            'isbn',
            'fecha_emision',
            'descripcion',
            'editorial',
            'idioma',
            'paginas',
            'pdf_url',
            'imagen_portada',
            'autor',
            'generos',
        ]
        widgets = {
            'fecha_emision': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'descripcion': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'generos': forms.CheckboxSelectMultiple(),
        }


class AutorForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            if isinstance(field.widget, (forms.FileInput, forms.ClearableFileInput)):
                field.widget.attrs.update({'class': 'form-control'})
            else:
                field.widget.attrs.update({'class': 'form-control'})
            if field.required:
                field.widget.attrs['required'] = 'required'

    def clean_foto(self):
        foto = self.cleaned_data.get('foto')
        if foto:
            if not self.instance.pk or foto != self.instance.foto:
                validate_file_size_image(foto)
        return foto

    class Meta:
        model = Autor
        fields = ['nombre', 'nacionalidad', 'biografia', 'foto']
        widgets = {
            'biografia': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
        }


class RecomendacionForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            if isinstance(field.widget, forms.CheckboxSelectMultiple):
                field.widget.attrs.update({'class': ''})
            else:
                field.widget.attrs.update({'class': 'form-control'})
            if field.required:
                field.widget.attrs['required'] = 'required'

    class Meta:
        model = Recomendacion
        fields = ['libro', 'motivo', 'etiquetas']
        widgets = {
            'motivo': forms.Textarea(attrs={'class': 'form-control', 'rows': 6, 'placeholder': '¿Por qué recomiendas este libro?'}),
            'etiquetas': forms.CheckboxSelectMultiple(),
            'libro': forms.Select(attrs={'class': 'form-control'}),
        }


class DevolucionForm(forms.Form):
    """Formulario para procesar devoluciones de libros."""
    folio_usuario = forms.ChoiceField(
        label='Usuario',
        widget=forms.Select(attrs={
            'class': 'form-control',
            'required': 'required',
            'id': 'id_usuario'
        }),
        choices=[]
    )
    libro_id = forms.ChoiceField(
        label='Libro',
        widget=forms.Select(attrs={
            'class': 'form-control',
            'required': 'required',
            'id': 'id_libro'
        }),
        choices=[]
    )
    estado_fisico = forms.ChoiceField(
        label='Estado Físico del Libro',
        choices=[
            ('', 'Seleccione el estado...'),
            ('buen_estado', 'Buen estado'),
            ('danado', 'Dañado'),
            ('paginas_faltantes', 'Páginas faltantes'),
            ('mojado', 'Mojado'),
            ('otro', 'Otro'),
        ],
        required=False,
        widget=forms.Select(attrs={
            'class': 'form-control'
        }),
        help_text='Seleccione el estado físico del libro al devolver'
    )
    observaciones = forms.CharField(
        label='Observaciones',
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': 'Ingrese observaciones sobre el estado del libro (opcional)'
        })
    )
    multa_danio = forms.DecimalField(
        label='Multa por Daños (opcional)',
        required=False,
        max_digits=10,
        decimal_places=2,
        initial=0,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'step': '0.01',
            'min': '0',
            'placeholder': '0.00'
        }),
        help_text='Ingrese el monto de multa por daños si aplica'
    )
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Obtener usuarios con préstamos activos
        from django.contrib.auth.models import User
        usuarios_con_prestamos = User.objects.filter(
            prestamos__estado__in=['prestado', 'vencido']
        ).distinct().order_by('username')
        usuario_choices = [('', 'Seleccione un usuario...')] + [
            (usuario.id, f"{usuario.username} - {usuario.first_name or usuario.email or ''} (ID: {usuario.id})") 
            for usuario in usuarios_con_prestamos
        ]
        self.fields['folio_usuario'].choices = usuario_choices
        
        # Obtener libros prestados
        libros_prestados = Libro.objects.filter(
            prestamos__estado__in=['prestado', 'vencido']
        ).distinct().order_by('titulo')
        libro_choices = [('', 'Seleccione un libro...')] + [
            (libro.id, f"{libro.titulo} (ID: {libro.id})") 
            for libro in libros_prestados
        ]
        self.fields['libro_id'].choices = libro_choices
    
    def clean_folio_usuario(self):
        folio = self.cleaned_data.get('folio_usuario')
        if not folio:
            raise ValidationError('Debe seleccionar un usuario.')
        try:
            folio = int(folio)
        except (ValueError, TypeError):
            raise ValidationError('El ID del usuario debe ser un número válido.')
        return str(folio)
    
    def clean_libro_id(self):
        libro_id = self.cleaned_data.get('libro_id')
        if not libro_id:
            raise ValidationError('Debe seleccionar un libro.')
        try:
            libro_id = int(libro_id)
        except (ValueError, TypeError):
            raise ValidationError('El ID del libro debe ser un número válido.')
        return libro_id
    
    def clean_multa_danio(self):
        multa_danio = self.cleaned_data.get('multa_danio') or 0
        if multa_danio < 0:
            raise ValidationError('La multa por daños no puede ser negativa.')
        return multa_danio
    
    def procesar_devolucion(self):
        """Procesa la devolución del libro."""
        from django.contrib.auth.models import User
        
        folio_usuario = int(self.cleaned_data['folio_usuario'])
        libro_id = self.cleaned_data['libro_id']
        estado_fisico = self.cleaned_data.get('estado_fisico')
        observaciones = self.cleaned_data.get('observaciones')
        multa_danio = self.cleaned_data.get('multa_danio') or 0
        
        # Buscar usuario
        try:
            usuario = User.objects.get(pk=folio_usuario)
        except User.DoesNotExist:
            raise ValidationError(f'No existe un usuario con ID {folio_usuario}.')
        
        # Buscar préstamo activo
        libro = Libro.objects.get(pk=libro_id)
        prestamo = Prestamo.objects.filter(
            libro=libro,
            usuario=usuario,
            estado__in=['prestado', 'vencido']
        ).first()
        
        if not prestamo:
            raise ValidationError(f'No existe un préstamo activo del libro "{libro.titulo}" para el usuario {usuario.username}.')
        
        # Marcar como devuelto con toda la información
        prestamo.marcar_devuelto(
            estado_fisico=estado_fisico,
            observaciones=observaciones,
            multa_danio=multa_danio
        )
        
        return prestamo


class PrestamoForm(forms.Form):
    """Formulario para crear nuevos préstamos de libros."""
    folio_usuario = forms.ChoiceField(
        label='Usuario',
        widget=forms.Select(attrs={
            'class': 'form-control',
            'required': 'required'
        }),
        choices=[]
    )
    libro_id = forms.ChoiceField(
        label='Libro',
        widget=forms.Select(attrs={
            'class': 'form-control',
            'required': 'required'
        }),
        choices=[]
    )
    fecha_devolucion_esperada = forms.DateField(
        label='Fecha de Devolución Esperada',
        widget=forms.DateInput(attrs={
            'type': 'date',
            'class': 'form-control',
            'required': 'required'
        }),
        help_text='Fecha límite para devolver el libro'
    )
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        try:
            # Obtener todos los libros disponibles y crear las opciones
            libros = Libro.objects.all().order_by('titulo')
            libro_choices = [('', 'Seleccione un libro...')] + [(libro.id, f"{libro.titulo} (ID: {libro.id})") for libro in libros]
            self.fields['libro_id'].choices = libro_choices
        except Exception as e:
            # Si hay error, mostrar opción vacía
            self.fields['libro_id'].choices = [('', 'Error al cargar libros...')]
        
        try:
            # Obtener todos los usuarios disponibles y crear las opciones
            from django.contrib.auth.models import User
            usuarios = User.objects.all().order_by('username')
            usuario_choices = [('', 'Seleccione un usuario...')] + [(usuario.id, f"{usuario.username} - {usuario.first_name or usuario.email or ''} (ID: {usuario.id})") for usuario in usuarios]
            self.fields['folio_usuario'].choices = usuario_choices
        except Exception as e:
            # Si hay error, mostrar opción vacía
            self.fields['folio_usuario'].choices = [('', 'Error al cargar usuarios...')]
    
    def clean_folio_usuario(self):
        folio = self.cleaned_data.get('folio_usuario')
        if not folio:
            raise ValidationError('Debe seleccionar un usuario.')
        
        # Asegurar que sea un entero
        try:
            folio = int(folio)
        except (ValueError, TypeError):
            raise ValidationError(f'El ID del usuario debe ser un número válido.')
        
        # Verificar que el usuario existe
        from django.contrib.auth.models import User
        try:
            usuario = User.objects.get(pk=folio)
        except User.DoesNotExist:
            raise ValidationError(f'No existe un usuario con ID {folio}.')
        except Exception as e:
            raise ValidationError(f'Error al buscar el usuario: {str(e)}')
        
        return str(folio)
    
    def clean_libro_id(self):
        libro_id = self.cleaned_data.get('libro_id')
        if not libro_id:
            raise ValidationError('Debe seleccionar un libro.')
        
        # Asegurar que sea un entero
        try:
            libro_id = int(libro_id)
        except (ValueError, TypeError):
            raise ValidationError(f'El ID del libro debe ser un número válido.')
        
        # Verificar que el libro existe
        try:
            libro = Libro.objects.get(pk=libro_id)
        except Libro.DoesNotExist:
            raise ValidationError(f'No existe un libro con ID {libro_id}.')
        except Exception as e:
            raise ValidationError(f'Error al buscar el libro: {str(e)}')
        
        return libro_id
    
    def crear_prestamo(self):
        """Crea un nuevo préstamo."""
        from django.contrib.auth.models import User
        from datetime import timedelta
        from django.utils import timezone
        
        folio_usuario = self.cleaned_data['folio_usuario']
        libro_id = self.cleaned_data['libro_id']
        fecha_devolucion_esperada = self.cleaned_data['fecha_devolucion_esperada']
        
        # Buscar usuario por ID (ya validado en clean_folio_usuario)
        try:
            usuario = User.objects.get(pk=int(folio_usuario))
        except User.DoesNotExist:
            raise ValidationError(f'No existe un usuario con ID {folio_usuario}.')
        except Exception as e:
            raise ValidationError(f'Error al buscar el usuario: {str(e)}')
        
        # Verificar que el libro existe (ya validado en clean_libro_id, pero verificamos de nuevo por seguridad)
        try:
            libro = Libro.objects.get(pk=libro_id)
        except Libro.DoesNotExist:
            raise ValidationError(f'No existe un libro con ID {libro_id}.')
        
        # Verificar que no haya un préstamo activo del mismo libro para el mismo usuario
        prestamo_activo = Prestamo.objects.filter(
            libro=libro,
            usuario=usuario,
            estado__in=['prestado', 'vencido']
        ).first()
        
        if prestamo_activo:
            raise ValidationError(
                f'El usuario {usuario.username} ya tiene un préstamo activo del libro "{libro.titulo}".',
                code='prestamo_duplicado'
            )
        
        # Crear el préstamo
        prestamo = Prestamo.objects.create(
            libro=libro,
            usuario=usuario,
            fecha_devolucion_esperada=fecha_devolucion_esperada,
            estado='prestado'
        )
        
        return prestamo


class CrearUsuarioForm(forms.ModelForm):
    """Formulario para crear usuarios con su perfil completo."""
    first_name = forms.CharField(
        max_length=150,
        label='Nombre',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ingrese el nombre',
            'required': 'required'
        })
    )
    email = forms.EmailField(
        label='Correo Electrónico',
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ingrese el correo electrónico',
            'required': 'required'
        })
    )
    password1 = forms.CharField(
        label='Contraseña',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ingrese la contraseña',
            'required': 'required'
        })
    )
    password2 = forms.CharField(
        label='Confirmar Contraseña',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Confirme la contraseña',
            'required': 'required'
        })
    )
    apellido_paterno = forms.CharField(
        max_length=100,
        label='Apellido Paterno',
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ingrese el apellido paterno'
        })
    )
    apellido_materno = forms.CharField(
        max_length=100,
        label='Apellido Materno',
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ingrese el apellido materno'
        })
    )
    domicilio = forms.CharField(
        max_length=200,
        label='Domicilio',
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ingrese el domicilio'
        })
    )
    telefono = forms.CharField(
        max_length=20,
        label='Teléfono',
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ingrese el teléfono'
        })
    )
    
    class Meta:
        model = User
        fields = ('first_name', 'email', 'password1', 'password2')
    
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise ValidationError('Este correo electrónico ya está en uso.')
        return email
    
    def clean(self):
        cleaned_data = super().clean()
        password1 = cleaned_data.get('password1')
        password2 = cleaned_data.get('password2')
        
        if password1 and password2 and password1 != password2:
            raise ValidationError('Las contraseñas no coinciden.')
        
        return cleaned_data
    
    def save(self, commit=True):
        # Generar username automáticamente basado en el email
        email = self.cleaned_data['email']
        base_username = email.split('@')[0]  # Tomar la parte antes del @
        username = base_username
        
        # Asegurar que el username sea único
        counter = 1
        while User.objects.filter(username=username).exists():
            username = f"{base_username}{counter}"
            counter += 1
        
        user = User.objects.create_user(
            username=username,
            email=email,
            password=self.cleaned_data['password1'],
            first_name=self.cleaned_data['first_name']
        )
        
        if commit:
            # Crear o actualizar el perfil
            perfil, created = Perfil.objects.get_or_create(usuario=user)
            perfil.apellido_paterno = self.cleaned_data.get('apellido_paterno', '')
            perfil.apellido_materno = self.cleaned_data.get('apellido_materno', '')
            perfil.domicilio = self.cleaned_data.get('domicilio', '')
            perfil.telefono = self.cleaned_data.get('telefono', '')
            perfil.save()
        
        return user


class EditarUsuarioForm(forms.ModelForm):
    """Formulario para editar usuarios existentes."""
    first_name = forms.CharField(
        max_length=150,
        label='Nombre',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ingrese el nombre',
            'required': 'required'
        })
    )
    email = forms.EmailField(
        label='Correo Electrónico',
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ingrese el correo electrónico',
            'required': 'required'
        })
    )
    apellido_paterno = forms.CharField(
        max_length=100,
        label='Apellido Paterno',
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ingrese el apellido paterno'
        })
    )
    apellido_materno = forms.CharField(
        max_length=100,
        label='Apellido Materno',
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ingrese el apellido materno'
        })
    )
    domicilio = forms.CharField(
        max_length=200,
        label='Domicilio',
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ingrese el domicilio'
        })
    )
    telefono = forms.CharField(
        max_length=20,
        label='Teléfono',
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ingrese el teléfono'
        })
    )
    
    class Meta:
        model = User
        fields = ('first_name', 'email')
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            # Cargar datos del perfil si existe
            try:
                perfil = self.instance.perfil
                self.fields['apellido_paterno'].initial = perfil.apellido_paterno or ''
                self.fields['apellido_materno'].initial = perfil.apellido_materno or ''
                self.fields['domicilio'].initial = perfil.domicilio or ''
                self.fields['telefono'].initial = perfil.telefono or ''
            except Perfil.DoesNotExist:
                pass
    
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exclude(pk=self.instance.pk).exists():
            raise ValidationError('Este correo electrónico ya está en uso.')
        return email
    
    def save(self, commit=True):
        user = super().save(commit=False)
        if commit:
            user.save()
            # Crear o actualizar el perfil
            perfil, created = Perfil.objects.get_or_create(usuario=user)
            perfil.apellido_paterno = self.cleaned_data.get('apellido_paterno', '')
            perfil.apellido_materno = self.cleaned_data.get('apellido_materno', '')
            perfil.domicilio = self.cleaned_data.get('domicilio', '')
            perfil.telefono = self.cleaned_data.get('telefono', '')
            perfil.save()
        
        return user


class ReporteForm(forms.Form):
    """Formulario para generar reportes administrativos."""
    TIPOS_REPORTE = [
        ('prestamos_fecha', 'Préstamos por Rango de Fechas'),
        ('usuarios_multas', 'Usuarios con Multas'),
        ('libros_mas_prestados', 'Libros Más Prestados'),
        ('devoluciones_tardias', 'Devoluciones Tardías'),
    ]
    
    tipo_reporte = forms.ChoiceField(
        choices=TIPOS_REPORTE,
        label='Tipo de Reporte',
        widget=forms.Select(attrs={
            'class': 'form-control',
            'required': 'required'
        })
    )
    
    fecha_inicio = forms.DateField(
        label='Fecha Inicio',
        required=False,
        widget=forms.DateInput(attrs={
            'type': 'date',
            'class': 'form-control'
        }),
        help_text='Fecha de inicio para el rango (opcional)'
    )
    
    fecha_fin = forms.DateField(
        label='Fecha Fin',
        required=False,
        widget=forms.DateInput(attrs={
            'type': 'date',
            'class': 'form-control'
        }),
        help_text='Fecha de fin para el rango (opcional)'
    )
    
    formato_salida = forms.ChoiceField(
        choices=[
            ('pdf', 'PDF'),
            ('pantalla', 'Pantalla'),
        ],
        label='Formato de Salida',
        initial='pdf',
        widget=forms.Select(attrs={
            'class': 'form-control'
        })
    )
    
    ordenar_por = forms.ChoiceField(
        choices=[
            ('fecha', 'Fecha'),
            ('usuario', 'Usuario'),
            ('libro', 'Libro'),
            ('multa', 'Multa'),
        ],
        label='Ordenar Por',
        required=False,
        widget=forms.Select(attrs={
            'class': 'form-control'
        })
    )
    
    def clean(self):
        cleaned_data = super().clean()
        fecha_inicio = cleaned_data.get('fecha_inicio')
        fecha_fin = cleaned_data.get('fecha_fin')
        tipo_reporte = cleaned_data.get('tipo_reporte')
        
        # Validar que si se especifica fecha_inicio o fecha_fin, ambas deben estar presentes
        if fecha_inicio or fecha_fin:
            if not fecha_inicio:
                raise ValidationError('Si especifica fecha fin, debe especificar fecha inicio.')
            if not fecha_fin:
                raise ValidationError('Si especifica fecha inicio, debe especificar fecha fin.')
            if fecha_inicio > fecha_fin:
                raise ValidationError('La fecha inicio no puede ser mayor que la fecha fin.')
        
        # Algunos reportes requieren fechas
        if tipo_reporte in ['prestamos_fecha', 'devoluciones_tardias']:
            if not fecha_inicio or not fecha_fin:
                raise ValidationError('Este tipo de reporte requiere especificar un rango de fechas.')
        
        return cleaned_data

