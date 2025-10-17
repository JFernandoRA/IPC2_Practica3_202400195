from django.shortcuts import render
import requests
from django.shortcuts import render, redirect
from django.conf import settings
from django.contrib import messages
from django.http import JsonResponse

API_URL = settings.FLASK_API_URL

def lista_productos(request):
    """Vista para listar todos los productos"""
    try:
        response = requests.get(f'{API_URL}/productos')
        if response.status_code == 200:
            productos = response.json()
        else:
            productos = []
            messages.error(request, 'Error al cargar los productos')
    except requests.exceptions.RequestException:
        productos = []
        messages.error(request, 'No se pudo conectar con el servidor de la API')
    
    return render(request, 'productos/lista_productos.html', {'productos': productos})

def detalle_producto(request, producto_id):
    """Vista para mostrar detalles de un producto específico"""
    try:
        response = requests.get(f'{API_URL}/productos/{producto_id}')
        if response.status_code == 200:
            producto = response.json()
            return render(request, 'productos/detalle_producto.html', {'producto': producto})
        else:
            messages.error(request, 'Producto no encontrado')
            return redirect('lista_productos')
    except requests.exceptions.RequestException:
        messages.error(request, 'No se pudo conectar con el servidor de la API')
        return redirect('lista_productos')

def crear_producto(request):
    """Vista para crear un nuevo producto"""
    if request.method == 'POST':
        try:
            datos = {
                'nombre': request.POST.get('nombre'),
                'categoria': request.POST.get('categoria'),
                'descripcion': request.POST.get('descripcion'),
                'precio': float(request.POST.get('precio', 0)),
                'cantidad_stock': int(request.POST.get('cantidad_stock', 0)),
                'fecha_vencimiento': request.POST.get('fecha_vencimiento') or None
            }
            
            response = requests.post(f'{API_URL}/productos', json=datos)
            
            if response.status_code == 201:
                messages.success(request, 'Producto creado exitosamente')
                return redirect('lista_productos')
            else:
                error_msg = response.json().get('error', 'Error al crear el producto')
                messages.error(request, error_msg)
                
        except ValueError:
            messages.error(request, 'Los campos precio y cantidad deben ser números válidos')
        except requests.exceptions.RequestException:
            messages.error(request, 'No se pudo conectar con el servidor de la API')
    
    return render(request, 'productos/crear_producto.html')

def editar_producto(request, producto_id):
    """Vista para editar un producto existente"""
    # Primero obtener el producto actual
    try:
        response = requests.get(f'{API_URL}/productos/{producto_id}')
        if response.status_code != 200:
            messages.error(request, 'Producto no encontrado')
            return redirect('lista_productos')
        
        producto = response.json()
        
        if request.method == 'POST':
            try:
                datos = {
                    'nombre': request.POST.get('nombre'),
                    'categoria': request.POST.get('categoria'),
                    'descripcion': request.POST.get('descripcion'),
                    'precio': float(request.POST.get('precio', 0)),
                    'cantidad_stock': int(request.POST.get('cantidad_stock', 0)),
                    'fecha_vencimiento': request.POST.get('fecha_vencimiento') or None
                }
                
                response = requests.put(f'{API_URL}/productos/{producto_id}', json=datos)
                
                if response.status_code == 200:
                    messages.success(request, 'Producto actualizado exitosamente')
                    return redirect('lista_productos')
                else:
                    error_msg = response.json().get('error', 'Error al actualizar el producto')
                    messages.error(request, error_msg)
                    
            except ValueError:
                messages.error(request, 'Los campos precio y cantidad deben ser números válidos')
            except requests.exceptions.RequestException:
                messages.error(request, 'No se pudo conectar con el servidor de la API')
        
        return render(request, 'productos/editar_producto.html', {'producto': producto})
    
    except requests.exceptions.RequestException:
        messages.error(request, 'No se pudo conectar con el servidor de la API')
        return redirect('lista_productos')

def eliminar_producto(request, producto_id):
    """Vista para eliminar un producto"""
    if request.method == 'POST':
        try:
            response = requests.delete(f'{API_URL}/productos/{producto_id}')
            
            if response.status_code == 200:
                messages.success(request, 'Producto eliminado exitosamente')
            else:
                error_msg = response.json().get('error', 'Error al eliminar el producto')
                messages.error(request, error_msg)
                
        except requests.exceptions.RequestException:
            messages.error(request, 'No se pudo conectar con el servidor de la API')
    
    return redirect('lista_productos')