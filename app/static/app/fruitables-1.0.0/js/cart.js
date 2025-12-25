const addToCartBtns = document.getElementsByClassName("updated-cart");

Array.from(addToCartBtns).forEach(element => {
    element.addEventListener('click', (e) => {
        e.preventDefault();
        console.log('Button clicked!');
        
        const productId = element.dataset.product;
        const action = element.dataset.action;
        
        console.log('Product ID:', productId, 'Action:', action);
        console.log('Is Logged In:', isLoggedIn);
        
        if (!isLoggedIn) {
            console.log('Người dùng chưa đăng nhập');
            showNotification('Vui lòng đăng nhập để thêm sản phẩm vào giỏ hàng!', 'warning');
            return;
        }
        
        updateUserOrder(productId, action);
    });
});

const updateUserOrder = (productId, action) => {
    console.log('updateUserOrder called:', productId, action);
    
    const url = '/app/update_item/';
    
    // Hiển thị loading
    showCartLoading(true);
    
    // Lấy CSRF token
    let csrfToken = csrftoken;
    if (!csrfToken) {
        const metaTag = document.querySelector('meta[name="csrf-token"]');
        csrfToken = metaTag ? metaTag.getAttribute('content') : '';
    }
    
    console.log('CSRF Token being used:', csrfToken);
    console.log('Sending request to:', url);
    
    fetch(url, {
        method: "POST",
        headers: {
            "Content-Type": "application/json; charset=UTF-8",
            'X-CSRFToken': csrfToken,
        },
        body: JSON.stringify({
            'productId': productId,
            'action': action
        }),
    })
    .then((response) => {
        console.log('Response status:', response.status);
        if (!response.ok) {
            throw new Error(`HTTP ${response.status}: ${response.statusText}`);
        }
        return response.json();
    })
    .then((data) => {
        console.log('Cart updated successfully:', data);
        
        // Cập nhật số lượng trong header
        updateCartDisplay(data);
        
        // Hiển thị thông báo thành công
        showNotification(data.message || 'Đã cập nhật giỏ hàng!', 'success');
        
        // Chỉ reload nếu đang ở trang cart
        if (window.location.pathname.includes('/cart/')) {
            setTimeout(() => location.reload(), 1000);
        }
    })
    .catch((error) => {
        console.error('Error details:', error);
        showNotification('Có lỗi xảy ra: ' + error.message, 'error');
    })
    .finally(() => {
        showCartLoading(false);
    });
}

// Hàm cập nhật hiển thị giỏ hàng
function updateCartDisplay(data) {
    // Cập nhật số lượng trong icon giỏ hàng
    const cartTotal = document.getElementById('cart-total');
    if (cartTotal && data.cart_total_quantity !== undefined) {
        cartTotal.textContent = data.cart_total_quantity;
        
        // Thêm hiệu ứng bounce
        cartTotal.classList.add('bounce');
        setTimeout(() => cartTotal.classList.remove('bounce'), 500);
    }
}

// Hàm hiển thị loading
function showCartLoading(show) {
    const loadingElements = document.querySelectorAll('.cart-loading');
    loadingElements.forEach(el => {
        el.style.display = show ? 'inline-block' : 'none';
    });
}

// Hàm hiển thị thông báo
function showNotification(message, type = 'info') {
    // Tạo hoặc cập nhật toast notification
    let toast = document.getElementById('cart-toast');
    if (!toast) {
        toast = document.createElement('div');
        toast.id = 'cart-toast';
        toast.className = 'position-fixed top-0 end-0 p-3';
        toast.style.zIndex = '1050';
        document.body.appendChild(toast);
    }
    
    const alertClass = type === 'success' ? 'alert-success' : 
                      type === 'error' ? 'alert-danger' : 
                      type === 'warning' ? 'alert-warning' : 'alert-info';
    
    const iconClass = type === 'success' ? 'fa-check-circle' : 
                     type === 'error' ? 'fa-exclamation-circle' :
                     type === 'warning' ? 'fa-exclamation-triangle' : 'fa-info-circle';
    
    toast.innerHTML = `
        <div class="alert ${alertClass} alert-dismissible fade show" role="alert">
            <i class="fas ${iconClass}"></i>
            <strong> ${message}</strong>
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        </div>
    `;
    
    // Tự động ẩn sau 4 giây
    setTimeout(() => {
        const alert = toast.querySelector('.alert');
        if (alert) alert.classList.remove('show');
    }, 4000);
}
