from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.contrib import messages
from django.contrib.auth.hashers import make_password, check_password
from django.contrib.auth.decorators import login_required
from .models import User
from .forms import RegistrationForm, LoginForm
# Create your views here.
def index(request):
    # Kiểm tra xem user đã đăng nhập chưa
    if request.session.get('is_logged_in'):
        # Nếu đã đăng nhập, chuyển hướng đến app
        return redirect('/app/')
    
    return render(request, 'home/home.html')
def login_page(request):
    if request.method == "POST":
        form = LoginForm(request.POST)
        
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            
            try:
                # Tìm user theo username
                user = User.objects.get(username=username)
                
                # Kiểm tra mật khẩu
                if check_password(password, user.password):
                    # Lưu thông tin user vào session
                    request.session['user_id'] = user.id
                    request.session['username'] = user.username
                    request.session['email'] = user.email
                    request.session['is_logged_in'] = True
                    request.session['is_admin'] = user.is_admin  # Lưu thông tin admin
                    
                    if user.is_admin:
                        messages.success(request, f"Đăng nhập thành công! Chào mừng Quản trị viên {user.username}")
                    else:
                        messages.success(request, f"Đăng nhập thành công! Chào mừng {user.username}")
                    return redirect('/app/')  # Chuyển hướng đến app
                else:
                    messages.error(request, "Mật khẩu không đúng!")
                    
            except User.DoesNotExist:
                messages.error(request, "Tài khoản không tồn tại!")
                
        else:
            # Form không hợp lệ
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"Lỗi {field}: {error}")
    else:
        form = LoginForm()
    
    return render(request, 'home/login.html', {'form': form})
def profile(request):
    # Kiểm tra xem user đã đăng nhập chưa
    if not request.session.get('is_logged_in'):
        messages.warning(request, "Bạn cần đăng nhập để truy cập trang profile!")
        return redirect('login')
    
    # Lấy thông tin user từ session
    context = {
        'username': request.session.get('username'),
        'email': request.session.get('email'),
        'user_id': request.session.get('user_id')
    }
    
    return render(request, 'home/profile.html', context)

def logout(request):
    # Xóa thông tin user khỏi session
    request.session.flush()
    messages.success(request, "Đăng xuất thành công!")
    return redirect('login')

def register(request):
    if request.method == "POST":
        form = RegistrationForm(request.POST)
        
        # Debug: In ra dữ liệu POST
        print(f"POST data: {request.POST}")
        print(f"Form is valid: {form.is_valid()}")
        
        if form.is_valid():
            try:
                username = form.cleaned_data['username']
                email = form.cleaned_data['email']
                password1 = form.cleaned_data['password1']
                password2 = form.cleaned_data['password2']
                
                print(f"Form data: username={username}, email={email}")
                
                # Kiểm tra xem username đã tồn tại chưa
                if User.objects.filter(username=username).exists():
                    messages.error(request, "Tên đăng nhập đã tồn tại!")
                    return render(request, "home/register.html", {"form": form})
                
                # Kiểm tra xem email đã tồn tại chưa  
                if User.objects.filter(email=email).exists():
                    messages.error(request, "Email đã được sử dụng!")
                    return render(request, "home/register.html", {"form": form})
                
                # Tạo user mới
                user = User.objects.create(
                    username=username,
                    email=email,
                    password=make_password(password1),
                    confirm_password=make_password(password2)
                )
                
                # Debug: Kiểm tra xem user đã được tạo chưa
                print(f"User created successfully: ID={user.id}, username={user.username}")
                
                # Kiểm tra lại trong database
                saved_user = User.objects.get(id=user.id)
                print(f"User verified in DB: {saved_user.username}, {saved_user.email}")
                
                messages.success(request, f"Đăng ký thành công! Tài khoản '{user.username}' đã được tạo.")
                return redirect('login')
                
            except Exception as e:
                print(f"Error during registration: {str(e)}")
                import traceback
                traceback.print_exc()
                messages.error(request, f"Có lỗi xảy ra: {str(e)}")
                return render(request, "home/register.html", {"form": form})
        else:
            # Form không hợp lệ
            print(f"Form errors: {form.errors}")
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"Lỗi {field}: {error}")
            return render(request, "home/register.html", {"form": form})
    else:
        form = RegistrationForm()
    
    return render(request, "home/register.html", {"form": form})