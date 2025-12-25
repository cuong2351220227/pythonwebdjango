from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse, JsonResponse,HttpResponseRedirect
from .models import *
import json
from .forms import *
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.db.models import Q
from random import sample
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from . import cart_utils
from home.models import User as HomeUser
from django.views.decorators.csrf import csrf_exempt
from . import cart_utils

# Helper function kiểm tra quyền admin
def is_admin_user(request):
    if not request.session.get('is_logged_in'):
        return False
    
    user_id = request.session.get('user_id')
    try:
        user = HomeUser.objects.get(id=user_id)
        return user.is_admin
    except HomeUser.DoesNotExist:
        return False

def admin_required(view_func):
    """Decorator kiểm tra quyền admin"""
    def wrapper(request, *args, **kwargs):
        if not request.session.get('is_logged_in'):
            messages.warning(request, "Bạn cần đăng nhập để truy cập!")
            return redirect('/home/login/')
        
        if not is_admin_user(request):
            messages.error(request, "Bạn không có quyền truy cập chức năng này!")
            return redirect('/app/')
        
        return view_func(request, *args, **kwargs)
    return wrapper
# Create your views here.
def register(request):
    # Sử dụng session authentication thay vì Django auth
    cart_data = cart_utils.get_cart_items(request)
    
    form = RegistrationForm()
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Tài khoản đã được tạo thành công!')
            return redirect('/home/login/')
        else:
            messages.error(request, 'Có lỗi khi tạo tài khoản. Vui lòng kiểm tra lại!')
    
    context = {
        'form': form, 
        'cartItems': cart_data['total_quantity'],
        'username': request.session.get('username', ''),
        'is_logged_in': request.session.get('is_logged_in', False),
        'is_admin': is_admin_user(request)
    }
    return render(request,"app/register.html",context)

def loginPage(request):
    # Nếu đã đăng nhập qua session thì chuyển về home
    if request.session.get('is_logged_in'):
        return redirect('home')
        
    cart_data = cart_utils.get_cart_items(request)
       
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        # Xác thực với home.models.User
        try:
            user = HomeUser.objects.get(username=username)
            if user.check_password(password):
                # Lưu thông tin vào session
                request.session['user_id'] = user.id
                request.session['username'] = user.username
                request.session['is_logged_in'] = True
                request.session['is_admin'] = user.is_admin
                
                messages.success(request, f'Xin chào {user.username}!')
                return redirect('home')
            else:
                messages.error(request, 'Mật khẩu không chính xác')
        except HomeUser.DoesNotExist:
            messages.error(request, 'Tài khoản không tồn tại')
    
    context = {
        'cartItems': cart_data['total_quantity'],
        'username': '',
        'is_logged_in': False
    }
    return render(request,"app/login.html",context)
    return render(request,"app/login.html",context)

def logoutPage(request):
    logout(request)
    return redirect('home')


def home(request):
    # Kiểm tra session authentication thay vì Django auth
    cart_data = cart_utils.get_cart_items(request)
    
    products = Product.objects.all().order_by("-date")
    
    # Lấy n sản phẩm ngẫu nhiên từ danh sách
    if products:
        random_products = sample(list(products), min(len(products), len(products)))
    else:
        random_products = []
    
    categories = Category.objects.all()
    context = {
        'products': products,
        'categories': categories, 
        'cartItems': cart_data['total_quantity'], 
        'random_products': random_products,
        'username': request.session.get('username', ''),
        'is_logged_in': request.session.get('is_logged_in', False),
        'is_admin': is_admin_user(request)
    }
    return render(request,"app/home.html",context)

def cart(request):
    # Lấy thông tin giỏ hàng từ session
    cart_data = cart_utils.get_cart_items(request)
    
    categories = Category.objects.all()
    context = {
        'items': cart_data['items'], 
        'total_quantity': cart_data['total_quantity'],
        'total_price': cart_data['total_price'],
        'cartItems': cart_data['total_quantity'], # Cho header
        'categories': categories,
        'username': request.session.get('username', ''),
        'is_logged_in': request.session.get('is_logged_in', False),
        'is_admin': is_admin_user(request)
    }
    return render(request, "app/cart.html", context)

