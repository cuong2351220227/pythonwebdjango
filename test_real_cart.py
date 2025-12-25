#!/usr/bin/env python
"""
Script test cart với Django session thật
"""

import os
import sys
import django
from django.test import RequestFactory
from django.contrib.sessions.middleware import SessionMiddleware

# Thiết lập đường dẫn Django
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'PythonWeb.settings')
django.setup()

from app.models import Product
from app import cart_utils

def get_test_request():
    """Tạo request với session thật"""
    factory = RequestFactory()
    request = factory.get('/')
    
    # Thêm session middleware
    middleware = SessionMiddleware(lambda req: None)
    middleware.process_request(request)
    request.session.save()
    
    return request

def test_real_cart():
    print("=== TEST CART WITH REAL DJANGO SESSION ===\n")
    
    # Tạo request với session
    request = get_test_request()
    
    # Test empty cart
    print("1. Empty cart test:")
    cart_data = cart_utils.get_cart_items(request)
    print(f"   Items: {len(cart_data['items'])}")
    print(f"   Total quantity: {cart_data['total_quantity']}")
    print(f"   Total price: {cart_data['total_price']}")
    
    # Test add product
    product = Product.objects.first()
    if product:
        print(f"\n2. Adding product: {product.name}")
        
        try:
            cart_utils.add_to_cart(request, product.id, 2)
            print("   ✅ Added successfully!")
            
            cart_data = cart_utils.get_cart_items(request)
            print(f"   Updated cart - Items: {len(cart_data['items'])}")
            print(f"   Total quantity: {cart_data['total_quantity']}")
            print(f"   Total price: {cart_data['total_price']:,.0f}đ")
            
            for item in cart_data['items']:
                print(f"   - {item['product'].name}: {item['quantity']} x {item['product'].price}đ")
                
        except Exception as e:
            print(f"   ❌ Error: {e}")
    
    print(f"\n3. Session data: {dict(request.session)}")

if __name__ == "__main__":
    test_real_cart()