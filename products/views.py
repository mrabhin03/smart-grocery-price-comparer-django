from django.shortcuts import render, get_object_or_404
from .models import Product, Category,Coupon
from datetime import datetime, timedelta
from Markets.models import MarketPrice,MarketUser
from django.db.models import Case, When, IntegerField, Value,F
from basket.models import Basket,BasketItem

def filtered_products(request, category_slug):

    categories = Category.objects.all()
    products = Product.objects.all()

    session_id = None
    try:
        session_id = request.session["basket_id"]
    except (KeyError, Basket.DoesNotExist):
        session_id = None

    if category_slug:
        category = get_object_or_404(Category, slug=category_slug)
        products = products.filter(category=category)
        for data in products:
            marks=MarketPrice.objects.filter(product=data).order_by("price")
            quantity=1
            if session_id:
                try:
                    basketdata = Basket.objects.get(id=session_id)
                    productsval=BasketItem.objects.get(basket=basketdata,product=data)
                    quantity=productsval.quantity
                except (BasketItem.DoesNotExist,Basket.DoesNotExist):
                    quantity=1
            data.quantity=quantity
            
            data.MarketDetails=[]
            for markr in marks:
                data.MarketDetails.append(
                    {
                        "name":markr.market.MarketName,
                        "price":markr.price
                    }
                )
    template = "products/categories/filter.html"
    context = {"categories": categories, "products": products, "category": category}
    return render(request, template, context)


def main_products(request):
    products = Product.objects.all()
    session_id = None
    try:
        session_id = request.session["basket_id"]
    except (KeyError):
        session_id = None

    for data in products:
        marks=MarketPrice.objects.filter(product=data).order_by("price")
        quantity=1
        if session_id:
            try:
                basketdata = Basket.objects.get(id=session_id)
                productsval=BasketItem.objects.get(basket=basketdata,product=data)
                quantity=productsval.quantity
            except (BasketItem.DoesNotExist,Basket.DoesNotExist):
                quantity=1
        data.quantity=quantity

        data.MarketDetails=[]
        for markr in marks:
            data.MarketDetails.append(
                {
                    "name":markr.market.MarketName,
                    "price":markr.price
                }
            )
                

    return render(request, "products/main_products.html", {"products": products})


def categories(request):
    categories = Category.objects.all()
    return render(request, "products/categories.html", {"categories": categories})



def  coupons(request):
    marketDetails=MarketUser.objects.exclude(status=0)
    return render(request, "coupon-view.html",{"marketDetails":marketDetails})

def couponsView(request):
    if request.POST.get('page'):
        shop_id=request.POST.get('page')
        today=datetime.now().date()
        Coupon_data = (Coupon.objects.filter(shop__MarketID=shop_id, expire_date__gte=today,status=1).annotate(
                status_order=Case(
                    When(total_usages__lte=F('used'), then=Value(0)), 
                    When(status=1, then=Value(1)),    
                    default=Value(1),                             
                    output_field=IntegerField()
                )
            ).order_by('-status_order', 'expire_date'))
        for data in Coupon_data:
            priceCheck=MarketPrice.objects.get(product=data.product,market=data.shop_id)
            price=priceCheck.price
            value=data.discount
            if data.discount_type=='%':
                if data.discount>100:
                    value=100
                newprice=(price/100)*value
                newprice=price-newprice
            else:
                if data.discount>price:
                    value=price
                newprice=price-value
            newprice="{:.2f}".format(newprice)
            data.newprice=newprice
            data.marked_price=price
            data.save()
    marketDetails=MarketUser.objects.exclude(status=0)
    return render(request, "coupons.html", {"Coupon_data": Coupon_data})
