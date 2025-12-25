#!/usr/bin/env python
"""
Script test chức năng giỏ hàng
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
from django.test import RequestFactory

def test_cart_functionality():
    print("=== KIỂM TRA CHỨC NĂNG GIỎ HÀNG ===\n")
    
    # 1. Kiểm tra sản phẩm có tồn tại
    print("1. Kiểm tra sản phẩm trong database:")
    products = Product.objects.all()
    for product in products:
        print(f"   - {product.name}: {product.price}đ (Tồn kho: {product.quantity})")
        if product.image:
            print(f"     Hình ảnh: {product.image.url}")
        else:
            print(f"     Chưa có hình ảnh")
    print()
    
    # 2. Tạo fake request để test session
    print("2. Test chức năng giỏ hàng:")
    factory = RequestFactory()
    request = factory.get('/')
    request.session = {}
    
    if products.exists():
        test_product = products.first()
        print(f"   Thêm sản phẩm '{test_product.name}' vào giỏ hàng...")
        
        # Thêm sản phẩm vào giỏ
        cart_utils.add_to_cart(request, test_product.id, 2)
        cart_data = cart_utils.get_cart_items(request)
        
        print(f"   Số lượng sản phẩm trong giỏ: {cart_data['total_quantity']}")
        print(f"   Tổng giá trị giỏ hàng: {cart_data['total_price']}đ")
        
        print("\n   Chi tiết giỏ hàng:")
        for item in cart_data['items']:
            print(f"   - {item['product'].name}: {item['quantity']} x {item['product'].price}đ = {item['subtotal']}đ")
    
    print("\n=== KIỂM TRA HOÀN TẤT ===")

if __name__ == "__main__":
    test_cart_functionality()