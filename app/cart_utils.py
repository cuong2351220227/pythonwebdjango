# Helper functions cho giỏ hàng session-based
import json

def get_cart_from_session(request):
    """Lấy giỏ hàng từ session"""
    cart = request.session.get('cart', {})
    return cart

def add_to_cart(request, product_id, quantity=1):
    """Thêm sản phẩm vào giỏ hàng"""
    cart = get_cart_from_session(request)
    
    if str(product_id) in cart:
        cart[str(product_id)]['quantity'] += quantity
    else:
        cart[str(product_id)] = {
            'quantity': quantity,
            'product_id': product_id
        }
    
    request.session['cart'] = cart
    request.session.modified = True
    return cart

def remove_from_cart(request, product_id):
    """Xóa sản phẩm khỏi giỏ hàng"""
    cart = get_cart_from_session(request)
    
    if str(product_id) in cart:
        if cart[str(product_id)]['quantity'] > 1:
            cart[str(product_id)]['quantity'] -= 1
        else:
            del cart[str(product_id)]
    
    request.session['cart'] = cart
    request.session.modified = True
    return cart

def clear_cart(request):
    """Xóa toàn bộ giỏ hàng"""
    request.session['cart'] = {}
    request.session.modified = True

def get_cart_items(request):
    """Lấy các item trong giỏ hàng với thông tin sản phẩm"""
    from app.models import Product
    
    cart = get_cart_from_session(request)
    items = []
    total_quantity = 0
    total_price = 0
    
    for product_id, item_data in cart.items():
        try:
            product = Product.objects.get(id=int(product_id))
            quantity = item_data['quantity']
            subtotal = product.lastPrice * quantity
            
            items.append({
                'product': product,
                'quantity': quantity,
                'subtotal': subtotal
            })
            
            total_quantity += quantity
            total_price += subtotal
            
        except Product.DoesNotExist:
            # Xóa sản phẩm không tồn tại khỏi giỏ hàng
            continue
    
    return {
        'items': items,
        'total_quantity': total_quantity,
        'total_price': total_price
    }