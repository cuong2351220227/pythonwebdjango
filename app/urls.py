
from django.contrib import admin
from django.urls import path,include
from . import views 
urlpatterns = [
    path("",views.home, name="home"),
    path("profile/",views.profile, name="profile"),
    path("cart/", views.cart, name="cart"),
    path("checkout/", views.checkOut, name="checkout"),
    path("register/", views.register, name="register"),
    path("login/", views.loginPage, name="login"),
    path("logout/", views.logoutPage, name="logout"),
    path("search/", views.searchProduct, name="search"),
    path("category/", views.categoryProduct, name="category"),
    path("details/", views.detailsProduct, name="details"),
    path("update_item/", views.updateItem, name="update_item"),
    path("mini_cart_data/", views.mini_cart_data, name="mini_cart_data"),
    path("debug-cart/", views.debugCart, name="debug_cart"),
    
    # Quản lý sản phẩm
    path("quan-ly-san-pham/", views.product_management, name="product_management"),
    path("them-san-pham/", views.add_product, name="add_product"),
    path("sua-san-pham/<int:product_id>/", views.edit_product, name="edit_product"),
    path("xoa-san-pham/<int:product_id>/", views.delete_product, name="delete_product"),
    
    # Quản lý danh mục
    path("quan-ly-danh-muc/", views.category_management, name="category_management"),
    path("them-danh-muc/", views.add_category, name="add_category"),
    path("sua-danh-muc/<int:category_id>/", views.edit_category, name="edit_category"),
    path("xoa-danh-muc/<int:category_id>/", views.delete_category, name="delete_category"),
]
