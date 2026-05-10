from django.shortcuts import redirect, render

from .cart import Cart


def add_to_cart(request, product_id):
    cart = Cart(request)
    cart.add(product_id)
    return redirect('cart_detail')


def remove_from_cart(request, product_id):
    cart = Cart(request)
    cart.remove(product_id)
    return redirect('cart_detail')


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