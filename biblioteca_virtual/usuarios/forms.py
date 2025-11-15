from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User

from .models import Perfil


class RegistroForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault('class', 'form-control')
            if field.required:
                field.widget.attrs['required'] = 'required'
    
    def save(self, commit=True):
        user = super().save(commit=False)
        if commit:
            user.save()
            # Todos los usuarios registrados son usuarios regulares por defecto
            # No se asigna ningún grupo especial (usuario normal)
        
        return user


class PerfilForm(forms.ModelForm):
    first_name = forms.CharField(max_length=150, required=False, label='Nombre')
    last_name = forms.CharField(max_length=150, required=False, label='Apellido')
    email = forms.EmailField(required=False, label='Correo')
    username = forms.CharField(max_length=150, required=True, label='Usuario')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.usuario:
            self.fields['first_name'].initial = self.instance.usuario.first_name
            self.fields['last_name'].initial = self.instance.usuario.last_name
            self.fields['email'].initial = self.instance.usuario.email
            self.fields['username'].initial = self.instance.usuario.username
        for field in self.fields.values():
            field.widget.attrs.setdefault('class', 'form-control')

    class Meta:
        model = Perfil
        fields = ('biografia', 'avatar')
        widgets = {
            'biografia': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
        }

    def clean_username(self):
        username = self.cleaned_data.get('username')
        if username:
            # Verificar si el username ya existe para otro usuario
            existing_user = User.objects.filter(username=username).exclude(id=self.instance.usuario.id).first()
            if existing_user:
                raise forms.ValidationError("Este nombre de usuario ya está en uso.")
        return username

    def save(self, commit=True):
        perfil = super().save(commit=False)
        if commit:
            perfil.save()
            # Actualizar campos del usuario solo si han cambiado
            usuario = perfil.usuario
            if usuario.first_name != self.cleaned_data['first_name']:
                usuario.first_name = self.cleaned_data['first_name']
            if usuario.last_name != self.cleaned_data['last_name']:
                usuario.last_name = self.cleaned_data['last_name']
            if usuario.email != self.cleaned_data['email']:
                usuario.email = self.cleaned_data['email']
            if usuario.username != self.cleaned_data['username']:
                usuario.username = self.cleaned_data['username']
            usuario.save()
        return perfil


class LoginForm(AuthenticationForm):
    rol = forms.CharField(
        required=True,
        widget=forms.HiddenInput(),
        label='Rol'
    )
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            if field.widget.__class__.__name__ != 'HiddenInput':
                field.widget.attrs.setdefault('class', 'form-control')
                field.widget.attrs.setdefault('required', 'required')
    
    def clean_rol(self):
        """Validar que se haya seleccionado un rol."""
        rol = self.cleaned_data.get('rol', '').strip()
        if not rol:
            raise forms.ValidationError("Debes seleccionar un rol para iniciar sesión.")
        if rol not in ['administrador', 'usuario']:
            raise forms.ValidationError("Rol inválido. Debes seleccionar 'Administrador' o 'Usuario'.")
        return rol
    
    def clean(self):
        cleaned_data = super().clean()
        rol = cleaned_data.get('rol')
        
        # Validar que se haya seleccionado un rol
        if not rol:
            raise forms.ValidationError("Debes seleccionar un rol para iniciar sesión.")
        
        # Validar que el rol seleccionado coincida con el tipo de usuario
        if hasattr(self, 'user_cache') and self.user_cache and rol:
            user = self.user_cache
            es_administrador = user.groups.filter(name='AdminBibliotecario').exists()
            
            # Si se seleccionó "administrador" pero el usuario NO es administrador
            if rol == 'administrador' and not es_administrador:
                raise forms.ValidationError("El usuario seleccionado no tiene permisos de administrador.")
            
            # Si se seleccionó "usuario" pero el usuario SÍ es administrador
            if rol == 'usuario' and es_administrador:
                raise forms.ValidationError("Este usuario es administrador. Debes seleccionar el rol 'Administrador'.")
        
        return cleaned_data

