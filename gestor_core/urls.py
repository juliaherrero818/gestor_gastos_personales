from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import path
from gastos import views
from gastos.forms import CustomLoginForm

urlpatterns = [
    path('admin/', admin.site.urls),

    path('registro/', views.registro, name = 'registro'),
    path(
        'login/',
        auth_views.LoginView.as_view(
            template_name = 'registration/login.html',
            authentication_form = CustomLoginForm,
        ),
        name = 'login',
    ),
    path('logout/', auth_views.LogoutView.as_view(), name = 'logout'),


    path('', views.portada, name = 'portada'),
    path('inicio/', views.inicio, name = 'inicio'),

    path(
        'analisis/',
        views.analisis_financiero,
        name = 'analisis_financiero'
    ),


    path('categorias/', views.listar_categorias, name = 'listar_categorias'),
    path('categorias/crear/', views.crear_categoria, name = 'crear_categoria'),
    path('categorias/editar/<uuid:id>/', views.editar_categoria, name = 'editar_categoria'),
    path('categorias/eliminar/<uuid:id>/', views.eliminar_categoria, name = 'eliminar_categoria'),


    path('transacciones/', views.listar_transacciones, name = 'listar_transacciones'),
    path('transacciones/<uuid:id>/', views.detalle_transaccion, name = 'detalle_transaccion'),
    path('transacciones/crear/', views.crear_transaccion, name = 'crear_transaccion'),
    path('transacciones/editar/<uuid:id>/', views.editar_transaccion, name = 'editar_transaccion'),
    path('transacciones/eliminar/<uuid:id>/', views.eliminar_transaccion, name = 'eliminar_transaccion'),
    

    path('presupuestos/', views.listar_presupuestos, name = 'listar_presupuestos'),
    path('presupuestos/<uuid:id>/', views.detalle_presupuesto, name = 'detalle_presupuesto'),
    path('presupuestos/crear/', views.crear_presupuesto, name = 'crear_presupuesto'),
    path('presupuestos/editar/<uuid:id>/', views.editar_presupuesto, name = 'editar_presupuesto'),
    path('presupuestos/eliminar/<uuid:id>/', views.eliminar_presupuesto, name = 'eliminar_presupuesto'),
]