def checkOut(request):
    # Kiểm tra session authentication
    if request.session.get('is_logged_in'):
        user_id = request.session.get('user_id')
        # Tạm thời sử dụng giỏ hàng tĩnh
        items = []
        order = {"get_cart_items": 0, "get_cart_total": 0}
        cartItems = 0
        form = ShippingAddressForm()
        
        if request.method == 'POST':
            form = ShippingAddressForm(request.POST)
            if form.is_valid():
                messages.success(request, 'Đặt hàng thành công!')
                return redirect('home')
    else:
        messages.warning(request, 'Bạn cần đăng nhập để đặt hàng!')
        return redirect('/home/login/')
    
    categories = Category.objects.all()
    context = {
        'items': items, 
        'order': order, 
        'form': form, 
        'cartItems': cartItems, 
        'categories': categories,
        'username': request.session.get('username', ''),
        'is_logged_in': request.session.get('is_logged_in', False),
        'is_admin': is_admin_user(request)
    }
    return render(request, "app/checkout.html", context)

@csrf_exempt
def updateItem(request):
    print(f"updateItem called: method={request.method}")
    print(f"Session data: {dict(request.session)}")
    print(f"POST data: {request.body}")
    
    try:
        data = json.loads(request.body)
        productId = data['productId']
        action = data['action']
        
        print(f"Product ID: {productId}, Action: {action}")
        
        # Kiểm tra sản phẩm có tồn tại
        try:
            product = Product.objects.get(id=productId)
            print(f"Found product: {product.name}")
        except Product.DoesNotExist:
            print("Product not found!")
            return JsonResponse({'error': 'Sản phẩm không tồn tại'}, status=404)
        
        # Kiểm tra tồn kho khi thêm sản phẩm
        if action == 'add':
            current_cart = cart_utils.get_cart_items(request)
            current_quantity = 0
            for item in current_cart['items']:
                if item['product'].id == int(productId):
                    current_quantity = item['quantity']
                    break
            
            print(f"Current quantity in cart: {current_quantity}, Available: {product.quantity}")
            
            if current_quantity >= product.quantity:
                return JsonResponse({
                    'error': f'Không thể thêm. Chỉ còn {product.quantity} sản phẩm trong kho!'
                }, status=400)
            
            cart_utils.add_to_cart(request, productId, 1)
            message = f'Đã thêm "{product.name}" vào giỏ hàng!'
        elif action == 'remove':
            cart_utils.remove_from_cart(request, productId)
            message = f'Đã cập nhật "{product.name}" trong giỏ hàng!'
        else:
            return JsonResponse({'error': 'Hành động không hợp lệ'}, status=400)
        
        # Lấy thông tin giỏ hàng đã cập nhật
        cart_data = cart_utils.get_cart_items(request)
        
        print(f"Updated cart: {cart_data['total_quantity']} items, {cart_data['total_price']} VND")
        
        response_data = {
            'success': True,
            'message': message,
            'cart_total_quantity': cart_data['total_quantity'],
            'cart_total_price': f"{cart_data['total_price']:,.0f}",
            'product_name': product.name
        }
        
        print(f"Returning response: {response_data}")
        return JsonResponse(response_data)
        
    except json.JSONDecodeError as e:
        print(f"JSON decode error: {e}")
        return JsonResponse({'error': 'Dữ liệu không hợp lệ'}, status=400)
    except Exception as e:
        print(f"Exception in updateItem: {e}")
        return JsonResponse({'error': f'Lỗi hệ thống: {str(e)}'}, status=500)

def mini_cart_data(request):
    """API trả về dữ liệu mini cart"""
    try:
        cart_data = cart_utils.get_cart_items(request)
        
        # Chuẩn bị dữ liệu cho mini cart
        mini_cart_items = []
        for item in cart_data['items']:
            mini_cart_items.append({
                'product': {
                    'id': item['product'].id,
                    'name': item['product'].name,
                    'price': f"{item['product'].price:,.0f}",
                    'image_url': item['product'].ImageURL if item['product'].ImageURL else ''
                },
                'quantity': item['quantity'],
                'subtotal': f"{item['subtotal']:,.0f}"
            })
        
        return JsonResponse({
            'success': True,
            'items': mini_cart_items,
            'total_quantity': cart_data['total_quantity'],
            'total_price': f"{cart_data['total_price']:,.0f}"
        })
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

def debugCart(request):
    """Debug view để test cart functionality"""
    products = Product.objects.all()[:3]  # Lấy 3 sản phẩm đầu tiên để test
    
    cart_data = cart_utils.get_cart_items(request)
    
    context = {
        'products': products,
        'cartItems': cart_data,
        'username': request.session.get('username', 'Anonymous'),
        'is_logged_in': 'username' in request.session,
        'session_keys': list(request.session.keys())
    }
    
    return render(request, 'app/debug_cart.html', context)

