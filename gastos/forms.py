"""Contiene todos los formularios para gestionar usuarios, categorías, transacciones y presupeustos."""

from django import forms
from .models import Categoria, Transaccion, Presupuesto
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User
import logging

logger = logging.getLogger('justsave')


class CategoriaForm(forms.ModelForm):
    """Formulario para crear y edtitar categorias, ya sean ingresos o gastos."""
    type = forms.ChoiceField(
        choices = [
            ('income', 'Ingreso'),
            ('expense', 'Gasto')
        ],
        label = 'Tipo de categoría'
    )


    class Meta:
        model = Categoria
        fields = ['name', 'description', 'type']

        widgets = {
            'name': forms.TextInput(),
        }

        labels = {
            'name': 'Nombre',
            'description': 'Descripción adicional'
        }

   
class CategoriaSelect(forms.Select):
    """Herramienta para identificar el tipo de cada categoria."""
    def create_option(
        self, name, value, label, selected, index,
        subindex = None, attrs = None
    ):

        """Personaliza las opciones de la categoría según el tipo (ingreso o gasto)."""
        option = super().create_option(
            name, value, label, selected, index, subindex, attrs 
        )

        if hasattr(value, 'instance'):
            option['attrs']['data-type'] = value.instance.type
        
        return option



class TransaccionForm(forms.ModelForm):
    """Formulario para crear y editar transacciones economicas (movimientos)."""
    tipo = forms.ChoiceField(
        choices = [
            ('income', 'Ingreso'),
            ('expense', 'Gasto')
        ],
        label = 'Tipo de movimiento'
    )

    class Meta:
        model = Transaccion
        fields = ['concept', 'category', 'amount', 'date', 'description']

        widgets = {
            'date': forms.DateInput(attrs = {'type': 'date'}),
            'category': CategoriaSelect()
        }

        labels = {
            'concept': 'Concepto',
            'category': 'Categoría',
            'amount': 'Importe',
            'date': 'Fecha',
            'description': 'Descripción adicional'
        }

    
    def __init__(self, *args, **kwargs):
        """Inicializa el formulario y filtra las categorias del usuario."""
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)

        if user:
            self.fields['category'].queryset = Categoria.objects.filter(
                user = user,
            )
    
    def clean(self):
        """Comprueba que la categoria corresponda al tipo de movimiento"""
        clean_data = super().clean()

        tipo = clean_data.get('tipo')
        categoria = clean_data.get('category')

        if tipo and categoria:
            if categoria.type != tipo:
                self.add_error(
                    'category',
                    'La categoría no corresponde al tipo de movimiento seleccionado'
                )
        
        return clean_data
      


class PresupuestoForm(forms.ModelForm):
    """Formulario para crear y validar presupuestos."""

    tipo_presupuesto = forms.ChoiceField(
        choices = [
            ('general', 'Presupuesto general'),
            ('category', 'Presupuesto por categoría')
        ],
        label = 'Tipo de presupuesto'
    )

    class Meta:
        model = Presupuesto
        fields = ['period_type', 'category', 'month', 'year', 'amount']

        labels = {
            'period_type': 'Tipo de periodo',
            'category': 'Categoría',
            'month': 'Mes',
            'year': 'Año',
            'amount': 'Objetivo de gasto (€)',
        }
    
    
    def clean(self):
        """Valida los datos del presupuesto"""
        clean_data = super().clean()

        period_type = clean_data.get('period_type')
        month = clean_data.get('month')
        tipo_presupuesto = clean_data.get('tipo_presupuesto')
        category = clean_data.get('category')

        if period_type == 'monthly' and not month:
            self.add_error('month', 'El mes es obligatorio para presupuestos mensuales')
        
        if period_type == 'yearly' and month:
            self.add_error('month', 'Los presupuestos anuales no deben tener un mes')
        
        if tipo_presupuesto == 'category' and not category:
            self.add_error(
                'category',
                'Debes seleccionar una categoría'
            )
        
        if tipo_presupuesto == 'general':
            clean_data['category'] = None
        
        return clean_data
    
    
    def __init__(self, *args, **kwargs):
        """Inicializa el fomulario y filtra las categorías de gastos de cada usuario."""
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)

        if user:
            self.fields['category'].queryset = Categoria.objects.filter(
                user = user,
                type = Categoria.EXPENSE
            )
        


class CustomLoginForm(AuthenticationForm):
    """Formulario personalizado para iniciar sesión en el programa."""
    error_messages = {
        "invalid_login": "Las credenciales introducidas no coinciden con ninguna cuenta",
        "inactive": "Esta cuenta está desactivada"
    }

    def __init__(self, *args, **kwargs):
        """Inicializa el formulario y personaliza los campos."""
        super().__init__(*args, **kwargs)

        self.fields["username"].label = 'Nombre de usuario'
        self.fields["password"].label = 'Contraseña'
    
    def clean(self):
        """Comprueba las credenciales y registra los intentos fallidos."""
        try:
            return super().clean()
        except forms.ValidationError:
            usuario = self.data.get(self.username_field, 'desconocido')

            logger.warning(
                "Inicio de sesión fallido del usuario '%s'.",
                usuario
            )
            raise
        


class CustomRegistroForm(UserCreationForm):
    """Formulario personalizado para registrar nuevos usuarios en el programa."""
    error_messages = {
        "password_mismatch": "Las contraseñas introducidas no son iguales",
    }

    def __init__(self, *args, **kwargs):
        """Inicializa el formulario y personaliza los campos y mensajes correspondientes."""
        super().__init__(*args, **kwargs)

        self.fields["username"].label = 'Nombre de usuario'
        self.fields["username"].help_text = (
            'El nombre de usuario no puede superar los 150 caracteres '
            'y solo puede contener letras, números y @/./+/-/_.'
        )

        self.fields["username"].error_messages = {
            "unique": (
                'Este nombre de usuario ya está ocupado. '
                'Por favor, elige otro nombre de usuario. '
            ),
            "required": "Debes elegir un nombre de usuario"
        }

        self.fields["password1"].label = 'Contraseña'
        self.fields["password1"].help_text = (
            'La contraseña debe contener al menos 8 caracteres. '
            'No debe ser demasiado similar a tus datos personales. '
            'No debe ser una contraseña habitual. '
            'No debe estar formada únicamente por números.'
        )

        self.fields["password2"].label = 'Confirmar contraseña'
        self.fields["password2"].help_text = (
            'Introduce de nuevo la contraseña para confirmarla.'
        )
    
    def clean_username(self):
        """Comprueba que el nombre de usuario no esté ya registrado."""
        username = self.cleaned_data["username"]

        if User.objects.filter(username__iexact = username).exists():
            raise forms.ValidationError(
                'Este nombre de usuario ya está ocupado. '
                'Por favor, elige otro nombre de usuario. '
            )
        return username
    
    def _post_clean(self):
        """Comprueba los datos y registra errores de validación de la contraseña."""
        super()._post_clean()

        errores = self.errors.as_data().get('password2', [])

        for error in errores:
            if error.code != 'password_mismatch':
                logger.warning(
                    "Registro rechazado: la contraseña no cumple con los requisitos de seguridad."
                )
                break


