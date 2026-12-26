"""Gestiona de forma automática los datos de todos los usuarios."""

from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User
from .models import Categoria, Perfil
import logging
from django.contrib.auth.signals import user_logged_in, user_logged_out

logger = logging.getLogger('justsave')


@receiver(post_save, sender = User)
def crear_categorias_predeterminadas(sender, instance, created, **kwargs):
    """Crea el perfil y las categorias predeterminadas al registrar un usuario y actualiza sus datos."""
    if created:
        Perfil.objects.create(
            user = instance,
            first_name = instance.first_name,
            last_name = instance.last_name
        )

        categorias_gastos = [
            "Alimentación",
            "Transporte",
            "Vivienda",
            "Educación",
            "Deporte",
            "Ocio y cultura",
            "Salud",
            "Ropa",
            "Comunicaciones",
            "Otros gastos"
        ]

        categorias_ingresos = [
            "Salario",
            "Prestaciones",
            "Inversiones",
            "Ventas",
            "Otros ingresos"
        ]
    
        for nombre in categorias_gastos:
            Categoria.objects.create(
                user = instance,
                name = nombre,
                type = Categoria.EXPENSE,
                is_default = True
            )
        
        for nombre in categorias_ingresos:
            Categoria.objects.create(
                user = instance,
                name = nombre,
                type = Categoria.INCOME,
                is_default = True
            )
    
    else:
        perfil = Perfil.objects.filter(user = instance).first()

        if perfil:
            perfil.first_name = instance.first_name
            perfil.last_name = instance.last_name
            perfil.save()


@receiver(user_logged_in)
def registrar_inicio_sesion(sender, request, user, **kwargs):
    """Registra el inicio de sesión correcto de un usuario."""
    logger.info(
        "Inicio de sesión correcto del usuario '%s'.",
        user.username
    )


@receiver(user_logged_out)
def registrar_cierre_sesion(sender, request, user, **kwargs):
    """Registra el cierre de sesión de un usuario."""
    logger.info(
        "Cierre de sesión del usuario '%s'.",
        user.username
    )