def searchProduct(request):
    # Sử dụng session authentication
    cart_data = cart_utils.get_cart_items(request)
    
    searched = ""
    keys = Product.objects.none()
    
    if request.method == 'POST':
        searched = request.POST.get("searched", "").lower()  
        if searched:
            keys = Product.objects.filter(
                Q(name__icontains=searched) | 
                Q(category__name__icontains=searched) |
                Q(description__icontains=searched)
            ).distinct()
    
    categories = Category.objects.all()
    context = {
        'searched': searched, 
        'keys': keys,
        'cartItems': cart_data['total_quantity'], 
        'categories': categories,
        'username': request.session.get('username', ''),
        'is_logged_in': request.session.get('is_logged_in', False),
        'is_admin': is_admin_user(request)
    }
    return render(request, "app/search.html", context)


def categoryProduct(request):
    # Sử dụng session authentication
    cart_data = cart_utils.get_cart_items(request)
    
    active_category = request.GET.get('category', '')
    if active_category:
        products = Product.objects.filter(category__slug=active_category).order_by('-date')
        try:
            current_category = Category.objects.get(slug=active_category)
        except Category.DoesNotExist:
            current_category = None
            messages.error(request, "Danh mục không tồn tại!")
    else:
        products = Product.objects.all().order_by('-date')
        current_category = None
    
    categories = Category.objects.all()
    context = {
        'products': products, 
        'current_category': current_category,
        'cartItems': cart_data['total_quantity'], 
        'categories': categories,
        'username': request.session.get('username', ''),
        'is_logged_in': request.session.get('is_logged_in', False),
        'is_admin': is_admin_user(request)
    }
    return render(request, "app/category.html", context)
    context = { 'products':products, 'active_category':active_category, "categories": categories,'items':items, 'order':order }
    
    return render(request, "app/category.html", context)

def detailsProduct(request):
    # Sử dụng session authentication như các view khác
    cart_data = cart_utils.get_cart_items(request)
    
    id = request.GET.get('id', '')
    if not id:
        messages.error(request, "Không tìm thấy sản phẩm!")
        return redirect('home')
    
    try:
        product = Product.objects.get(id=id)
        products = [product]  # Để tương thích với template
    except Product.DoesNotExist:
        messages.error(request, "Sản phẩm không tồn tại!")
        return redirect('home')
    
    # Xử lý comment (chỉ cho phép khi đã đăng nhập)
    form = None
    if request.session.get('is_logged_in'):
        form = CommentForm()
        if request.method == 'POST':
            # Tạm thời bỏ qua comment để tránh lỗi với Django user
            messages.info(request, "Chức năng bình luận sẽ được cập nhật sớm!")
            return HttpResponseRedirect(request.META.get('HTTP_REFERER', '/'))
    
    # Lấy các sản phẩm liên quan cùng danh mục
    related_products = Product.objects.filter(
        category=product.category
    ).exclude(id=product.id).order_by('?')[:4] if product.category else []
    
    categories = Category.objects.all()
    context = {
        'products': products,  # Để tương thích với template cũ
        'product': product,
        'related_products': related_products,
        'form': form,
        'cartItems': cart_data['total_quantity'],
        'categories': categories,
        'username': request.session.get('username', ''),
        'is_logged_in': request.session.get('is_logged_in', False),
        'is_admin': is_admin_user(request)
    }
    return render(request, "app/product-details.html", context)

def profile(request):
    if request.method == 'POST':
        u_form = UserUpdateForm(request.POST, instance=request.user)
        p_form = ProfileUpdateForm(request.POST,
                                   request.FILES,
                                   instance=request.user.profile)
        if u_form.is_valid() and p_form.is_valid():
            u_form.save()
            p_form.save()
            messages.success(request, f'Your account has been updated!')
            return redirect('profile')

    else:
        u_form = UserUpdateForm(instance=request.user)
        try:
            profile_instance = request.user.profile
        except Profile.DoesNotExist:
            profile_instance = Profile.objects.create(user=request.user)

        p_form = ProfileUpdateForm(instance=profile_instance)
    
    categories = Category.objects.all()
        
    context = {
        'u_form': u_form,
        'p_form': p_form,
        'categories':categories
    }

    return render(request, 'app/profile.html', context)

# ===== QUẢN LÝ SẢN PHẨM =====

@admin_required
def product_management(request):
    """Trang quản lý sản phẩm - chỉ cho admin"""
    # Lấy danh sách sản phẩm với phân trang
    products = Product.objects.all().order_by('-date')
    paginator = Paginator(products, 10)  # 10 sản phẩm mỗi trang
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'username': request.session.get('username', ''),
        'is_logged_in': request.session.get('is_logged_in', False),
        'is_admin': is_admin_user(request)
    }
    return render(request, 'app/product_management.html', context)

