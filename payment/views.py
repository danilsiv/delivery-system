import base64
import hashlib
import json

from django.conf import settings
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.csrf import csrf_exempt

from orders.models import Order
from .models import PaymentTransaction

try:
    from liqpay import LiqPay
except ImportError:  # pragma: no cover
    LiqPay = None


def liqpay(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    if LiqPay is None:
        return HttpResponse('LiqPay SDK is not installed.', status=500)

    liqpay = LiqPay(
        settings.LIQPAY_PUBLIC_KEY,
        settings.LIQPAY_PRIVATE_KEY
    )

    params = {
        'action': 'pay',
        'amount': str(order.total_price),
        'currency': 'UAH',
        'description': f'Restaurant Order #{order.id}',
        'order_id': str(order.id),
        'version': 3,
        'sandbox': 1,
        'server_url': 'http://127.0.0.1:8000/payment/callback/',
        'result_url': 'http://127.0.0.1:8000/orders/success/'
    }

    signature = liqpay.cnb_signature(params)

    data = liqpay.cnb_data(params)

    return render(
        request,
        'payment/payment.html',
        {
            'signature': signature,
            'data': data,
            'order': order,
        }
    )


@csrf_exempt
def callback(request):
    data = request.POST.get('data')
    signature = request.POST.get('signature')
    if not data or not signature:
        return HttpResponse(status=400)

    expected_signature = base64.b64encode(
        hashlib.sha1(
            f'{settings.LIQPAY_PRIVATE_KEY}{data}{settings.LIQPAY_PRIVATE_KEY}'.encode()
        ).digest()
    ).decode()
    if expected_signature != signature:
        return HttpResponse(status=400)

    payload = json.loads(base64.b64decode(data).decode())
    order = get_object_or_404(Order, id=payload.get('order_id'))

    status = payload.get('status', '')
    transaction_status = 'SUCCESS' if status in {'success', 'sandbox'} else 'FAILED'
    PaymentTransaction.objects.create(
        order=order,
        amount=order.total_price,
        external_id=payload.get('payment_id', ''),
        status=transaction_status,
        raw_data=json.dumps(payload),
    )

    if transaction_status == 'SUCCESS':
        order.paid = True
        if order.status == 'NEW':
            order.status = 'COOKING'
        order.save(update_fields=['paid', 'status'])

    return HttpResponse('ok')


def payment_success(request):
    return redirect('success')