# Generated manually

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('libros', '0008_prestamo'),
    ]

    operations = [
        migrations.AddField(
            model_name='prestamo',
            name='estado_fisico',
            field=models.CharField(blank=True, choices=[('buen_estado', 'Buen estado'), ('danado', 'Dañado'), ('paginas_faltantes', 'Páginas faltantes'), ('mojado', 'Mojado'), ('otro', 'Otro')], help_text='Estado físico del libro al devolver', max_length=30, null=True),
        ),
        migrations.AddField(
            model_name='prestamo',
            name='multa_danio',
            field=models.DecimalField(decimal_places=2, default=0, help_text='Multa por daños al libro', max_digits=10),
        ),
        migrations.AddField(
            model_name='prestamo',
            name='multa_pagada',
            field=models.BooleanField(default=False, help_text='Indica si la multa ha sido pagada'),
        ),
        migrations.AddField(
            model_name='prestamo',
            name='multa_retraso',
            field=models.DecimalField(decimal_places=2, default=0, help_text='Multa por retraso en días', max_digits=10),
        ),
    ]





