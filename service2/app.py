from flask import Flask, jsonify
import requests
import os
from datetime import datetime

app = Flask(__name__)

SERVICE1_URL = os.getenv('SERVICE1_URL', 'http://service1:5000')

@app.route('/')
def home():
    return jsonify({
        "service": "Product Analytics Service", 
        "status": "running",
        "description": "Сервис для анализа и просмотра товаров",
        "endpoints": {
            "view_products": "/view-products",
            "product_stats": "/stats",
            "expensive_products": "/products/expensive",
            "low_stock": "/products/low-stock"
        }
    })

@app.route('/info')
def info():
    return jsonify({
        "service": "Product Analytics",
        "version": "1.0.0",
        "description": "Сервис аналитики товаров из каталога"
    })

@app.route('/view-products')
def view_products():
    """Просмотр всех товаров из каталога"""
    try:
        response = requests.get(f"{SERVICE1_URL}/products", timeout=5)
        catalog_data = response.json()
        
        products = catalog_data.get('products', [])
        
        return jsonify({
            "service": "Product Analytics",
            "source": "Product Catalog Service",
            "products_view": products,
            "total_products": len(products),
            "viewed_at": datetime.now().isoformat()
        })
    except requests.exceptions.RequestException as e:
        return jsonify({
            "error": f"Не удалось получить товары из каталога: {str(e)}"
        }), 500

@app.route('/stats')
def product_stats():
    """Статистика по товарам"""
    try:
        response = requests.get(f"{SERVICE1_URL}/products", timeout=5)
        catalog_data = response.json()
        products = catalog_data.get('products', [])
        
        # Расчет статистики
        total_value = sum(p['price'] * p['stock'] for p in products)
        avg_price = sum(p['price'] for p in products) / len(products) if products else 0
        categories = list(set(p['category'] for p in products))
        
        return jsonify({
            "service": "Product Analytics",
            "statistics": {
                "total_products": len(products),
                "total_inventory_value": round(total_value, 2),
                "average_price": round(avg_price, 2),
                "categories_count": len(categories),
                "categories": categories
            },
            "calculated_at": datetime.now().isoformat()
        })
    except requests.exceptions.RequestException as e:
        return jsonify({
            "error": f"Не удалось получить данные для статистики: {str(e)}"
        }), 500

@app.route('/products/expensive')
def expensive_products():
    """Показать самые дорогие товары"""
    try:
        response = requests.get(f"{SERVICE1_URL}/products", timeout=5)
        catalog_data = response.json()
        products = catalog_data.get('products', [])
        
        # Сортировка по цене (по убыванию)
        expensive = sorted(products, key=lambda x: x['price'], reverse=True)[:3]
        
        return jsonify({
            "service": "Product Analytics",
            "analysis": "Most Expensive Products",
            "products": expensive
        })
    except requests.exceptions.RequestException as e:
        return jsonify({
            "error": f"Не удалось получить данные о товарах: {str(e)}"
        }), 500

@app.route('/products/low-stock')
def low_stock_products():
    """Показать товары с низким запасом"""
    try:
        response = requests.get(f"{SERVICE1_URL}/products", timeout=5)
        catalog_data = response.json()
        products = catalog_data.get('products', [])
        
        # Товары с запасом меньше 20
        low_stock = [p for p in products if p['stock'] < 20]
        
        return jsonify({
            "service": "Product Analytics", 
            "analysis": "Low Stock Products (stock < 20)",
            "products": low_stock,
            "count": len(low_stock)
        })
    except requests.exceptions.RequestException as e:
        return jsonify({
            "error": f"Не удалось получить данные о товарах: {str(e)}"
        }), 500

@app.route('/nginx-test')  
def nginx_test():
    """Тестовый endpoint для проверки NGINX"""
    return jsonify({
        "service": "Product Analytics", 
        "message": "Доступ через NGINX работает!",
        "endpoint": "/analytics/nginx-test"
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001, debug=True)