#!/usr/bin/env python
"""
Script test đơn giản chỉ kiểm tra sản phẩm và hình ảnh
"""

import os
import sys
import django

# Thiết lập đường dẫn Django
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'PythonWeb.settings')
django.setup()

from app.models import Product, Category
from home.models import User

def test_database_status():
    print("=== KIỂM TRA TRẠNG THÁI DATABASE ===\n")
    
    # 1. Kiểm tra sản phẩm
    print("1. DANH SÁCH SẢN PHẨM:")
    products = Product.objects.all()
    for product in products:
        print(f"   ID: {product.id}")
        print(f"   Tên: {product.name}")
        print(f"   Giá: {product.price:,.0f}đ")
        print(f"   Tồn kho: {product.quantity}")
        print(f"   Danh mục: {product.category.name if product.category else 'Chưa có'}")
        if product.image:
            print(f"   Hình ảnh: {product.image.url}")
            print(f"   Đường dẫn file: {product.image.path}")
            
            # Kiểm tra file có tồn tại không
            if os.path.exists(product.image.path):
                print("   ✅ File hình ảnh tồn tại")
            else:
                print("   ❌ File hình ảnh KHÔNG tồn tại")
        else:
            print("   ⚠️ Chưa có hình ảnh")
        print("   " + "-"*50)
    
    # 2. Kiểm tra danh mục
    print(f"\n2. DANH MỤC SẢN PHẨM ({Category.objects.count()} danh mục):")
    categories = Category.objects.all()
    for category in categories:
        product_count = Product.objects.filter(category=category).count()
        print(f"   - {category.name}: {product_count} sản phẩm")
    
    # 3. Kiểm tra tài khoản
    print(f"\n3. TÀI KHOẢN NGƯỜI DÙNG ({User.objects.count()} tài khoản):")
    users = User.objects.all()
    for user in users:
        admin_status = "Admin" if user.is_admin else "Khách hàng"
        print(f"   - {user.username}: {admin_status}")
    
    print(f"\n=== TỔNG KẾT ===")
    print(f"📦 Tổng sản phẩm: {Product.objects.count()}")
    print(f"📁 Tổng danh mục: {Category.objects.count()}")
    print(f"👤 Tổng người dùng: {User.objects.count()}")
    print(f"🛒 Sản phẩm có tồn kho: {Product.objects.filter(quantity__gt=0).count()}")

if __name__ == "__main__":
    test_database_status()