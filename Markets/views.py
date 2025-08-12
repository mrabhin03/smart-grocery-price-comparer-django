from .models import MarketUser,MarketPrice
from products.models import Product,Coupon
from django.shortcuts import render, redirect
from django.contrib.auth.hashers import check_password
from django.http import JsonResponse
import random
import string
from django.db.models import Case, When, IntegerField, Value,F
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt


def login(request):
    if request.session.get('markets'):
        return redirect('markets:market_home') 

    return render(request, "login.html")

@csrf_exempt
def login_check(request):
    if request.method == 'POST':
        market_id = request.POST.get('MarketID')
        raw_password = request.POST.get('password')

        try:
            user = MarketUser.objects.get(MarketID=market_id)
            if check_password(raw_password, user.password):
                request.session['markets'] = user.MarketID
                return redirect('markets:market_home')  
            else:
                return render(request, 'login.html', {'error': 'Invalid password'})

        except MarketUser.DoesNotExist:
            return render(request, 'login.html', {'error': 'User not found'})

    return redirect('markets:login')

def logout(request):
    if 'markets' in request.session:
        del request.session['markets']
    return redirect('markets:login')

def market_home(request):
    if request.session.get('markets'):
        marketId=request.session['markets']
        Theproduct = MarketPrice.objects.filter(market__MarketID=marketId).order_by("product__name")
        product_ids = Theproduct.values_list('product_id', flat=True)
        remaining_products = Product.objects.exclude(id__in=product_ids)
        return render(request, 'ProductDetails.html',{"MarketPrices": Theproduct,"marketId":marketId,"allproducts":remaining_products})
    return redirect('markets:login')

def ManageMarketPrice(request):
    if request.method == 'GET':
        Mode = int(request.GET.get('Mode'))
        if Mode:
            if Mode==3:
                return deleteMarket(request)
            elif Mode==1:
                return addPrice(request)
            elif Mode==2:
                return changePrice(request)
        return JsonResponse({"error": "Missing"}, status=400)
    return JsonResponse({"error": "Invalid request method"}, status=405)


def changePrice(request):
    if request.method == 'GET':
        pid = request.GET.get('pid')
        price = request.GET.get('price')

        if pid and price:
            try:
                market_price = MarketPrice.objects.get(Price_id=pid)
                market_price.price = price
                market_price.save()

                return JsonResponse({"message": "Price updated successfully!"})
            except MarketPrice.DoesNotExist:
                return JsonResponse({"error": "Something went wrong"}, status=404)

        return JsonResponse({"error": "Missing"}, status=400)

    return JsonResponse({"error": "Invalid request method"}, status=405)

def addPrice(request):
    if request.method == 'GET':
        Marketid = request.GET.get('Marketid')
        productid = request.GET.get('productid')
        productprice = request.GET.get('productprice')

        if productprice and productid and Marketid:
            try:
                MarketU = MarketUser.objects.get(MarketID=Marketid)
                Produ=Product.objects.get(id=productid)
                MarketPrice.objects.create(
                    market=MarketU,
                    product=Produ,
                    price=productprice
                )

                return JsonResponse({"message": "new Price add successfully!"})
            except MarketPrice.DoesNotExist:
                return JsonResponse({"error": "Something went wrong"}, status=404)

        return JsonResponse({"error": "Missing "}, status=400)

    return JsonResponse({"error": "Invalid request method"}, status=405)


def deleteMarket(request):
    if request.method == 'GET':
        deleteid = request.GET.get('Marketid')
        if deleteid:
            try:
                MarketPrice.objects.filter(Price_id=deleteid).delete()

                return JsonResponse({"message": "Price deleted successfully!"})
            except MarketPrice.DoesNotExist:
                return JsonResponse({"error": "Something went wrong"}, status=404)

        return JsonResponse({"error": "Missing "}, status=400)

    return JsonResponse({"error": "Invalid request method"}, status=405)

def coupons(request):
    if request.session.get('markets'):
        marketId=request.session['markets']
        today = timezone.now().date()

        Theproduct = (
            Coupon.objects
            .filter(shop__MarketID=marketId)
            .annotate(
                status_order=Case(
                    When(status=0, then=Value(-1)),   
                    When(expire_date__lt=today, then=Value(0)), 
                    When(total_usages__lte=F('used'), then=Value(0)), 
                    When(status=1, then=Value(1)),    
                    default=Value(-1),                             
                    output_field=IntegerField()
                )
            )
            .order_by('-status_order', 'expire_date')
        )
        for ar in Theproduct:
            ar.NewDate=str(ar.expire_date)

        AllProduct = Product.objects.all()
        return render(request, 'CouponDetails.html',{"Coupons": Theproduct,"marketId":marketId,"allproducts":AllProduct,"NewCode":generate_coupon_code(request)})
    return redirect('markets:login')

def generate_coupon_code(request):
        while True:
            code = f"{random.randint(0, 999999):06d}{random.choice(string.ascii_uppercase)}{random.choice(string.ascii_uppercase)}"
            if not Coupon.objects.filter(code=code).exists():
                if request.GET.get('Mode'):
                    return JsonResponse({"Code": code}, status=200)
                else:
                    return code
        return JsonResponse({"Code": "Error"}, status=500)


def CouponCodeManage(request):
    if request.method == 'GET':
        Mode = int(request.GET.get('Mode'))
        if Mode:
            if Mode==5:
                return generate_coupon_code(request)
            elif Mode==6:
                return couponCheck(request)
            elif Mode==1:
                return createCoupon(request)
            elif Mode==2:
                return editCoupon(request)
            elif Mode==3:
                return deleteCoupon(request)
        return JsonResponse({"error": "Missing"}, status=400)
    return JsonResponse({"error": "Invalid request method"}, status=405)    


