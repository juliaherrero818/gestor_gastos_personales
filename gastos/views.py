from django.shortcuts import render, get_object_or_404, redirect
from .models import Categoria, Transaccion, Presupuesto
from .forms import CategoriaForm, TransaccionForm, PresupuestoForm, CustomRegistroForm
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required


@login_required
def inicio(request):
    return render(request, 'inicio.html')


@login_required
def listar_categorias(request):
    categorias = Categoria.objects.filter(user = request.user)
    return render(request, 'categorias/listar.html', {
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
    
    return render (request, 'categorias/crear.html', {
        'form': form
    })


@login_required
def editar_categoria(request, id):
    categoria = get_object_or_404(Categoria, id = id, user = request.user)

    if categoria.is_default:
        return redirect('listar_categorias')

    if request.method == 'POST':
        form = CategoriaForm(request.POST, instance = categoria)

        if form.is_valid():
            form.save()
            return redirect('listar_categorias')
    
    else:
        form = CategoriaForm(instance = categoria)
    
    return render (request, 'categorias/editar.html', {
        'form': form
    })


@login_required
def eliminar_categoria(request, id):
    categoria = get_object_or_404(Categoria, id = id, user = request.user)

    if categoria.is_default:
        return redirect('listar_categorias')

    if request.method == 'POST':
        categoria.delete()
        return redirect('listar_categorias')
    
    return render (request, 'categorias/eliminar.html', {
        'categoria': categoria
    })


@login_required
def listar_transacciones(request):
    transacciones = Transaccion.objects.filter(
        user = request.user
    ).order_by('-date')
    
    return render (request, 'transacciones/listar.html', {
        'transacciones': transacciones
    })


@login_required
def crear_transaccion(request):
    if request.method == 'POST':
        form = TransaccionForm(request.POST)
        form.fields['category'].queryset = Categoria.objects.filter(
            user = request.user
        )

        if form.is_valid():
            transaccion = form.save(commit = False)
            transaccion.user = request.user
            transaccion.save()
            return redirect('listar_transacciones')
    
    else:
        form = TransaccionForm()
        form.fields['category'].queryset = Categoria.objects.filter(
            user = request.user
        )
    
    return render (request, 'transacciones/crear.html', {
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
    
    return render (request, 'transacciones/editar.html', {
        'form': form
    })


@login_required
def eliminar_transaccion(request, id):
    transaccion = get_object_or_404(
        Transaccion, id = id, user = request.user
    )
    
    if request.method == 'POST':
        transaccion.delete()
        return redirect('listar_transacciones')
    
    
    return render (request, 'transacciones/eliminar.html', {
        'transaccion': transaccion
    })


@login_required
def listar_presupuestos(request):
    presupuestos = Presupuesto.objects.filter(
        user = request.user,
    ).order_by('-year', '-month')

    return render (request, 'presupuestos/listar.html', {
        'presupuestos': presupuestos
    })


@login_required
def crear_presupuesto(request):
    if request.method == 'POST':
        form = PresupuestoForm(request.POST)
        form.fields['category'].queryset = Categoria.objects.filter(
            user = request.user,
            type = Categoria.EXPENSE
        )

        if form.is_valid():
            presupuesto = form.save(commit = False)
            presupuesto.user = request.user
            presupuesto.save()
            return redirect('listar_presupuestos')
    
    else:
        form = PresupuestoForm()
        form.fields['category'].queryset = Categoria.objects.filter(
            user = request.user,
            type = Categoria.EXPENSE
        )
    
    return render (request, 'presupuestos/crear.html', {
        'form': form
    })


@login_required
def editar_presupuesto(request, id):
    presupuesto = get_object_or_404(
        Presupuesto, id = id, user = request.user
    )
    
    if request.method == 'POST':
        form = PresupuestoForm(request.POST, instance = presupuesto)
        form.fields['category'].queryset = Categoria.objects.filter(
            user = request.user,
            type = Categoria.EXPENSE
        )

        if form.is_valid():
            form.save()
            return redirect('listar_presupuestos')
    
    else:
        form = PresupuestoForm(instance = presupuesto)
        form.fields['category'].queryset = Categoria.objects.filter(
            user = request.user,
            type = Categoria.EXPENSE
        )
    
    return render (request, 'presupuestos/editar.html', {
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
    

    return render (request, 'presupuestos/eliminar.html', {
        'presupuesto': presupuesto
    })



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

