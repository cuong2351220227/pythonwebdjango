#!/usr/bin/env python
"""
Script sao chép hình ảnh có sẵn cho các sản phẩm khác
"""

import os
import sys
import django
from django.core.files import File
import shutil

# Thiết lập đường dẫn Django
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'PythonWeb.settings')
django.setup()

from app.models import Product

def copy_sample_images():
    print("=== SAO CHÉP HÌNH ẢNH CHO SẢN PHẨM ===\n")
    
    # Lấy sản phẩm có hình ảnh làm mẫu
    sample_product = Product.objects.filter(image__isnull=False).exclude(image='').first()
    if not sample_product:
        print("❌ Không tìm thấy sản phẩm nào có hình ảnh để làm mẫu!")
        return
    
    print(f"📷 Sử dụng hình ảnh mẫu từ: {sample_product.name}")
    print(f"🖼️ Đường dẫn: {sample_product.image.path}")
    
    # Lấy các sản phẩm chưa có hình ảnh
    products_without_images = Product.objects.filter(image__isnull=True) | Product.objects.filter(image='')
    
    print(f"\n🔍 Tìm thấy {products_without_images.count()} sản phẩm chưa có hình ảnh:\n")
    
    for i, product in enumerate(products_without_images):
        print(f"{i+1}. Đang xử lý: {product.name}")
        
        try:
            # Tạo tên file mới
            filename = f"{product.name.replace(' ', '_').replace('/', '_').lower()}_{product.id}.jpg"
            
            # Sao chép file
            with open(sample_product.image.path, 'rb') as f:
                product.image.save(filename, File(f), save=True)
            
            print(f"   ✅ Đã lưu: {product.image.url}")
                
        except Exception as e:
            print(f"   ❌ Lỗi: {e}")
    
    print(f"\n=== HOÀN TẤT ===")
    
    # Kiểm tra lại kết quả
    total_products = Product.objects.count()
    products_with_images = Product.objects.exclude(image__isnull=True).exclude(image='').count()
    
    print(f"📊 Tổng sản phẩm: {total_products}")
    print(f"🖼️ Sản phẩm có hình ảnh: {products_with_images}")
    print(f"📈 Tỷ lệ hoàn thành: {products_with_images/total_products*100:.1f}%")
    
    if products_with_images == total_products:
        print("🎉 Tất cả sản phẩm đã có hình ảnh!")

if __name__ == "__main__":
    copy_sample_images()