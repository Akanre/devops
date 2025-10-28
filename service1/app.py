from flask import Flask, jsonify, request
import requests
import os
import json

app = Flask(__name__)

SERVICE2_URL = os.getenv('SERVICE2_URL', 'http://service2:5001')

PRODUCTS = [
    {
        "id": 1,
        "name": "Ноутбук Dell XPS 13",
        "category": "Электроника",
        "price": 899.99,
        "stock": 15,
        "description": "Мощный ультрабук с процессором Intel i7"
    },
    {
        "id": 2, 
        "name": "Смартфон Samsung Galaxy S23",
        "category": "Электроника",
        "price": 749.99,
        "stock": 25,
        "description": "Флагманский смартфон с камерой 108MP"
    },
    {
        "id": 3,
        "name": "Наушники Sony WH-1000XM4",
        "category": "Аксессуары", 
        "price": 299.99,
        "stock": 30,
        "description": "Беспроводные наушники с шумоподавлением"
    }
]

@app.route('/')
def home():
    return jsonify({
        "service": "Product Catalog Service",
        "status": "running",
        "endpoints": {
            "get_products": "/products",
            "get_product": "/products/<id>", 
            "add_product": "/products (POST)",
            "communicate": "/communicate"
        }
    })

@app.route('/products')
def get_products():
    """Получить все товары"""
    return jsonify({
        "service": "Product Catalog",
        "products": PRODUCTS,
        "total_products": len(PRODUCTS)
    })

@app.route('/products/<int:product_id>')
def get_product(product_id):
    """Получить конкретный товар по ID"""
    product = next((p for p in PRODUCTS if p['id'] == product_id), None)
    
    if product:
        return jsonify({
            "service": "Product Catalog", 
            "product": product
        })
    else:
        return jsonify({"error": "Product not found"}), 404

@app.route('/products', methods=['POST'])
def add_product():
    """Добавить новый товар"""
    if not request.json:
        return jsonify({"error": "No JSON data provided"}), 400
    
    new_product = {
        "id": len(PRODUCTS) + 1,
        "name": request.json.get('name'),
        "category": request.json.get('category'),
        "price": request.json.get('price'),
        "stock": request.json.get('stock', 0),
        "description": request.json.get('description', '')
    }
    
    PRODUCTS.append(new_product)
    
    return jsonify({
        "service": "Product Catalog",
        "message": "Product added successfully",
        "product": new_product
    }), 201

@app.route('/communicate')
def communicate_with_service2():
    """Связь со вторым сервисом"""
    try:
        response = requests.get(f"{SERVICE2_URL}/info", timeout=5)
        service2_data = response.json()
        
        return jsonify({
            "from_service": "Product Catalog",
            "to_service": "Product Analytics", 
            "communication": "successful",
            "service2_response": service2_data
        })
    except requests.exceptions.RequestException as e:
        return jsonify({
            "error": f"Не удалось связаться с Analytics Service: {str(e)}"
        }), 500

@app.route('/nginx-test')
def nginx_test():
    """Тестовый endpoint для проверки NGINX"""
    return jsonify({
        "service": "Product Catalog",
        "message": "Доступ через NGINX работает!",
        "endpoint": "/catalog/nginx-test"
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)

