from django.shortcuts import render, get_object_or_404, redirect
from .models import Categoria, Transaccion, Presupuesto
from .forms import CategoriaForm, TransaccionForm, PresupuestoForm, CustomRegistroForm
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.utils import timezone

@login_required
def inicio(request):
    hoy = timezone.localdate()

    meses = [
        'enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio',
        'julio', 'agosto', 'septiembre', 'octubre', 'novimebre', 'diciembre'
    ]
    mes_actual = meses[hoy.month - 1].capitalize()

    transacciones = Transaccion.objects.filter(
        user = request.user,
        date__year = hoy.year,
        date__month = hoy.month
    )

    ingresos = transacciones.filter(
        category__type = Categoria.INCOME
    ).aggregate(total = Sum('amount'))['total'] or 0

    gastos = transacciones.filter(
        category__type = Categoria.EXPENSE
    ).aggregate(total = Sum('amount'))['total'] or 0

    saldo = ingresos - gastos

    gastos_categoria = transacciones.filter(
        category__type = Categoria.EXPENSE
    ).values(
        'category__name'
    ).annotate(
        total = Sum('amount')
    ).order_by('-total')

    return render(request, 'inicio.html', {
        'ingresos': ingresos,
        'gastos': gastos,
        'saldo': saldo,
        'gastos_categoria': gastos_categoria,
        'mes_actual': mes_actual
    })


@login_required
def analisis_financiero(request):
    hoy = timezone.localdate()

    meses = [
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
        (12, 'Diciembre')
    ]

    tipo_periodo = request.GET.get('periodo', 'mensual')
    mes = int(request.GET.get('mes', hoy.month))
    año = int(request.GET.get('año', hoy.year))

    transacciones = Transaccion.objects.filter(
        user = request.user,
        date__year = año
    )

    evolucion_mensual = []

    for numero, nombre in meses:
        movimiento_mes = Transaccion.objects.filter(
            user = request.user,
            date__year = año,
            date__month = numero
        )

        ingresos_mes = movimiento_mes.filter(
            category__type = Categoria.INCOME
        ). aggregate(total = Sum('amount'))['total'] or 0

        gastos_mes = movimiento_mes.filter(
            category__type = Categoria.EXPENSE
        ). aggregate(total = Sum('amount'))['total'] or 0

        evolucion_mensual.append({
            'mes': nombre,
            'ingresos': ingresos_mes,
            'gastos': gastos_mes
        })
    


    if tipo_periodo == 'mensual':
        transacciones = transacciones.filter(date__month = mes)

    ingresos = transacciones.filter(
        category__type = Categoria.INCOME
    ).aggregate(total = Sum('amount'))['total'] or 0

    gastos = transacciones.filter(
        category__type = Categoria.EXPENSE
    ).aggregate(total = Sum('amount'))['total'] or 0

    saldo = ingresos - gastos

    movimientos = transacciones.order_by('-date')

    gastos_categoria = transacciones.filter(
        category__type = Categoria.EXPENSE
    ).values(
        'category__name'
    ).annotate(
        total = Sum('amount')
    ).order_by('-total')

    return render(request, 'analisis/analisis.html', {
        'tipo_periodo': tipo_periodo,
        'mes': mes,
        'año': año,
        'meses': meses,
        'ingresos': ingresos,
        'gastos': gastos,
        'saldo': saldo,
        'movimientos': movimientos,
        'gastos_categoria': gastos_categoria,
        'evolucion_mensual': evolucion_mensual
    })


@login_required
def listar_categorias(request):
    categorias = Categoria.objects.filter(user = request.user)
    return render(request, 'categorias/lista.html', {
        'categorias': categorias
    })



@login_required
def crear_categoria(request):
    if request.method == 'POST':
        form = CategoriaForm(request.POST)

        if form.is_valid():
            categoria = form.save(commit = False)
            categoria.user = request.user
            categoria.is_default = False
            categoria.save()
            return redirect('listar_categorias')
    
    else:
        form = CategoriaForm()
    
    return render (request, 'categorias/formulario.html', {
        'form': form,
        'titulo': 'Crear categoría'
    })


@login_required
def editar_categoria(request, id):
    categoria = get_object_or_404(Categoria, id = id, user = request.user)

    if request.method == 'POST':
        form = CategoriaForm(request.POST, instance = categoria)

        if form.is_valid():
            form.save()
            return redirect('listar_categorias')
    
    else:
        form = CategoriaForm(instance = categoria)
    
    return render (request, 'categorias/formulario.html', {
        'form': form,
        'titulo': 'Editar categoría'
    })


@login_required
def eliminar_categoria(request, id):
    categoria = get_object_or_404(Categoria, id = id, user = request.user)

    if request.method == 'POST':
        categoria.delete()
        return redirect('listar_categorias')
    
    return render (request, 'categorias/confirmar_borrado.html', {
        'categoria': categoria
    })


