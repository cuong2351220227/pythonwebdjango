#!/usr/bin/env python
"""
Script thêm hình ảnh mẫu cho sản phẩm
"""

import os
import sys
import django
from django.core.files import File
from django.core.files.temp import NamedTemporaryFile
import urllib.request

# Thiết lập đường dẫn Django
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'PythonWeb.settings')
django.setup()

from app.models import Product

def add_sample_images():
    print("=== THÊM HÌNH ẢNH MẪU CHO SẢN PHẨM ===\n")
    
    # URLs hình ảnh mẫu từ internet (hoặc có thể dùng file local)
    sample_images = [
        "https://via.placeholder.com/400x400/FF6B6B/FFFFFF?text=TAO",  # Táo
        "https://via.placeholder.com/400x400/4ECDC4/FFFFFF?text=CAM",  # Cam  
        "https://via.placeholder.com/400x400/45B7D1/FFFFFF?text=CA_ROT", # Cà rốt
        "https://via.placeholder.com/400x400/96CEB4/FFFFFF?text=NUOC_EP", # Nước ép
        "https://via.placeholder.com/400x400/FFEAA7/FFFFFF?text=BANH_QUY", # Bánh quy
        "https://via.placeholder.com/400x400/DDA0DD/FFFFFF?text=XOAI", # Xoài
        "https://via.placeholder.com/400x400/98D8C8/FFFFFF?text=BONG_CAI", # Bông cải
    ]
    
    # Lấy các sản phẩm chưa có hình ảnh
    products_without_images = Product.objects.filter(image__isnull=True) | Product.objects.filter(image='')
    
    print(f"Tìm thấy {products_without_images.count()} sản phẩm chưa có hình ảnh:")
    
    for i, product in enumerate(products_without_images):
        print(f"{i+1}. {product.name}")
        
        try:
            # Tạo tên file từ tên sản phẩm
            filename = f"{product.name.replace(' ', '_').lower()}.jpg"
            
            if i < len(sample_images):
                # Tải hình ảnh từ URL (nếu có internet)
                img_url = sample_images[i]
                print(f"   Đang tải hình từ: {img_url}")
                
                img_temp = NamedTemporaryFile(delete=True)
                urllib.request.urlretrieve(img_url, img_temp.name)
                
                # Lưu vào model
                product.image.save(filename, File(img_temp), save=True)
                print(f"   ✅ Đã lưu hình ảnh: {product.image.url}")
                
            else:
                # Sao chép hình ảnh có sẵn nếu hết URL mẫu
                existing_product = Product.objects.filter(image__isnull=False).exclude(image='').first()
                if existing_product:
                    with open(existing_product.image.path, 'rb') as f:
                        product.image.save(filename, File(f), save=True)
                    print(f"   ✅ Sao chép hình ảnh từ sản phẩm khác")
                
        except Exception as e:
            print(f"   ❌ Lỗi khi thêm hình ảnh: {e}")
            # Fallback: dùng hình có sẵn
            try:
                existing_img_path = "C:\\Users\\cuongJS\\Documents\\python\\PythonWeb\\media\\products_pics\\360_F_738044728_WQl8AC5gUiU2BIG65afjeq7fnQQYUaxk.jpg"
                if os.path.exists(existing_img_path):
                    with open(existing_img_path, 'rb') as f:
                        product.image.save(filename, File(f), save=True)
                    print(f"   ✅ Sử dụng hình mặc định")
            except Exception as e2:
                print(f"   ❌ Lỗi fallback: {e2}")
    
    print(f"\n=== HOÀN TẤT ===")
    
    # Kiểm tra lại
    total_products = Product.objects.count()
    products_with_images = Product.objects.exclude(image__isnull=True).exclude(image='').count()
    print(f"📊 Tổng sản phẩm: {total_products}")
    print(f"🖼️ Sản phẩm có hình ảnh: {products_with_images}")
    print(f"📈 Tỷ lệ hoàn thành: {products_with_images/total_products*100:.1f}%")

if __name__ == "__main__":
    add_sample_images()