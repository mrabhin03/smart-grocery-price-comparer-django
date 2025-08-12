from django.urls import path, re_path
from . import views

app_name = "markets"

urlpatterns = [
    path('', views.login, name="login"),
    path('login/', views.login, name="login"),
    path('logout/', views.logout, name="logout"),
    path('login_check/', views.login_check, name='login_check'),
    path('market_home', views.market_home, name='market_home'),
    path('coupons', views.coupons, name='coupons'),
    path('settings', views.settings, name='settings'),
    path('ManageMarketPrice/', views.ManageMarketPrice, name='ManageMarketPrice'),
    path('CouponCodeManage/', views.CouponCodeManage, name='CouponCodeManage'),
    path('MarketManage/', views.MarketManage, name='MarketManage'),
]
