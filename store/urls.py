from django.urls import path,include
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('add-to-cart/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/', views.view_cart, name='cart'),
    path('clear-cart/', views.clear_cart, name='clear_cart'),
    path('remove-from-cart/<int:product_id>/', views.remove_from_cart, name='remove_from_cart'),
    path(
    'update-cart/<int:product_id>/',
    views.update_cart,
    name='update_cart'
         ),
         path('checkout/', views.checkout, name='checkout'),
         path('order-history/', views.order_history, name='order_history'),
         path('product/<int:product_id>/', views.product_detail, name='product_detail'),
]