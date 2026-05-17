from django.shortcuts import render

from cart.cart import Cart

from .models import Category


def menu(request):
    categories = Category.objects.prefetch_related('products').all()
    cart = Cart(request)
    cart_data = cart.cart

    for category in categories:
        for product in category.products.all():
            product.cart_quantity = cart_data.get(str(product.id), {}).get('quantity', 0)

    return render(
        request,
        'menu/menu.html',
        {
            'categories': categories,
        },
    )
