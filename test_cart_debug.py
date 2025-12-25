#!/usr/bin/env python
"""
Script test debug cart functionality
"""

import os
import sys
import django

# Thiết lập đường dẫn Django
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'PythonWeb.settings')
django.setup()

from app.models import Product
from app import cart_utils

class FakeRequest:
    """Fake request object for testing"""
    def __init__(self):
        self.session = {}

def test_cart_operations():
    print("=== TEST CART OPERATIONS ===\n")
    
    # Tạo fake request
    request = FakeRequest()
    
    # Test 1: Get empty cart
    print("1. Testing empty cart:")
    cart_data = cart_utils.get_cart_items(request)
    print(f"   Empty cart: {cart_data}")
    
    # Test 2: Add item to cart
    print("\n2. Testing add to cart:")
    products = Product.objects.all()[:2]
    if products:
        product1 = products[0]
        print(f"   Adding product: {product1.name} (ID: {product1.id})")
        
        try:
            cart_utils.add_to_cart(request, product1.id, 2)
            cart_data = cart_utils.get_cart_items(request)
            print(f"   Cart after adding: {cart_data}")
        except Exception as e:
            print(f"   ERROR adding to cart: {e}")
    
    # Test 3: Get cart with items
    print("\n3. Testing get cart with items:")
    try:
        cart_data = cart_utils.get_cart_items(request)
        print(f"   Total items: {cart_data['total_quantity']}")
        print(f"   Total price: {cart_data['total_price']:,.0f}đ")
        
        for item in cart_data['items']:
            print(f"   - {item['product'].name}: {item['quantity']} x {item['product'].price}đ = {item['subtotal']:,.0f}đ")
    except Exception as e:
        print(f"   ERROR getting cart: {e}")

if __name__ == "__main__":
    test_cart_operations()