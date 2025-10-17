from flask import Flask, request, jsonify
from flask_cors import CORS
import json
import os
from datetime import datetime

app = Flask(__name__)
CORS(app)  # Permitir requests desde Django

# Archivo JSON para almacenar los datos
INVENTARIO_FILE = 'inventario.json'

def cargar_inventario():
    """Cargar datos del inventario desde el archivo JSON"""
    if os.path.exists(INVENTARIO_FILE):
        with open(INVENTARIO_FILE, 'r', encoding='utf-8') as f:
            try:
                return json.load(f)
            except json.JSONDecodeError:
                return []
    return []

def guardar_inventario(inventario):
    """Guardar datos del inventario en el archivo JSON"""
    with open(INVENTARIO_FILE, 'w', encoding='utf-8') as f:
        json.dump(inventario, f, indent=4, ensure_ascii=False)

def encontrar_producto_por_id(productos, producto_id):
    """Encontrar producto por ID"""
    for producto in productos:
        if producto['id'] == producto_id:
            return producto, productos.index(producto)
    return None, -1

# Endpoint: GET /productos - Listar todos los productos
@app.route('/productos', methods=['GET'])
def obtener_productos():
    try:
        productos = cargar_inventario()
        return jsonify(productos), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Endpoint: GET /productos/<id> - Obtener un producto específico
@app.route('/productos/<int:producto_id>', methods=['GET'])
def obtener_producto(producto_id):
    try:
        productos = cargar_inventario()
        producto, _ = encontrar_producto_por_id(productos, producto_id)
        
        if producto:
            return jsonify(producto), 200
        else:
            return jsonify({'error': 'Producto no encontrado'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Endpoint: POST /productos - Crear nuevo producto
@app.route('/productos', methods=['POST'])
def crear_producto():
    try:
        datos = request.get_json()
        
        # Validaciones
        campos_requeridos = ['nombre', 'categoria', 'descripcion', 'precio', 'cantidad_stock']
        for campo in campos_requeridos:
            if campo not in datos:
                return jsonify({'error': f'Campo requerido faltante: {campo}'}), 400
        
        if not isinstance(datos['precio'], (int, float)) or datos['precio'] <= 0:
            return jsonify({'error': 'Precio debe ser un número positivo'}), 400
        
        if not isinstance(datos['cantidad_stock'], int) or datos['cantidad_stock'] < 0:
            return jsonify({'error': 'Cantidad en stock debe ser un entero no negativo'}), 400
        
        productos = cargar_inventario()
        
        # Generar ID único
        nuevo_id = max([p['id'] for p in productos], default=0) + 1
        
        nuevo_producto = {
            'id': nuevo_id,
            'nombre': datos['nombre'],
            'categoria': datos['categoria'],
            'descripcion': datos['descripcion'],
            'precio': float(datos['precio']),
            'cantidad_stock': int(datos['cantidad_stock']),
            'fecha_vencimiento': datos.get('fecha_vencimiento'),
            'fecha_creacion': datetime.now().isoformat(),
            'fecha_actualizacion': datetime.now().isoformat()
        }
        
        productos.append(nuevo_producto)
        guardar_inventario(productos)
        
        return jsonify(nuevo_producto), 201
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Endpoint: PUT /productos/<id> - Actualizar producto existente
@app.route('/productos/<int:producto_id>', methods=['PUT'])
def actualizar_producto(producto_id):
    try:
        datos = request.get_json()
        productos = cargar_inventario()
        producto, index = encontrar_producto_por_id(productos, producto_id)
        
        if not producto:
            return jsonify({'error': 'Producto no encontrado'}), 404
        
        # Validaciones para campos actualizados
        if 'precio' in datos and (not isinstance(datos['precio'], (int, float)) or datos['precio'] <= 0):
            return jsonify({'error': 'Precio debe ser un número positivo'}), 400
        
        if 'cantidad_stock' in datos and (not isinstance(datos['cantidad_stock'], int) or datos['cantidad_stock'] < 0):
            return jsonify({'error': 'Cantidad en stock debe ser un entero no negativo'}), 400
        
        # Actualizar campos permitidos
        campos_actualizables = ['nombre', 'categoria', 'descripcion', 'precio', 'cantidad_stock', 'fecha_vencimiento']
        for campo in campos_actualizables:
            if campo in datos:
                producto[campo] = datos[campo]
        
        producto['fecha_actualizacion'] = datetime.now().isoformat()
        productos[index] = producto
        guardar_inventario(productos)
        
        return jsonify(producto), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Endpoint: DELETE /productos/<id> - Eliminar producto
@app.route('/productos/<int:producto_id>', methods=['DELETE'])
def eliminar_producto(producto_id):
    try:
        productos = cargar_inventario()
        producto, index = encontrar_producto_por_id(productos, producto_id)
        
        if not producto:
            return jsonify({'error': 'Producto no encontrado'}), 404
        
        productos.pop(index)
        guardar_inventario(productos)
        
        return jsonify({'mensaje': 'Producto eliminado correctamente'}), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint no encontrado'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Error interno del servidor'}), 500

if __name__ == '__main__':
    # Inicializar archivo JSON si no existe
    if not os.path.exists(INVENTARIO_FILE):
        guardar_inventario([])
    
    app.run(debug=True, port=5000)