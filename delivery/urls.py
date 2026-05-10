from django.urls import path

from .views import accept_delivery, complete_delivery, driver_dashboard


urlpatterns = [
    path('', driver_dashboard, name='driver_dashboard'),
    path('accept/<int:order_id>/', accept_delivery, name='accept_delivery'),
    path('complete/<int:order_id>/', complete_delivery, name='complete_delivery'),
]
