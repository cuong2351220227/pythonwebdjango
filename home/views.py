from django.shortcuts import render
from django.http import HttpResponse
# Create your views here.
def index(request):
    return render(request, 'home/home.html')
def login_page(request):
   return render(request, 'home/login.html')
def profile(request):
    return render(request, 'home/profile.html')

def register(request):
    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")
        confirm = request.POST.get("confirm_password")

        if password == confirm:
            return HttpResponse(f"Đăng ký thành công! Xin chào {username}")
        else:
            return HttpResponse("Mật khẩu không khớp!")

    return render(request, "home/register.html")