@admin_required
def add_product(request):
    """Thêm sản phẩm mới"""
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Thêm sản phẩm thành công!')
            return redirect('product_management')
        else:
            messages.error(request, 'Có lỗi xảy ra. Vui lòng kiểm tra lại thông tin!')
    else:
        form = ProductForm()
    
    context = {
        'form': form,
        'username': request.session.get('username', ''),
        'is_logged_in': request.session.get('is_logged_in', False),
        'is_admin': is_admin_user(request),
        'title': 'Thêm sản phẩm mới'
    }
    return render(request, 'app/product_form.html', context)

@admin_required
def edit_product(request, product_id):
    """Sửa sản phẩm"""
    product = get_object_or_404(Product, id=product_id)
    
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, f'Cập nhật sản phẩm "{product.name}" thành công!')
            return redirect('product_management')
        else:
            messages.error(request, 'Có lỗi xảy ra. Vui lòng kiểm tra lại thông tin!')
    else:
        form = ProductForm(instance=product)
    
    context = {
        'form': form,
        'product': product,
        'username': request.session.get('username', ''),
        'is_logged_in': request.session.get('is_logged_in', False),
        'is_admin': is_admin_user(request),
        'title': f'Sửa sản phẩm: {product.name}'
    }
    return render(request, 'app/product_form.html', context)

@admin_required
def delete_product(request, product_id):
    """Xóa sản phẩm"""
    product = get_object_or_404(Product, id=product_id)
    
    if request.method == 'POST':
        product_name = product.name
        product.delete()
        messages.success(request, f'Đã xóa sản phẩm "{product_name}" thành công!')
        return redirect('product_management')
    
    context = {
        'product': product,
        'username': request.session.get('username', ''),
        'is_logged_in': request.session.get('is_logged_in', False),
        'is_admin': is_admin_user(request)
    }
    return render(request, 'app/confirm_delete_product.html', context)

# ===== QUẢN LÝ DANH MỤC =====

@admin_required
def category_management(request):
    """Trang quản lý danh mục"""
    categories = Category.objects.all().order_by('name')
    
    context = {
        'categories': categories,
        'username': request.session.get('username', ''),
        'is_logged_in': request.session.get('is_logged_in', False),
        'is_admin': is_admin_user(request)
    }
    return render(request, 'app/category_management.html', context)

@admin_required
def add_category(request):
    """Thêm danh mục mới"""
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Thêm danh mục thành công!')
            return redirect('category_management')
        else:
            messages.error(request, 'Có lỗi xảy ra. Vui lòng kiểm tra lại thông tin!')
    else:
        form = CategoryForm()
    
    context = {
        'form': form,
        'username': request.session.get('username', ''),
        'is_logged_in': request.session.get('is_logged_in', False),
        'is_admin': is_admin_user(request),
        'title': 'Thêm danh mục mới'
    }
    return render(request, 'app/category_form.html', context)

@admin_required
def edit_category(request, category_id):
    """Sửa danh mục"""
    category = get_object_or_404(Category, id=category_id)
    
    if request.method == 'POST':
        form = CategoryForm(request.POST, instance=category)
        if form.is_valid():
            form.save()
            messages.success(request, f'Cập nhật danh mục "{category.name}" thành công!')
            return redirect('category_management')
        else:
            messages.error(request, 'Có lỗi xảy ra. Vui lòng kiểm tra lại thông tin!')
    else:
        form = CategoryForm(instance=category)
    
    context = {
        'form': form,
        'category': category,
        'username': request.session.get('username', ''),
        'is_logged_in': request.session.get('is_logged_in', False),
        'is_admin': is_admin_user(request),
        'title': f'Sửa danh mục: {category.name}'
    }
    return render(request, 'app/category_form.html', context)

@admin_required
def delete_category(request, category_id):
    """Xóa danh mục"""
    category = get_object_or_404(Category, id=category_id)
    
    if request.method == 'POST':
        category_name = category.name
        # Kiểm tra xem có sản phẩm nào thuộc danh mục này không
        products_count = Product.objects.filter(category=category).count()
        if products_count > 0:
            messages.error(request, f'Không thể xóa danh mục "{category_name}" vì còn {products_count} sản phẩm thuộc danh mục này!')
            return redirect('category_management')
        
        category.delete()
        messages.success(request, f'Đã xóa danh mục "{category_name}" thành công!')
        return redirect('category_management')
    
    context = {
        'category': category,
        'products_count': Product.objects.filter(category=category).count(),
        'username': request.session.get('username', ''),
        'is_logged_in': request.session.get('is_logged_in', False),
        'is_admin': is_admin_user(request)
    }
    return render(request, 'app/confirm_delete_category.html', context)
