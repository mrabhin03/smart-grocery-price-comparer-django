from django.shortcuts import render, HttpResponseRedirect,redirect
from django.http import JsonResponse
from products.models import Product
from datetime import datetime, timedelta
from .models import Basket, BasketItem
from products.models import Coupon
from accounts.urls import views as Login
from Markets.models import MarketPrice,MarketUser
from django.db.models import Case, When
from django.contrib.auth.models import User


def getMarkets(basket_items,no):
    marketsPrice={}
    for data in basket_items:
            PriceData=MarketPrice.objects.filter(product=data.product)
            for tr in PriceData:
                couponMinus=0
                if data.coupon!=0:
                    couponMinus=couponCalculate(data.coupon,tr.market,tr.price)
                if tr.market.MarketID in marketsPrice:
                    marketsPrice[tr.market.MarketID][0] += ((tr.price)*data.quantity)-(couponMinus*data.couponCount)
                    marketsPrice[tr.market.MarketID][1]+=1
                else:
                    marketsPrice[tr.market.MarketID] = [((tr.price)*data.quantity)-(couponMinus*data.couponCount),1]
    required_count =basket_items.count()
    def sort_key(market_id):
        total_price, count = marketsPrice[market_id]
        return (total_price if count == required_count else float('inf'), total_price)

    LowCostMarkets = sorted(marketsPrice.keys(), key=sort_key)[:no]
    return LowCostMarkets


def getTotalCost(basket_items,LowCostMarkets,data_count):
    productCount={}
    totalCosts={}
    for data in basket_items:
        data.PriceValues=[]
        for Market in LowCostMarkets:
            try:
                PriceData=MarketPrice.objects.get(product=data.product,market__MarketID=Market)
                couponMinus=0
                if data.coupon!=0:
                    try:
                        couponh=Coupon.objects.get(coupon_id=data.coupon)
                    except Coupon.DoesNotExist:
                        data.coupon=0
                        data.couponCount=0
                        data.save()
                    couponMinus=couponCalculate(data.coupon,PriceData.market,PriceData.price)
                data.PriceValues.append({
                    "Price":PriceData.price,
                    "Coupon": 0 if couponMinus==0 else 1,
                    "Discount":PriceData.price-couponMinus
                })
                if Market in totalCosts:
                    productCount[Market]+=1
                    totalCosts[Market][0]+=(PriceData.price*data.quantity)
                    totalCosts[Market][1]+=(((PriceData.price)*data.quantity)-(couponMinus*data.couponCount))
                else:
                    productCount[Market]=1
                    totalCosts[Market] = [(PriceData.price*data.quantity), (((PriceData.price)*data.quantity)-(couponMinus*data.couponCount))]
            except MarketPrice.DoesNotExist:
                data.PriceValues.append({
                    "Price":-1,
                    "Coupon": 0,
                    "Discount":0
                })
    for Market in LowCostMarkets:
        if (productCount[str(Market)] != data_count):
            totalCosts[Market][1]=-1
            totalCosts[Market][0]=-1
    return totalCosts

def basket_view(request):
    bsk=request.GET.get("bask")
    session_id = None
    try:
        session_id = request.session["basket_id"]
        try:
            if bsk:
                session_id=bsk
                basketD = Basket.objects.get(id=session_id)
            else:
                basketD = Basket.objects.get(id=session_id)
                if basketD.status !=0:
                    session_id=None
        except Basket.DoesNotExist:
            session_id=None
    except KeyError:
        if request.user.is_authenticated:
            current_user = request.user
            try:
                basketdata=Basket.objects.filter(user__username=current_user).order_by('-modified_on').first()
                if basketdata  and basketdata.status==0:
                    session_id=basketdata.id
                else:
                    session_id = None
            except Basket.DoesNotExist:
                session_id = None
        else:
            session_id = None
    data_count=0
    if session_id:
        basket = Basket.objects.get(id=session_id)
        basket_items = basket.basketitem_set.all()
        data_count=basket_items.count()

        LowCostMarkets=getMarkets(basket_items,3)
        totalCosts=getTotalCost(basket_items,LowCostMarkets,data_count)

        Markets = MarketUser.objects.filter(MarketID__in=LowCostMarkets).order_by(
            Case(*[When(MarketID=pk, then=pos) for pos, pk in enumerate(LowCostMarkets)])
        )
        context = {"basket": basket,"basket_items":basket_items,'data_count':data_count,'Markets':Markets,"totalCosts":totalCosts,"bsk":bsk}
    else:
        empty_message = "Your basket is currently empty"
        context = {"empty": True, "empty_message": empty_message,'data_count':data_count}

    template = "basket/basket-view.html"
    return render(request, template, context)


def couponCalculate(couponid,market,actualPrice):
    couponMinus=0
    try:
        Coupon_data = Coupon.objects.get(coupon_id=couponid, shop_id=market)
        if Coupon_data.discount_type == "%":
            couponMinus=((actualPrice/100)*Coupon_data.discount)
        else:
            couponMinus=Coupon_data.discount
    except Coupon.DoesNotExist:
        couponMinus=0
        pass
    return couponMinus
