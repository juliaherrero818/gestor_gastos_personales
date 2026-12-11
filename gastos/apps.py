from django.apps import AppConfig


class GastosConfig(AppConfig):
    name = 'gastos'

    def ready(self):
        from . import signals
