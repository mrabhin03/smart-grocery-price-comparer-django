from django.shortcuts import render,redirect
from Markets.models import MarketPrice,MarketUser
# from django.http import HttpResponse
from products.models import Product
from basket.models import Basket,BasketItem
from django.http import JsonResponse

def homepage(request):
    # return HttpResponse("homepage")
    return render(request, "homepage.html")


def about(request):
    # return HttpResponse("about")
    return render(request, "about.html")


def market(request):
    shop_id=request.GET.get('Market')
    session_id = None
    try:
        session_id = request.session["basket_id"]
    except (KeyError):
        session_id = None
    try:
        store=MarketUser.objects.get(MarketID=shop_id)
        StoreDetails=MarketPrice.objects.filter(market=store).order_by("product")
        for data in StoreDetails:
            quantity=1
            if session_id:
                try:
                    basketdata = Basket.objects.get(id=session_id)
                    productsval=BasketItem.objects.get(basket=basketdata,product=data.product)
                    quantity=productsval.quantity
                except (BasketItem.DoesNotExist,Basket.DoesNotExist):
                    quantity=1
            data.quantity=quantity
    except (MarketUser.DoesNotExist):
        return redirect('Markets')
    except MarketPrice.DoesNotExist:
        StoreDetails=[]
        store=[]
    return render(request, "products/Market.html", {"products": StoreDetails,"store":store})

def Markets(request):
    marketDetails=MarketUser.objects.all()
    return render(request,"Markets.html",{"marketDetails":marketDetails})