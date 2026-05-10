from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import redirect, render

from cart.cart import Cart
from .forms import CheckoutForm
from .models import OrderItem


@login_required
def checkout(request):
    cart = Cart(request)
    if not cart.cart:
        return redirect('menu')

    if request.method == 'POST':
        form = CheckoutForm(request.POST)

        if form.is_valid():
            products = list(cart.get_products())
            if any(not product.available for product in products):
                return redirect('menu')

            with transaction.atomic():
                order = form.save(commit=False)
                order.customer = request.user
                order.save()

                for product in products:
                    OrderItem.objects.create(
                        order=order,
                        product=product,
                        quantity=cart.cart[str(product.id)]['quantity'],
                        price=product.price,
                    )

            cart.clear()
            if order.payment_method == 'ONLINE':
                return redirect('liqpay', order_id=order.id)
            return redirect('success')
    else:
        form = CheckoutForm()

    return render(
        request,
        'orders/checkout.html',
        {
            'form': form,
            'cart': cart,
        },
    )


@login_required
def success(request):
    return render(request, 'orders/success.html')