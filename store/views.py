from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.utils.http import url_has_allowed_host_and_scheme
from django.db import transaction
from .forms import CustomUserCreationForm
from .models import Order, Product, Wishlist


# HOME PAGE
def home(request):
    search_query = request.GET.get('search', '').strip()
    selected_category = request.GET.get('category', '').strip()

    filtered_products = Product.objects.all()

    if search_query:
        filtered_products = filtered_products.filter(
            name__icontains=search_query
        ) | filtered_products.filter(
            category__icontains=search_query
        )

    if selected_category:
        filtered_products = filtered_products.filter(
            category__iexact=selected_category
        )

    return render(request, 'store/home.html', {
        'products': filtered_products,
        'search_query': search_query,
    })


# ADD TO CART
def add_to_cart(request, product_id):
    if request.method != 'POST':
        return redirect('home')

    product = get_object_or_404(Product, id=product_id)

    is_ajax = request.headers.get('x-requested-with') == 'XMLHttpRequest'

    def send_response(success, message, status=200):
        if is_ajax:
            cart = request.session.get('cart', {})
            cart_count = sum(
                int(qty) for qty in cart.values()
                if str(qty).isdigit()
            )

            return JsonResponse({
                'success': success,
                'message': message,
                'cart_count': cart_count,
            }, status=status)

        if success:
            messages.success(request, message)
        else:
            messages.error(request, message)

        return redirect('home')

    if not product.is_available:
        return send_response(False, 'This product is currently unavailable.')

    if product.stock <= 0:
        return send_response(False, 'This product is out of stock.')

    try:
        quantity = int(request.POST.get('quantity', 1))
    except (ValueError, TypeError):
        return send_response(False, 'Invalid quantity.')

    if quantity <= 0:
        return send_response(False, 'Quantity must be at least 1.')

    cart = request.session.get('cart', {})

    if not isinstance(cart, dict):
        cart = {}

    product_id_str = str(product.id)

    try:
        existing_quantity = int(cart.get(product_id_str, 0))
    except (ValueError, TypeError):
        existing_quantity = 0

    if existing_quantity < 0:
        existing_quantity = 0

    total_quantity = existing_quantity + quantity

    if total_quantity > product.stock:
        return send_response(
            False,
            f'Only {product.stock} items are available in stock.'
        )

    cart[product_id_str] = total_quantity

    request.session['cart'] = cart
    request.session.modified = True

    return send_response(True, 'Product added to cart successfully!')


# VIEW CART
def view_cart(request):
    cart = request.session.get('cart', {})
    items = []
    total = 0

    for product_id, quantity in cart.items():
        product = Product.objects.filter(id=product_id).first()

        if product and quantity > 0:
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


# CLEAR CART
def clear_cart(request):
    request.session['cart'] = {}
    request.session.pop('selected_products', None)
    return redirect('home')


# REMOVE FROM CART
def remove_from_cart(request, product_id):
    cart = request.session.get('cart', {})
    cart.pop(str(product_id), None)

    request.session['cart'] = cart

    selected_ids = request.session.get('selected_products', [])
    selected_ids = [
        item for item in selected_ids
        if str(item) != str(product_id)
    ]

    request.session['selected_products'] = selected_ids

    return redirect('cart')


# UPDATE CART
def update_cart(request, product_id):
    if request.method != 'POST':
        return redirect('cart')

    cart = request.session.get('cart', {})

    if not isinstance(cart, dict):
        cart = {}

    product = get_object_or_404(Product, id=product_id)

    try:
        quantity = int(request.POST.get('quantity', 1))
    except (ValueError, TypeError):
        messages.error(request, 'Invalid quantity.')
        return redirect('cart')

    if quantity <= 0:
        cart.pop(str(product_id), None)
        messages.success(request, 'Product removed from cart.')

    elif not product.is_available or product.stock <= 0:
        messages.error(request, 'This product is out of stock.')

    elif quantity > product.stock:
        messages.error(
            request,
            f'Only {product.stock} items are available in stock.'
        )

    else:
        cart[str(product_id)] = quantity
        messages.success(request, 'Cart updated successfully.')

    request.session['cart'] = cart
    request.session.modified = True

    return redirect('cart')