def createCoupon(request):
    if request.method == 'GET':
        MarketID = request.GET.get('MarketID')
        productid = request.GET.get('productid')
        couponCode = request.GET.get('couponCode')
        expDate = request.GET.get('expDate')
        DiscountValue = request.GET.get('DiscountValue')
        DiscountType = request.GET.get('DiscountType')
        Usage = request.GET.get('Usage')

        if MarketID and productid and couponCode and expDate and DiscountValue and DiscountType and Usage:
            try:
                MarketU = MarketUser.objects.get(MarketID=MarketID)
                Produ=Product.objects.get(id=productid)
                Coupon.objects.create(
                    product=Produ,
                    shop=MarketU,
                    code=couponCode,
                    expire_date=expDate,
                    discount=DiscountValue,
                    discount_type=DiscountType,
                    total_usages=Usage
                )

                return JsonResponse({"message": "new Coupon add successfully!"})
            except MarketPrice.DoesNotExist:
                return JsonResponse({"error": "Something went wrong"}, status=404)

        return JsonResponse({"error": "Missing "}, status=400)

    return JsonResponse({"error": "Invalid request method"}, status=405)


def editCoupon(request):
    if request.method == 'GET':
        Couponid = request.GET.get('Couponid')
        Timesvalue = request.GET.get('Timesvalue')
        Evalue = request.GET.get('Evalue')

        if Evalue and Timesvalue and Couponid:
            try:
                couponDetails = Coupon.objects.get(coupon_id=Couponid)
                couponDetails.expire_date = Evalue
                couponDetails.total_usages=Timesvalue
                couponDetails.save()

                return JsonResponse({"message": "Coupon updated successfully!"})
            except MarketPrice.DoesNotExist:
                return JsonResponse({"error": "Something went wrong"}, status=404)

        return JsonResponse({"error": "Missing"}, status=400)

    return JsonResponse({"error": "Invalid request method"}, status=405)


def deleteCoupon(request):
    if request.method == 'GET':
        couponId = request.GET.get('couponID')
        Status = int(request.GET.get('Status'))
        if couponId and Status:
            try:
                Coupont=Coupon.objects.get(coupon_id=couponId)
                if Status==1:
                    Coupont.status=1
                    Coupont.save()
                    return JsonResponse({"message": "Recoved successfully!"})
                else:
                    if Coupont.used>0:
                        Coupont.status=0
                        Coupont.save()
                        return JsonResponse({"message": "Coupon already in use! added to archive"})
                    else:
                        Coupon.objects.filter(coupon_id=couponId).delete()
                        return JsonResponse({"message": "Deleted successfully!"})

            except MarketPrice.DoesNotExist:
                return JsonResponse({"error": "Something went wrong"}, status=404)
            
        return JsonResponse({"message": "Missing "}, status=200)
    return JsonResponse({"error": "Invalid request method"}, status=405)


def couponCheck(request):
    if request.method == 'GET':
        couponCode = request.GET.get('couponCode')
        if couponCode:
            if not Coupon.objects.filter(code=couponCode).exists():
                return JsonResponse({"CodeExist": "Available"}, status=200)
            else:
                return JsonResponse({"CodeExist": "Not Available"}, status=200)
        return JsonResponse({"CodeExist": "Missing "}, status=200)
    return JsonResponse({"error": "Invalid request method"}, status=405)


def settings(request):
    if request.session.get('markets'):
        marketId=request.session['markets']
        marketDetails=MarketUser.objects.get(MarketID=marketId)
        return render(request, 'settings.html',{"marketDetails":marketDetails})
    return redirect('markets:login')


def MarketManage(request):
    if request.method == "POST":
        Mode=int(request.POST.get('Mode'))
        if Mode:
            if Mode==1:
                return update_profile_photo(request)
            elif Mode==2:
                return update_profile_name(request)
            elif Mode==3:
                return update_password(request)
        return JsonResponse({"message": "Missing "}, status=200)
    return JsonResponse({"error": "Invalid request method"}, status=405)

def update_profile_photo(request):
    if request.method == "POST":
        photo = request.FILES.get('photo')
        marketID=request.POST.get('marketID')
        if not photo:
            return JsonResponse({'success': False, 'error': 'No file uploaded'}, status=400)
        marketDetails=MarketUser.objects.get(id=marketID)
        marketDetails.Logo = photo
        marketDetails.save()

        return JsonResponse({
            'success': True,
            'new_photo_url': marketDetails.Logo.url
        })

    return JsonResponse({'success': False, 'error': 'Invalid request'}, status=400)

def update_profile_name(request):
    if request.method == "POST":
        marketID=request.POST.get('marketID')
        Name=request.POST.get('Name')
        if Name and marketID:
            marketDetails=MarketUser.objects.get(id=marketID)
            marketDetails.MarketName = Name
            marketDetails.save()

            return JsonResponse({
                'success': True,
                'message': "Name Changed"
            })
        return JsonResponse({'success': False, 'error': 'Missing'}, status=400)

    return JsonResponse({'success': False, 'error': 'Invalid request'}, status=400)

def update_password(request):
    if request.method == "POST":
        marketID=request.POST.get('marketID')
        password=request.POST.get('password')
        if password and marketID:
            marketDetails=MarketUser.objects.get(id=marketID)
            marketDetails.password = password
            marketDetails.save()

            return JsonResponse({
                'success': True,
                'message': "password Changed"
            })
        return JsonResponse({'success': False, 'error': 'Missing'}, status=400)

    return JsonResponse({'success': False, 'error': 'Invalid request'}, status=400)






