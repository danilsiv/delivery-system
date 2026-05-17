from django.http import JsonResponse
from django.shortcuts import redirect, render

from .cart import Cart


def add_to_cart(request, product_id):
    cart = Cart(request)
    cart.add(product_id)
    cart_items_count = sum(item['quantity'] for item in cart.cart.values())
    product_quantity = cart.cart.get(str(product_id), {}).get('quantity', 0)

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse(
            {
                'ok': True,
                'cart_items_count': cart_items_count,
                'product_id': product_id,
                'product_quantity': product_quantity,
            }
        )

    return redirect(request.META.get('HTTP_REFERER', 'menu'))


def remove_from_cart(request, product_id):
    cart = Cart(request)
    cart.remove(product_id)
    cart_items_count = sum(item['quantity'] for item in cart.cart.values())

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse(
            {
                'ok': True,
                'product_id': product_id,
                'cart_items_count': cart_items_count,
                'total_price': cart.get_total_price(),
            }
        )

    return redirect('cart_detail')


def update_quantity(request, product_id):
    cart = Cart(request)
    quantity = request.GET.get('quantity')
    if quantity is None:
        return JsonResponse({'ok': False, 'error': 'quantity is required'}, status=400)

    try:
        quantity = int(quantity)
    except ValueError:
        return JsonResponse({'ok': False, 'error': 'invalid quantity'}, status=400)

    cart.set_quantity(product_id, quantity)
    cart_items_count = sum(item['quantity'] for item in cart.cart.values())
    current_quantity = cart.cart.get(str(product_id), {}).get('quantity', 0)
    products = {product.id: product for product in cart.get_products()}
    product = products.get(product_id)
    line_total = product.price * current_quantity if product and current_quantity else 0

    return JsonResponse(
        {
            'ok': True,
            'product_id': product_id,
            'quantity': current_quantity,
            'line_total': line_total,
            'total_price': cart.get_total_price(),
            'cart_items_count': cart_items_count,
            'removed': current_quantity == 0,
        }
    )


def cart_detail(request):
    cart = Cart(request)
    products = cart.get_products()
    cart_items = []

    for product in products:
        quantity = cart.cart[str(product.id)]['quantity']
        cart_items.append(
            {
                'product': product,
                'quantity': quantity,
                'line_total': product.price * quantity,
            }
        )

    return render(
        request,
        'cart/detail.html',
        {
            'cart_items': cart_items,
            'total_price': cart.get_total_price(),
        },
    )