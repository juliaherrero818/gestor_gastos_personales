import uuid
from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator


class Perfil(models.Model):
    id = models.UUIDField(
        primary_key = True,
        default = uuid.uuid4,
        editable = False
    )

    first_name = models.CharField(max_length = 100)
    last_name = models.CharField(max_length = 100)
    date_joined = models.DateTimeField(auto_now_add = True)
    is_active = models.BooleanField(default = True)
    user = models.OneToOneField(User, on_delete = models.CASCADE)

    class Meta:
        verbose_name = "Perfil"
        verbose_name_plural = "Perfiles"

    def __str__(self):
        return f"{self.first_name} {self.last_name}"



class Categoria(models.Model):
    INCOME = "income"
    EXPENSE = "expense"

    TYPE_CHOICES = [
        (INCOME, 'Income'),
        (EXPENSE, 'Expense')
    ]

    id = models.UUIDField(
        primary_key = True,
        default = uuid.uuid4,
        editable = False
    )

    user = models.ForeignKey(User, on_delete = models.CASCADE)
    name = models.TextField()
    description = models.TextField(blank = True)
    type = models.CharField(max_length = 10, choices = TYPE_CHOICES)
    is_default = models.BooleanField(default = False)

    class Meta:
        verbose_name = "Categoría"
        verbose_name_plural = "Categorías"

    def __str__(self):
        return self.name



class Transaccion(models.Model):
    id = models.UUIDField(
        primary_key = True,
        default = uuid.uuid4,
        editable = False
    )

    user = models.ForeignKey(User, on_delete = models.CASCADE)
    category = models.ForeignKey(
        Categoria,
        on_delete = models.SET_NULL,
        null = True,
        blank = True
    )
    concept = models.TextField()
    amount = models.DecimalField(max_digits = 10, decimal_places = 2)
    date = models.DateField()
    description = models.TextField(blank = True)
    creation_date = models.DateTimeField(auto_now_add = True)

    class Meta:
        verbose_name = "Transacción"
        verbose_name_plural = "Transacciones"

    def __str__(self):
        return self.concept



class Presupuesto(models.Model):
    MONTH_CHOICES = [
        (1, 'Enero'),
        (2, 'Febrero'),
        (3, 'Marzo'),
        (4, 'Abril'),
        (5, 'Mayo'),
        (6, 'Junio'),
        (7, 'Julio'),
        (8, 'Agosto'),
        (9, 'Septiembre'),
        (10, 'Octubre'),
        (11, 'Noviembre'),
        (12, 'Diciembre'),
    ]
    
    PERIOD_CHOICES = [
        ('monthly', 'Mensual'),
        ('yearly', 'Anual'),
    ]


    id = models.UUIDField(
        primary_key = True,
        default = uuid.uuid4,
        editable = False
    )

    period_type = models.CharField(
        max_length = 10,
        choices = PERIOD_CHOICES,
        default = 'monthly'
    )

    user = models.ForeignKey(User, on_delete = models.CASCADE)
    category = models.ForeignKey(
        Categoria,
        on_delete = models.SET_NULL,
        null = True,
        blank = True
    )

    month = models.IntegerField(
        choices = MONTH_CHOICES,
        null = True,
        blank = True
    )
    year = models.IntegerField()
    amount = models.DecimalField(
        max_digits = 10, 
        decimal_places = 2,
        validators = [MinValueValidator(0.01)]
    )

    class Meta:
        verbose_name = "Presupuesto"
        verbose_name_plural = "Presupuestos"

    def __str__(self):
        return f"{self.get_period_type_display()} - {self.year} - {self.amount} €"