@login_required
def listar_transacciones(request):
    transacciones = Transaccion.objects.filter(
        user = request.user
    ).order_by('-date')
    
    return render (request, 'transacciones/lista.html', {
        'transacciones': transacciones
    })


@login_required
def detalle_transaccion(request, id):
    transaccion = get_object_or_404(
        Transaccion,
        id = id,
        user = request.user
    )
    return render(request, 'transacciones/detalle.html', {
        'transaccion': transaccion
    })


@login_required
def crear_transaccion(request):
    if request.method == 'POST':
        form = TransaccionForm(request.POST, user = request.user)

        if form.is_valid():
            transaccion = form.save(commit = False)
            transaccion.user = request.user
            transaccion.save()
            return redirect('listar_transacciones')
    
    else:
        form = TransaccionForm(user = request.user)

    
    return render (request, 'transacciones/formulario.html', {
        'form': form
    })


@login_required
def editar_transaccion(request, id):
    transaccion = get_object_or_404(
        Transaccion, id = id, user = request.user
    )
    
    if request.method == 'POST':
        form = TransaccionForm(request.POST, instance = transaccion)
        form.fields['category'].queryset = Categoria.objects.filter(
            user = request.user
        )

        if form.is_valid():
            form.save()
            return redirect('listar_transacciones')
    
    else:
        form = TransaccionForm(instance = transaccion)
        form.fields['category'].queryset = Categoria.objects.filter(
            user = request.user
        )
    
    return render (request, 'transacciones/formulario.html', {
        'form': form,
        'titulo': 'Editar transacción'
    })


@login_required
def eliminar_transaccion(request, id):
    transaccion = get_object_or_404(
        Transaccion, id = id, user = request.user
    )
    
    if request.method == 'POST':
        transaccion.delete()
        return redirect('listar_transacciones')
    
    
    return render (request, 'transacciones/confirmar_borrado.html', {
        'transaccion': transaccion
    })


@login_required
def listar_presupuestos(request):
    presupuestos = Presupuesto.objects.filter(
        user = request.user,
    ).order_by('-year', '-month')

    return render (request, 'presupuestos/lista.html', {
        'presupuestos': presupuestos
    })


@login_required
def detalle_presupuesto(request, id):
    presupuesto = get_object_or_404(
        Presupuesto,
        id = id,
        user = request.user
    )

    transacciones = Transaccion.objects.filter(
        user = request.user,
        category__type = Categoria.EXPENSE,
        date__year = presupuesto.year
    )

    if presupuesto.period_type == "monthly":
        transacciones = transacciones.filter(
            date__month = presupuesto.month
        )
    
    if presupuesto.category:
        transacciones = transacciones.filter(
            category = presupuesto.category
        )
    
    total_gastado = transacciones.aggregate(
        total = Sum('amount')
    )['total'] or 0

    disponible = presupuesto.amount - total_gastado

    return render(request, 'presupuestos/detalle.html', {
        'presupuesto': presupuesto,
        'total_gastado': total_gastado,
        'disponible': disponible
    })

@login_required
def crear_presupuesto(request):
    if request.method == 'POST':
        form = PresupuestoForm(request.POST, user = request.user)
   
        if form.is_valid():
            presupuesto = form.save(commit = False)
            presupuesto.user = request.user
            presupuesto.save()
            return redirect('listar_presupuestos')
    
    else:
        form = PresupuestoForm(user = request.user)

    return render (request, 'presupuestos/formulario.html', {
        'form': form
    })


@login_required
def editar_presupuesto(request, id):
    presupuesto = get_object_or_404(
        Presupuesto, id = id, user = request.user
    )
    
    if request.method == 'POST':
        form = PresupuestoForm(
            request.POST, 
            instance = presupuesto,
            user = request.user
        )

        if form.is_valid():
            form.save()
            return redirect('listar_presupuestos')
    
    else:
        form = PresupuestoForm(
            instance = presupuesto,
            user = request.user
        )

    
    return render (request, 'presupuestos/formulario.html', {
        'form': form
    })



@login_required
def eliminar_presupuesto(request, id):
    presupuesto = get_object_or_404(
        Presupuesto, id = id, user = request.user
    )
    
    if request.method == 'POST':
        presupuesto.delete()
        return redirect('listar_presupuestos')
    

    return render (request, 'presupuestos/confirmar_borrado.html', {
        'presupuesto': presupuesto
    })


def portada(request):
    return render(request, 'portada.html')


def registro(request):
    if request.method == 'POST':
        form = CustomRegistroForm(request.POST)

        if form.is_valid():
            usuario = form.save()
            login(request, usuario)
            return redirect('inicio')
        
    else:
        form = CustomRegistroForm()
    
    return render (request, 'registration/registro.html', {
        'form': form
    })

