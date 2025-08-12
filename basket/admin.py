from django.contrib import admin

# Register your models here.s
from .models import Basket, BasketItem


class BasketAdmin(admin.ModelAdmin):
    list_display = ['user','created_on','status']
    list_editable = ['status']
    class Meta:
        model = Basket


admin.site.register(Basket, BasketAdmin)


admin.site.register(BasketItem)
