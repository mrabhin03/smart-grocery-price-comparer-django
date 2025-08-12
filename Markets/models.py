from django.db import models
from django.contrib.auth.hashers import make_password
from products.models import Product

class MarketUser(models.Model):
    STATUS_CHOICES = (
        (0, 'Inactive'),
        (1, 'Active'),
    )


    MarketID = models.CharField(max_length=150, unique=True)
    MarketName = models.CharField(max_length=150, unique=True)
    Logo = models.ImageField(default='default-product.png', blank=True)
    password = models.CharField(max_length=300)
    location = models.CharField(max_length=300)
    status = models.IntegerField(choices=STATUS_CHOICES, default=0)

    def save(self, *args, **kwargs):
        if not self.password.startswith('pbkdf2_'):
            self.password = make_password(self.password)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.MarketID
    
class MarketPrice(models.Model):
    Price_id = models.AutoField(primary_key=True)
    market = models.ForeignKey(MarketUser, on_delete=models.CASCADE, related_name='prices')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    price = models.FloatField()

    def __str__(self):
        return f"{self.Price_id} - {self.market.MarketID} - {self.product.name} - £{self.price}"

