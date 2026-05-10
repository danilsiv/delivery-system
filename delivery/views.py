from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from orders.models import Order


@login_required
def driver_dashboard(request):
    if request.user.role != 'driver':
        return redirect('menu')

    orders = Order.objects.filter(
        Q(status='READY', driver__isnull=True) |
        Q(status='ON_THE_WAY', driver=request.user)
    )

    return render(
        request,
        'delivery/dashboard.html',
        {
            'orders': orders
        }
    )

@login_required
def accept_delivery(request, order_id):
    if request.user.role != 'driver':
        return redirect('menu')

    order = Order.objects.get(id=order_id)
    if order.status != 'READY' or order.driver is not None:
        return redirect('driver_dashboard')

    order.driver = request.user

    order.status = "ON_THE_WAY"
    order.save()
    return redirect('driver_dashboard')

@login_required
def complete_delivery(request, order_id):
    if request.user.role != 'driver':
        return redirect('menu')

    order = Order.objects.get(id=order_id)
    if order.driver_id != request.user.id or order.status != 'ON_THE_WAY':
        return redirect('driver_dashboard')

    order.status = "DELIVERED"
    order.save()

    return redirect('driver_dashboard')