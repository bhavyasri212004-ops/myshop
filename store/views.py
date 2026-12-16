from unicodedata import category

from django.http import JsonResponse

from .models import Order, Product
from django.shortcuts import render, redirect, get_object_or_404


def home(request):
    search_query = request.GET.get('search', '').strip()
    category = request.GET.get('category', '').strip().lower()

    filtered_products = Product.objects.all()

    if search_query:
        filtered_products = [
            product for product in filtered_products
            if search_query.lower() in product.name.lower()
            or search_query.lower() in product.category.lower()
        ]

    if category:
        filtered_products = [
            product for product in filtered_products
            if product.category.lower() == category
        ]

    return render(request, 'store/home.html', {
        'products': filtered_products,
        'search_query': search_query,
    })


def add_to_cart(request, product_id):
    print("ADD TO CART CLICKED:", product_id)

    if request.method == 'POST':
        cart = request.session.get('cart', {})
        key = str(product_id)

        quantity = int(request.POST.get('quantity', 1))

        cart[key] = cart.get(key, 0) + quantity

        request.session['cart'] = cart

        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'success': True,
                'message': 'Product added to cart successfully!',
                'cart_count': sum(cart.values())
            })

    return redirect('home')

def view_cart(request):
    cart = request.session.get('cart', {})
    items = []
    total = 0

    for product in Product.objects.all():
        quantity = cart.get(str(product.id), 0)

        if quantity:
            subtotal = product.price * quantity

            items.append({
                'id': product.id,
                'name': product.name,
                'price': product.price,
                'quantity': quantity,
                'subtotal': subtotal,
                'image': product.image,
            })

            total += subtotal

    return render(request, 'store/cart.html', {
        'items': items,
        'total': total,
    })
def clear_cart(request):
    request.session['cart'] = {}
    return redirect('home')
def remove_from_cart(request, product_id):
    cart = request.session.get('cart', {})
    cart.pop(str(product_id), None)
    request.session['cart'] = cart
    return redirect('cart')
def update_cart(request, product_id):
    if request.method == 'POST':
        cart = request.session.get('cart', {})
        quantity = int(request.POST.get('quantity', 1))

        if quantity <= 0:
            cart.pop(str(product_id), None)
        else:
            cart[str(product_id)] = quantity

        request.session['cart'] = cart

    return redirect('cart')
def checkout(request):
    cart = request.session.get('cart', {})
    selected_ids = request.session.get('selected_products', [])

    # Step 1: Receive selected products from cart page
    if request.method == 'POST' and request.POST.get('action') == 'select_for_checkout':

        submitted_ids = request.POST.getlist('selected_products')

        selected_ids = list(dict.fromkeys(
            product_id for product_id in submitted_ids
            if product_id in cart
        ))

        if not selected_ids:
            return redirect('cart')

        request.session['selected_products'] = selected_ids
        return redirect('checkout')

    # Step 2: Check selected products still exist in cart
    selected_ids = [
        str(product_id) for product_id in selected_ids
        if str(product_id) in cart
    ]

    if not selected_ids:
        return redirect('cart')

    items = []
    total = 0

    for product_id in selected_ids:
        product = get_object_or_404(Product, id=product_id)
        quantity = cart.get(str(product.id), 0)

        if quantity > 0:
            subtotal = product.price * quantity

            items.append({
                'id': product.id,
                'name': product.name,
                'price': product.price,
                'quantity': quantity,
                'subtotal': subtotal,
            })

            total += subtotal

    # Step 3: Place the order
    if request.method == 'POST' and request.POST.get('action') == 'place_order':

        customer_name = request.POST.get('customer_name', '').strip()
        phone = request.POST.get('phone', '').strip()
        address = request.POST.get('address', '').strip()

        if (
            not customer_name
            or len(phone) != 10
            or not phone.isdigit()
            or not address
        ):
            return render(request, 'store/checkout.html', {
                'items': items,
                'total': total,
                'error': 'Enter a valid name, 10-digit phone number, and address.',
            })

        if not items:
            return redirect('cart')

        Order.objects.create(
            customer_name=customer_name,
            phone=phone,
            address=address,
            items=', '.join(
                f"{item['name']} x {item['quantity']}" for item in items
            ),
            total=total,
        )

        # Remove only purchased products
        for product_id in selected_ids:
            cart.pop(str(product_id), None)

        request.session['cart'] = cart
        request.session.pop('selected_products', None)

        return render(request, 'store/checkout.html', {
            'items': [],
            'total': 0,
            'success': 'Your demo order was saved successfully!',
        })

    return render(request, 'store/checkout.html', {
        'items': items,
        'total': total,
    })
def order_history(request):
    orders = Order.objects.all().order_by('-created_at')
    return render(request, 'store/order_history.html', {
        'orders': orders
    })
def product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    return render(request, 'store/product_detail.html', {
        'product': product
    })