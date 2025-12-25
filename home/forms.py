from django import forms
import re
from .models import User

class RegistrationForm(forms.Form):
    username = forms.CharField(
        label='Tài khoản', 
        max_length=150,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Nhập tên đăng nhập'
        })
    )
    email = forms.EmailField(
        label='Email',
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Nhập email'
        })
    )
    password1 = forms.CharField(
        label='Mật khẩu', 
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Nhập mật khẩu'
        })
    )
    password2 = forms.CharField(
        label='Nhập lại mật khẩu', 
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Nhập lại mật khẩu'
        })
    )

    def clean_password2(self):
        password1 = self.cleaned_data.get('password1')
        password2 = self.cleaned_data.get('password2')
        
        if password1 and password2:
            if password1 != password2:
                raise forms.ValidationError("Mật khẩu không khớp!")
            if len(password1) < 6:
                raise forms.ValidationError("Mật khẩu phải có ít nhất 6 ký tự!")
        return password2

    def clean_username(self):
        username = self.cleaned_data['username']
        if not re.search(r'^\w+$', username):
            raise forms.ValidationError("Tên tài khoản chỉ được chứa chữ cái, số và dấu gạch dưới")
        if len(username) < 3:
            raise forms.ValidationError("Tên tài khoản phải có ít nhất 3 ký tự")
        return username
    
    def clean_email(self):
        email = self.cleaned_data['email']
        if not email:
            raise forms.ValidationError("Email không được để trống")
        return email

class LoginForm(forms.Form):
    username = forms.CharField(
        label='Tài khoản',
        max_length=150,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            
        })
    )
    password = forms.CharField(
        label='Mật khẩu',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            
        })
    )
