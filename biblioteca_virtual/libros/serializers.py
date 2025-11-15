import os
import ssl
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen

from django.contrib.auth.models import User
from django.core.files.base import ContentFile
from rest_framework import serializers

from .models import Autor, Calificación, Genero, Libro, Reseña


class AutorReadSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)
    libros_count = serializers.SerializerMethodField()
    foto = serializers.ImageField(read_only=True)
    foto_url = serializers.SerializerMethodField()

    class Meta:
        model = Autor
        fields = ['id', 'nombre', 'nacionalidad', 'biografia', 'foto', 'foto_url', 'libros_count']
        read_only_fields = ['foto', 'foto_url', 'libros_count']

    def get_libros_count(self, obj):
        return obj.libros.count()

    def get_foto_url(self, obj):
        if obj.foto:
            request = self.context.get('request')
            url = obj.foto.url
            if request:
                return request.build_absolute_uri(url)
            return url
        return None


class AutorWriteSerializer(serializers.ModelSerializer):
    foto = serializers.ImageField(required=False, allow_null=True)
    foto_url = serializers.URLField(required=False, allow_blank=True)

    class Meta:
        model = Autor
        fields = ['nombre', 'nacionalidad', 'biografia', 'foto', 'foto_url']
        extra_kwargs = {
            'nacionalidad': {'required': False, 'allow_blank': True},
            'biografia': {'required': False, 'allow_blank': True},
        }

    def validate(self, attrs):
        attrs = super().validate(attrs)
        foto = attrs.get('foto')
        foto_url = attrs.get('foto_url') or ''
        if foto and foto_url:
            raise serializers.ValidationError({'foto_url': 'Elige subir un archivo o indicar una URL, no ambos.'})
        if foto_url and not foto_url.strip():
            attrs['foto_url'] = ''
        return attrs

    def _assign_photo_from_url(self, instance, foto_url):
        if not foto_url:
            return
        request = Request(foto_url, headers={'User-Agent': 'Mozilla/5.0'})
        try:
            with urlopen(request, timeout=10, context=ssl.create_default_context()) as response:
                content_type = response.info().get_content_type()
                if not content_type.startswith('image'):
                    raise serializers.ValidationError({'foto_url': 'La URL no apunta a una imagen válida.'})
                data = response.read()
        except (URLError, HTTPError, ValueError) as exc:
            raise serializers.ValidationError({'foto_url': 'No se pudo descargar la imagen indicada.'}) from exc

        if len(data) > 5 * 1024 * 1024:
            raise serializers.ValidationError({'foto_url': 'La imagen supera el tamaño máximo (5 MB).'})

        filename = os.path.basename(urlparse(foto_url).path) or 'foto_externa.jpg'
        instance.foto.save(filename, ContentFile(data), save=False)

    def create(self, validated_data):
        foto = validated_data.pop('foto', None)
        foto_url = validated_data.pop('foto_url', '')
        autor = Autor.objects.create(**validated_data)
        if foto:
            autor.foto = foto
        elif foto_url:
            self._assign_photo_from_url(autor, foto_url)
        autor.save()
        return autor

    def update(self, instance, validated_data):
        foto_provided = 'foto' in validated_data
        foto = validated_data.pop('foto', None)
        foto_url = validated_data.pop('foto_url', '')

        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        if foto_provided:
            if foto is None:
                instance.foto.delete(save=False)
                instance.foto = None
            else:
                instance.foto = foto
        elif foto_url:
            instance.foto.delete(save=False)
            self._assign_photo_from_url(instance, foto_url)

        instance.save()
        return instance


class AutorJsonRequestSerializer(serializers.Serializer):
    nombre = serializers.CharField(max_length=100)
    nacionalidad = serializers.CharField(required=False, allow_blank=True, max_length=100)
    biografia = serializers.CharField(required=False, allow_blank=True)
    foto_url = serializers.URLField(required=False, allow_blank=True)


class GeneroSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)
    libros_count = serializers.SerializerMethodField()

    class Meta:
        model = Genero
        fields = ['id', 'nombre', 'libros_count']
        read_only_fields = ['id', 'libros_count']

    def get_libros_count(self, obj):
        return obj.libros.count()


