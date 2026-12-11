from django.contrib import admin
from .models import Perfil, Categoria, Transaccion, Presupuesto

admin.site.register(Perfil)
admin.site.register(Categoria)
admin.site.register(Transaccion)
admin.site.register(Presupuesto)
