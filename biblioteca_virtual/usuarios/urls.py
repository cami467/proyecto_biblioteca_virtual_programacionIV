from django.urls import path

from .views import (
    AccesoDenegadoView,
    LoginUsuarioView,
    LogoutUsuarioView,
    RegistroUsuarioView,
    perfil_usuario,
)

app_name = 'usuarios'

urlpatterns = [
    path('login/', LoginUsuarioView.as_view(), name='login'),
    path('logout/', LogoutUsuarioView.as_view(), name='logout'),
    path('registro/', RegistroUsuarioView.as_view(), name='registro'),
    path('perfil/', perfil_usuario, name='perfil'),
    path('acceso-denegado/', AccesoDenegadoView.as_view(), name='acceso_denegado'),
]















