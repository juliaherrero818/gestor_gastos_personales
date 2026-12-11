from django import forms
from .models import Categoria, Transaccion, Presupuesto
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.forms import UserCreationForm


class CategoriaForm(forms.ModelForm):
    class Meta:
        model = Categoria
        fields = ['name', 'description', 'type']


class TransaccionForm(forms.ModelForm):
    class Meta:
        model = Transaccion
        fields = ['concept', 'category', 'amount', 'date', 'description']


class PresupuestoForm(forms.ModelForm):
    class Meta:
        model = Presupuesto
        fields = ['category', 'month', 'year', 'amount']


class CustomLoginForm(AuthenticationForm):
    error_messages = {
        "invalid_login": "Las credenciales introducidas no coinciden con ninguna cuenta",
        "inactive": "Esta cuenta está desactivada"
    }


class CustomRegistroForm(UserCreationForm):
    error_messages = {
        "password_mismatch": "Las contraseñas introducidas no son iguales",
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].error_messages = {
            "unique": "Este nombre de usuario ya está ocupado",
            "required": "Debes elegir un nombre de usuario"
        }

