from django.contrib import admin
from .models import Category, Product, Coupon
import random
import string
from datetime import datetime, timedelta
from django.core.exceptions import ValidationError

class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug']
    prepopulated_fields = {'slug': ('name',)}

admin.site.register(Category, CategoryAdmin)

class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'created_on', 'modified_on']
    list_filter = ['category']
    search_fields = ['name']
    prepopulated_fields = {'slug': ('name',)}

admin.site.register(Product, ProductAdmin)

class CouponAdmin(admin.ModelAdmin):
    list_display = ['coupon_id', 'product_name', 'shop', 'code', 'discount', 'discount_type', 'used', 'total_usages', 'expire_date']
    list_filter = ['shop', 'expire_date', 'discount_type']
    search_fields = ['code', 'product__name']
    readonly_fields = ['used']
    list_editable = ['shop', 'expire_date', 'discount', 'discount_type','total_usages','used']

    def product_name(self, obj):
        return obj.product.name

    def get_changeform_initial_data(self, request):
        unique_code = self.generate_unique_code()
        date=self.get_tomorrows_date()
        return {'code': unique_code,'expire_date':date}

    def generate_unique_code(self):
        while True:
            code = f"{random.randint(0, 999999):06d}{random.choice(string.ascii_uppercase)}{random.choice(string.ascii_uppercase)}"
            if not Coupon.objects.filter(code=code).exists():
                return code
    def get_tomorrows_date(self):
        return datetime.now().date() + timedelta(days=1)
    
    def save_model(self, request, obj, form, change):
        if obj.expire_date < datetime.now().date():
            raise ValidationError("Expire date cannot be earlier than today.")
        super().save_model(request, obj, form, change)

admin.site.register(Coupon, CouponAdmin)

