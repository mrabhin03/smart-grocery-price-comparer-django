from django.shortcuts import render
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.http import HttpResponseRedirect
from django.contrib.auth import login, logout
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.models import User
from basket.models import Basket

@csrf_exempt
def register_page(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            try:
                session_id = request.session["basket_id"]
                basket = Basket.objects.get(id=session_id)
                if request.user.is_authenticated:
                    current_user = request.user
                    userDeatils=User.objects.get(username=current_user)
                    basket.user=userDeatils
                    basket.save()
            except KeyError:
                a=0
            return HttpResponseRedirect("/")
    else:
        form = UserCreationForm()
    return render(request, "accounts/register.html", {'form': form})

@csrf_exempt
def login_page(request):
    if request.method == "POST":
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            try:
                session_id = request.session["basket_id"]
                basket = Basket.objects.get(id=session_id)
                if request.user.is_authenticated:
                    current_user = request.user
                    userDeatils=User.objects.get(username=current_user)
                    basket.user=userDeatils
                    basket.save()
            except KeyError:
                a=0
            return HttpResponseRedirect("/")
            # login in the user
    else:
        form = AuthenticationForm()
    return render(request, "accounts/login.html", {'form': form})

@csrf_exempt
def logout_page(request):
    logout(request)
    return HttpResponseRedirect("/")
