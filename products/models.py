from django.db import models
import random
import string
from django.urls import reverse

class Category(models.Model):
    name = models.CharField(max_length=150, db_index=True)
    slug = models.SlugField(max_length=50, unique=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    thumbnail = models.ImageField(default='default-product.png', blank=True)

    class Meta:
        ordering = ('name', )
        verbose_name = 'category'
        verbose_name_plural = 'categories'

    def get_absolute_url(self):
        return reverse('products:filtered_products', args=[self.slug])

    def __str__(self):
        return self.name


class Product(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    name = models.CharField(max_length=100, db_index=True)
    slug = models.SlugField(max_length=50, db_index=True)

    created_on = models.DateTimeField(auto_now_add=True)
    modified_on = models.DateTimeField(auto_now=True)
    thumbnail = models.ImageField(default='default-product.png', blank=True)

    class Meta:
        ordering = ('name', )
        index_together = (('id', 'slug'),)

    def __str__(self):
        return self.name


class Coupon(models.Model):
    coupon_id = models.AutoField(primary_key=True)
   

    DISCOUNT_TYPE_CHOICES = [
        ('%', '%'),
        ('£', '£')
    ]

    product = models.ForeignKey(Product, on_delete=models.CASCADE,null=False)
    shop = models.ForeignKey('Markets.MarketUser', on_delete=models.CASCADE, related_name='coupons')
    code = models.CharField(max_length=9, unique=True, blank=True)
    expire_date = models.DateField(null=False, blank=False)
    discount = models.FloatField(null=False, blank=False, default=10)
    discount_type = models.CharField(max_length=1, choices=DISCOUNT_TYPE_CHOICES, null=False, blank=False, default='%')
    used = models.IntegerField(default=0) 
    total_usages = models.IntegerField(default=1,null=False) 
    status=models.IntegerField(default=1)

    def save(self, *args, **kwargs):
        if not self.code:
            self.code = self.generate_unique_code()
        super().save(*args, **kwargs)

    def generate_unique_code(self):
        while True:
            code = f"{random.randint(0, 999999):06d}{random.choice(string.ascii_uppercase)}{random.choice(string.ascii_uppercase)}"
            if not Coupon.objects.filter(code=code).exists():
                return code

    def __str__(self):
        return f"{self.shop} - {self.code} - {self.product.name}"
