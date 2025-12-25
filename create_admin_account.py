# Script tạo tài khoản admin
import os
import django
import sys

# Thêm đường dẫn project vào sys.path
sys.path.append(r'c:\Users\cuongJS\Documents\python\PythonWeb')

# Thiết lập Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'PythonWeb.settings')
django.setup()

from home.models import User
from django.contrib.auth.hashers import make_password

def create_admin_account():
    print("Đang tạo tài khoản admin...")
    
    # Tạo tài khoản admin
    admin_data = {
        'username': 'admin',
        'email': 'admin@example.com',
        'password': make_password('admin123'),
        'confirm_password': make_password('admin123'),
        'is_admin': True
    }
    
    # Kiểm tra xem admin đã tồn tại chưa
    admin_user, created = User.objects.get_or_create(
        username='admin',
        defaults=admin_data
    )
    
    if created:
        print("✅ Đã tạo tài khoản admin thành công!")
        print("📋 Thông tin đăng nhập:")
        print("   - Tài khoản: admin")
        print("   - Mật khẩu: admin123")
        print("   - Email: admin@example.com")
    else:
        # Cập nhật quyền admin nếu tài khoản đã tồn tại
        admin_user.is_admin = True
        admin_user.save()
        print("✅ Tài khoản admin đã tồn tại, đã cập nhật quyền admin!")
        print("📋 Thông tin đăng nhập:")
        print("   - Tài khoản: admin")
        print("   - Mật khẩu: (mật khẩu hiện tại)")
    
    # Tạo tài khoản khách hàng mẫu
    customer_data = {
        'username': 'customer',
        'email': 'customer@example.com', 
        'password': make_password('customer123'),
        'confirm_password': make_password('customer123'),
        'is_admin': False
    }
    
    customer_user, created = User.objects.get_or_create(
        username='customer',
        defaults=customer_data
    )
    
    if created:
        print("✅ Đã tạo tài khoản khách hàng mẫu!")
        print("📋 Thông tin đăng nhập khách hàng:")
        print("   - Tài khoản: customer")
        print("   - Mật khẩu: customer123")
        print("   - Email: customer@example.com")
    else:
        # Đảm bảo là khách hàng thường
        customer_user.is_admin = False
        customer_user.save()
        print("✅ Tài khoản khách hàng đã tồn tại!")
    
    print("\n=== Tóm tắt ===")
    total_users = User.objects.count()
    admin_count = User.objects.filter(is_admin=True).count()
    customer_count = User.objects.filter(is_admin=False).count()
    
    print(f"Tổng số tài khoản: {total_users}")
    print(f"Số admin: {admin_count}")
    print(f"Số khách hàng: {customer_count}")

if __name__ == '__main__':
    create_admin_account()