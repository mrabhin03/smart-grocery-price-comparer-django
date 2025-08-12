from django.urls import path, re_path
from . import views

app_name = "basket"

urlpatterns = [
    path('basket/', views.basket_view, name="basket"),
    path('history/', views.history, name="history"),
    path('coupon/', views.coupon, name="coupon"),
    path('checkout/', views.checkout, name="checkout"),
    path('couponremove/', views.couponremove, name="couponremove"),
    path('usercheck/', views.user_check, name="user_check"),
    re_path(r'(?P<slug>[\w-]+)/', views.update_basket, name="update")
]
