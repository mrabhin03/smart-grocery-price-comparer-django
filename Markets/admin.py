from django.contrib import admin
from .models import MarketUser,MarketPrice

class MarketUserAdmin(admin.ModelAdmin):
    list_display = ['MarketID','MarketName','password', 'status']
    list_editable=['MarketName','password','status']
class MarketPrices(admin.ModelAdmin):
    list_display = ['Price_id','market','product', 'price']
    list_editable=['market','product','price']

admin.site.register(MarketUser, MarketUserAdmin)
admin.site.register(MarketPrice, MarketPrices)