def update_basket(request, slug):
    # session expires after x seconds of inactivity
    request.session.set_expiry(60 * 60)
    try:
        quantity = request.GET.get("quantity")
        update_quantity = True
    except ValueError:
        quantity = None
        update_quantity = False

    # Get if cart exists. if not create a new one.
    try:
        session_id = request.session["basket_id"]
        basketD = Basket.objects.get(id=session_id)
        if basketD.status!=0:
            raise KeyError
    except (KeyError, Basket.DoesNotExist):
        new_basket = Basket()
        new_basket.save()
        request.session["basket_id"] = new_basket.id
        session_id = new_basket.id

    basket = Basket.objects.get(id=session_id)
    if request.user.is_authenticated:
        current_user = request.user
        userDeatils=User.objects.get(username=current_user)
        basket.user=userDeatils
        basket.save()
    try:
        product = Product.objects.get(slug=slug)
    except Product.DoesNotExist:
        pass

    # the below returns ("Basket item object", "true/false")
    basket_item, created = BasketItem.objects.get_or_create(basket=basket, product=product)

    if quantity and update_quantity:
        quantity=int(quantity)
        if quantity <= 0:
            if basket_item.coupon !=0:
                coupondata=Coupon.objects.get(coupon_id=basket_item.coupon)
                coupondata.used-=basket_item.couponCount
                coupondata.save()
            basket_item.delete()
        else:
            if basket_item.quantity>quantity and basket_item.couponCount>quantity:
                nega=basket_item.couponCount-quantity
                coupondata=Coupon.objects.get(coupon_id=basket_item.coupon)
                coupondata.used-=nega
                coupondata.save()
                basket_item.couponCount-=nega
            basket_item.quantity = quantity
            basket_item.save()
    else:
        pass
    request.session["items_total"] = basket.basketitem_set.count()

    return HttpResponseRedirect(request.META.get("HTTP_REFERER"))


def coupon(request):
    dir=int(request.POST.get('DIR'))
    if dir==0:
        code=request.POST.get('value')
        coupon=Coupon.objects.filter(code=code).first()
        if coupon:
            Mode=1
            if coupon.total_usages<=coupon.used:
                return JsonResponse({"Mode":2,"Message":"Coupon already used","Product_id":coupon.product.id,"Coupon_id":coupon.coupon_id})
            else:
                if datetime.now().date()>coupon.expire_date:
                    return JsonResponse({"Mode":2,"Message":"Coupon Expired","Product_id":coupon.product.id,"Coupon_id":coupon.coupon_id})
                
                msg=("Do you want to add "+((str(coupon.discount)+coupon.discount_type) if coupon.discount_type=="%" else (coupon.discount_type+str(coupon.discount))) +" discount to "+coupon.product.name+"?")
                return JsonResponse({"Mode":Mode,"Message":msg,"Product_id":coupon.product.id,"Coupon_id":coupon.coupon_id})
        else:
            Mode=0
            return JsonResponse({"Mode":Mode,"ID":0})
    else:
        Coupon_id=int(request.POST.get('Coupon_id'))
        Basket_id=request.POST.get('Basket_id')
        basketitem=BasketItem.objects.get(id=Basket_id)
        if basketitem.coupon!=0:
            if basketitem.coupon!=Coupon_id:
                old_coupon_data=Coupon.objects.get(coupon_id=basketitem.coupon)
                old_coupon_data.used-=basketitem.couponCount
                basketitem.couponCount=0
                old_coupon_data.save()
            else:
                if basketitem.couponCount>=basketitem.quantity:
                    return JsonResponse({"Mode":143})
        basketitem.couponCount+=1
        basketitem.coupon=Coupon_id
        coupon_data=Coupon.objects.get(coupon_id=Coupon_id)
        coupon_data.used+=1
        coupon_data.save()
        basketitem.save()
        return JsonResponse({"Mode":88})
    

def user_check(request):
    # return redirect('accounts:login')
    if request.user.is_authenticated and not request.user.is_superuser:
        return JsonResponse({"Check":0})
    else:
        return JsonResponse({"Check":1})
    

def history(request):
    baskets=Basket.objects.filter(status=1).order_by("-created_on")
    si=1
    for basket in baskets:
        items=BasketItem.objects.filter(basket=basket)
        LowCostMarkets=getMarkets(items,1)
        totalCosts=getTotalCost(items,LowCostMarkets,items.count())
        basket.counts=items.count()
        if items.count()!=0:
            key = next(iter(totalCosts))
            basket.totalCost=totalCosts[key][0]
            basket.discount=totalCosts[key][1]
        basket.si=si
        si+=1
    data_count=baskets.count()
    return render(request, "basket/history.html",{"baskets":baskets,"data_count":data_count})
    


def checkout(request):
    basketid=request.GET.get('basketid')
    basket=Basket.objects.get(id=basketid)
    basket.status=1
    basket.save()
    if "basket_id" in request.session:
        del request.session["basket_id"]
    return redirect('basket:basket') 


def couponremove(request):
    basketitemid=request.GET.get('id')
    removeNo=int(request.GET.get('removeno'))
    basketitem=BasketItem.objects.get(id=basketitemid)
    couponid=basketitem.coupon
    if removeNo>=basketitem.couponCount:
        removeNo=basketitem.couponCount
        basketitem.coupon=0
    try:
        coupondata=Coupon.objects.get(coupon_id=couponid)
        coupondata.used-=removeNo
        print(removeNo)
        coupondata.save()
    except Coupon.DoesNotExist:
        print("Eror")
    basketitem.couponCount-=removeNo
    basketitem.save()
    return redirect('basket:basket') 