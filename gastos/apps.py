"""Configura la aplicación de JustSave."""

from django.apps import AppConfig


class GastosConfig(AppConfig):
    """Define la configuración de la aplicación."""
    name = 'gastos'

    def ready(self):
        """Carga las señales de la aplicación cuando se inicia Django."""
        from . import signals
