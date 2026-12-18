from django.contrib import admin
from .models import Product, Order, Wishlist


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'name',
        'price',
        'category',
    )

    search_fields = ('name', 'category')
    list_filter = ('category',)
    ordering = ('id',)


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'customer_name',
        'phone',
        'total',
        'created_at',
    )

    search_fields = ('customer_name', 'phone')
    list_filter = ('created_at',)
    ordering = ('-created_at',)


@admin.register(Wishlist)
class WishlistAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'user',
        'product',
        'created_at',
    )

    search_fields = ('user__username', 'product__name')
    ordering = ('-created_at',)