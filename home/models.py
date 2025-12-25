from django.db import models
from django.utils import timezone

class User(models.Model):
    username = models.CharField(max_length=150, unique=True, verbose_name="Tên đăng nhập")
    password = models.CharField(max_length=128, verbose_name="Mật khẩu")
    confirm_password = models.CharField(max_length=128, verbose_name="Nhập lại mật khẩu")
    email = models.EmailField(unique=True, verbose_name="Email")
    is_admin = models.BooleanField(default=False, verbose_name="Là quản trị viên")
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.username