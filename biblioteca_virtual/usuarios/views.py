from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.views.generic import CreateView, TemplateView

from .forms import LoginForm, PerfilForm, RegistroForm
from .models import Perfil


class RegistroUsuarioView(CreateView):
    template_name = 'usuarios/registro.html'
    form_class = RegistroForm
    success_url = reverse_lazy('usuarios:login')
    
    def form_valid(self, form):
        # Guardar el usuario con el rol asignado
        # Agregar mensaje de éxito ANTES del redirect
        messages.success(self.request, 'Registro exitoso. Por favor, inicia sesión con tus credenciales.')
        # Llamar al método padre que hace el redirect
        return super().form_valid(form)


class LoginUsuarioView(LoginView):
    template_name = 'usuarios/login.html'
    form_class = LoginForm
    
    # Rate limiting básico implementado a nivel de REST Framework en settings
    # Para mejor control, considerar usar django-ratelimit


class LogoutUsuarioView(LogoutView):
    next_page = reverse_lazy('usuarios:login')


@login_required
def perfil_usuario(request):
    perfil, _ = Perfil.objects.get_or_create(usuario=request.user)
    if request.method == 'POST':
        form = PerfilForm(request.POST, request.FILES, instance=perfil)
        if form.is_valid():
            form.save()
            return redirect('usuarios:perfil')
    else:
        form = PerfilForm(instance=perfil)
    return render(request, 'usuarios/perfil.html', {'form': form})


class AccesoDenegadoView(TemplateView):
    template_name = 'usuarios/acceso_denegado.html'