@login_required
def checkout(request):
    cart = request.session.get('cart', {})
    if not isinstance(cart, dict):
        cart = {}

    selected_ids = request.session.get('selected_products', [])

    if (
        request.method == 'POST'
        and request.POST.get('action') == 'select_for_checkout'
    ):
        submitted_ids = request.POST.getlist('selected_products')

        selected_ids = list(dict.fromkeys(
            str(product_id)
            for product_id in submitted_ids
            if str(product_id) in cart
        ))

        if not selected_ids:
            messages.error(request, 'Please select at least one product.')
            return redirect('cart')

        request.session['selected_products'] = selected_ids
        return redirect('checkout')

    selected_ids = [
        str(product_id)
        for product_id in selected_ids
        if str(product_id) in cart
    ]

    if not selected_ids:
        return redirect('cart')

    def get_checkout_items(products_by_id):
        items = []
        total = 0
        error = None

        for product_id in selected_ids:
            product = products_by_id.get(str(product_id))
            if not product:
                continue

            try:
                quantity = int(cart.get(str(product.id), 0))
            except (ValueError, TypeError):
                quantity = 0

            if quantity <= 0:
                continue

            if not product.is_available or quantity > product.stock:
                error = (
                    f'{product.name} has only {product.stock} '
                    'items available. Please update your cart.'
                )
                continue

            subtotal = product.price * quantity
            items.append({
                'id': product.id,
                'name': product.name,
                'price': product.price,
                'quantity': quantity,
                'subtotal': subtotal,
            })
            total += subtotal

        return items, total, error

    products = Product.objects.filter(id__in=selected_ids)
    products_by_id = {str(product.id): product for product in products}
    items, total, stock_error = get_checkout_items(products_by_id)

    if (
        request.method == 'POST'
        and request.POST.get('action') == 'place_order'
    ):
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
                'error': (
                    'Enter a valid name, 10-digit phone number, '
                    'and address.'
                ),
                'username': request.user.username,
            })

        if stock_error:
            return render(request, 'store/checkout.html', {
                'items': items,
                'total': total,
                'error': stock_error,
                'username': request.user.username,
            })

        if not items:
            return redirect('cart')

        with transaction.atomic():
            # Recheck stock immediately before saving the order.
            locked_products = Product.objects.select_for_update().filter(
                id__in=selected_ids
            )
            locked_by_id = {
                str(product.id): product for product in locked_products
            }
            current_items, current_total, current_error = (
                get_checkout_items(locked_by_id)
            )

            if current_error or not current_items:
                return render(request, 'store/checkout.html', {
                    'items': current_items,
                    'total': current_total,
                    'error': current_error or (
                        'Your selected products are no longer available.'
                    ),
                    'username': request.user.username,
                })

            Order.objects.create(
                user=request.user,
                customer_name=customer_name,
                phone=phone,
                address=address,
                items=', '.join(
                    f"{item['name']} x {item['quantity']}"
                    for item in current_items
                ),
                total=current_total,
            )

            for item in current_items:
                product = locked_by_id[str(item['id'])]
                product.stock -= item['quantity']
                product.save(update_fields=['stock'])

        # Remove only the products that were purchased.
        for item in current_items:
            cart.pop(str(item['id']), None)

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
        'error': stock_error,
    })


# ORDER HISTORY
@login_required
def order_history(request):
    orders = Order.objects.filter(
        user=request.user
    ).order_by('-created_at')

    return render(request, 'store/order_history.html', {
        'orders': orders
    })


# PRODUCT DETAIL
def product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    return render(request, 'store/product_detail.html', {
        'product': product
    })


# CUSTOMER REGISTRATION
def register(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(
                request,
                'Registration successful! Please log in.'
            )
            return redirect('login')
    else:
        form = CustomUserCreationForm()

    return render(request, 'store/register.html', {
        'form': form
    })


# CUSTOMER LOGIN
def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)

            next_url = request.POST.get('next') or request.GET.get('next')

            if next_url and url_has_allowed_host_and_scheme(
                next_url,
                allowed_hosts={request.get_host()},
                require_https=request.is_secure()
            ):
                return redirect(next_url)

            return redirect('home')

        return render(request, 'store/login.html', {
            'error': 'Invalid username or password.'
        })

    return render(request, 'store/login.html')


# CUSTOMER LOGOUT
def user_logout(request):
    if request.method == 'POST':
        logout(request)

    return redirect('home')


# ADD TO WISHLIST
@login_required
def add_to_wishlist(request, product_id):
    if request.method == 'POST':
        product = get_object_or_404(Product, id=product_id)

        Wishlist.objects.get_or_create(
            user=request.user,
            product=product
        )

    return redirect('home')


# VIEW WISHLIST
@login_required
def view_wishlist(request):
    wishlist_items = Wishlist.objects.filter(
        user=request.user
    ).select_related('product').order_by('-created_at')

    return render(request, 'store/wishlist.html', {
        'wishlist_items': wishlist_items
    })


# REMOVE FROM WISHLIST
@login_required
def remove_from_wishlist(request, wishlist_id):
    if request.method == 'POST':
        wishlist_item = get_object_or_404(
            Wishlist,
            id=wishlist_id,
            user=request.user
        )

        wishlist_item.delete()

    return redirect('wishlist')


# CUSTOMER PROFILE
@login_required
def profile(request):
    return render(request, 'store/profile.html')