class LibroSerializer(serializers.ModelSerializer):
    usuario_subio = serializers.HiddenField(default=serializers.CurrentUserDefault())
    autor = AutorReadSerializer(read_only=True)
    autor_id = serializers.PrimaryKeyRelatedField(
        queryset=Autor.objects.all(), source='autor', write_only=True, required=False
    )
    generos = GeneroSerializer(many=True, read_only=True)
    generos_id = serializers.PrimaryKeyRelatedField(
        many=True, queryset=Genero.objects.all(), source='generos', write_only=True, required=False
    )

    class Meta:
        model = Libro
        fields = [
            'id', 'titulo', 'fecha_emision', 'descripcion', 'isbn', 'editorial', 'idioma', 'paginas',
            'pdf_url', 'imagen_portada', 'autor', 'autor_id', 'generos', 'generos_id',
            'usuario_subio'
        ]
        read_only_fields = ['id']

    def validate_isbn(self, value):
        queryset = Libro.objects.filter(isbn=value)
        if self.instance:
            queryset = queryset.exclude(pk=self.instance.pk)
        if queryset.exists():
            raise serializers.ValidationError('El ISBN ya está registrado en otro libro.')
        return value

    def validate(self, attrs):
        data = super().validate(attrs)
        autor = data.get('autor') or (self.instance.autor if self.instance else None)
        if not autor:
            raise serializers.ValidationError({'autor_id': 'Debes seleccionar un autor valido.'})

        # Los géneros son opcionales ahora
        return data

    def create(self, validated_data):
        generos = validated_data.pop('generos', [])
        libro = super().create(validated_data)
        if generos:
            libro.generos.set(generos)
        return libro

    def update(self, instance, validated_data):
        generos = validated_data.pop('generos', None)
        libro = super().update(instance, validated_data)
        if generos is not None:
            libro.generos.set(generos)
        return libro


class LibroGeneroAsignacionSerializer(serializers.Serializer):
    generos_id = serializers.PrimaryKeyRelatedField(
        many=True, queryset=Genero.objects.all(), write_only=True
    )


class LibroAutorAsignacionSerializer(serializers.Serializer):
    autor_id = serializers.PrimaryKeyRelatedField(queryset=Autor.objects.all())


class LibroArchivoSerializer(serializers.Serializer):
    archivo = serializers.FileField()


class ISBNValidoSerializer(serializers.Serializer):
    isbn = serializers.CharField()
    disponible = serializers.BooleanField()


class LibroEstadisticasSerializer(serializers.Serializer):
    total = serializers.IntegerField()
    por_genero = serializers.DictField(child=serializers.IntegerField())
    promedio_calificaciones = serializers.FloatField(allow_null=True)


class CalificacionSerializer(serializers.ModelSerializer):
    usuario = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = Calificación
        fields = ['id', 'libro', 'usuario', 'puntaje', 'comentario', 'fecha']
        read_only_fields = ['id', 'usuario', 'fecha', 'libro']

    def validate_puntaje(self, value):
        if value < 1 or value > 5:
            raise serializers.ValidationError('El puntaje debe estar entre 1 y 5.')
        return value

    def create(self, validated_data):
        libro = validated_data['libro']
        usuario = validated_data['usuario']
        if Calificación.objects.filter(libro=libro, usuario=usuario).exists():
            raise serializers.ValidationError('Ya has calificado este libro.')
        return super().create(validated_data)


class ResenaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Reseña
        fields = '__all__'


class RegistroSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ('username', 'email', 'password')

    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data.get('email'),
            password=validated_data['password']
        )
        return user


class RegistroResponseSerializer(serializers.Serializer):
    mensaje = serializers.CharField()


class AnalisisResponseSerializer(serializers.Serializer):
    total_calificaciones = serializers.IntegerField()
    promedio_por_genero = serializers.DictField(child=serializers.FloatField())
    promedio_por_autor = serializers.DictField(child=serializers.FloatField())
    recomendados_por_genero = serializers.DictField(
        child=serializers.ListField(child=serializers.CharField())
    )
    grafico_genero_base64 = serializers.CharField()
    grafico_autor_base64 = serializers.CharField()
    csv_path = serializers.CharField()


class PromedioResponseSerializer(serializers.Serializer):
    libro = serializers.IntegerField()
    promedio = serializers.FloatField(allow_null=True)
