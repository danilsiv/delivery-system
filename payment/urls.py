from django.urls import path

from .views import callback, liqpay, payment_success


urlpatterns = [
    path('liqpay/<int:order_id>/', liqpay, name='liqpay'),
    path('callback/', callback, name='payment_callback'),
    path('success/', payment_success, name='payment_success'),
]
