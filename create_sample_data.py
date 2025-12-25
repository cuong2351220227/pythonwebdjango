# Script tạo dữ liệu mẫu cho app
import os
import django
import sys

# Thêm đường dẫn project vào sys.path
sys.path.append(r'c:\Users\cuongJS\Documents\python\PythonWeb')

# Thiết lập Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'PythonWeb.settings')
django.setup()

from app.models import Category, Product

def create_sample_data():
    print("Đang tạo dữ liệu mẫu...")
    
    # Tạo danh mục
    categories_data = [
        {'name': 'Trái Cây Tươi', 'slug': 'trai-cay-tuoi'},
        {'name': 'Rau Củ Quả', 'slug': 'rau-cu-qua'},
        {'name': 'Thực Phẩm Hữu Cơ', 'slug': 'thuc-pham-huu-co'},
        {'name': 'Đồ Uống', 'slug': 'do-uong'},
        {'name': 'Bánh Kẹo', 'slug': 'banh-keo'}
    ]
    
    categories = {}
    for cat_data in categories_data:
        category, created = Category.objects.get_or_create(
            slug=cat_data['slug'],
            defaults={'name': cat_data['name']}
        )
        categories[cat_data['slug']] = category
        print(f"{'Đã tạo' if created else 'Đã tồn tại'} danh mục: {category.name}")
    
    # Tạo sản phẩm
    products_data = [
        {
            'name': 'Táo Fuji Nhật Bản',
            'price': 89000,
            'quantity': 50,
            'discount': 10,
            'category': 'trai-cay-tuoi',
            'description': 'Táo Fuji nhập khẩu từ Nhật Bản, ngọt mát, giàu vitamin C'
        },
        {
            'name': 'Cam Sành Cao Lãnh',
            'price': 45000,
            'quantity': 100,
            'discount': 0,
            'category': 'trai-cay-tuoi',
            'description': 'Cam sành đặc sản Cao Lãnh, ngọt thanh, nhiều nước'
        },
        {
            'name': 'Rau Cải Xoăn Hữu Cơ',
            'price': 35000,
            'quantity': 30,
            'discount': 5,
            'category': 'rau-cu-qua',
            'description': 'Rau cải xoăn trồng theo phương pháp hữu cơ, sạch và an toàn'
        },
        {
            'name': 'Cà Rốt Baby Organic',
            'price': 28000,
            'quantity': 40,
            'discount': 0,
            'category': 'thuc-pham-huu-co',
            'description': 'Cà rốt baby hữu cơ, ngọt tự nhiên, giàu beta-carotene'
        },
        {
            'name': 'Nước Ép Cam Tươi',
            'price': 25000,
            'quantity': 60,
            'discount': 15,
            'category': 'do-uong',
            'description': 'Nước ép cam tươi nguyên chất 100%, không đường'
        },
        {
            'name': 'Bánh Quy Yến Mạch',
            'price': 65000,
            'quantity': 25,
            'discount': 20,
            'category': 'banh-keo',
            'description': 'Bánh quy yến mạch nguyên cám, ít đường, tốt cho sức khỏe'
        },
        {
            'name': 'Xoài Cát Hòa Lộc',
            'price': 120000,
            'quantity': 20,
            'discount': 8,
            'category': 'trai-cay-tuoi',
            'description': 'Xoài cát Hòa Lộc đặc sản Tiền Giang, thơm ngọt đậm đà'
        },
        {
            'name': 'Bông Cải Xanh Organic',
            'price': 42000,
            'quantity': 35,
            'discount': 0,
            'category': 'thuc-pham-huu-co',
            'description': 'Bông cải xanh hữu cơ, giàu vitamin K và chất chống oxy hóa'
        }
    ]
    
    for prod_data in products_data:
        category = categories[prod_data['category']]
        product, created = Product.objects.get_or_create(
            name=prod_data['name'],
            defaults={
                'price': prod_data['price'],
                'quantity': prod_data['quantity'],
                'discount': prod_data['discount'],
                'category': category,
                'description': prod_data['description']
            }
        )
        print(f"{'Đã tạo' if created else 'Đã tồn tại'} sản phẩm: {product.name}")
    
    print("\n=== Hoàn thành tạo dữ liệu mẫu ===")
    print(f"Tổng số danh mục: {Category.objects.count()}")
    print(f"Tổng số sản phẩm: {Product.objects.count()}")

if __name__ == '__main__':
    create_sample_data()