from django.urls import path
from . import views

urlpatterns = [
   path('', views.index, name='home'),
   path('profile/', views.profile, name='profile'),
   path('register/', views.register, name='register'),
   path('login/', views.login_page, name='login'),
   path('logout/', views.logout, name='logout'),
]
