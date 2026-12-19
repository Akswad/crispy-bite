from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth.decorators import login_required

from .models import Product, CartItem


def home(request):
    products = Product.objects.filter(available=True)[:6]

    return render(
        request,
        "home.html",
        {"products": products}
    )


def signup(request):

    if request.user.is_authenticated:
        return redirect("products")

    if request.method == "POST":

        username = request.POST.get("username", "").strip()
        email = request.POST.get("email", "").strip()
        password = request.POST.get("password", "")
        confirm_password = request.POST.get("confirm_password", "")

        if not username or not email or not password:
            messages.error(request, "Please fill all fields.")
            return redirect("signup")

        if password != confirm_password:
            messages.error(request, "Passwords do not match.")
            return redirect("signup")

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
            return redirect("signup")

        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already registered.")
            return redirect("signup")

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        user.save()

        messages.success(request, "Account created successfully!")

        return redirect("login")

    return render(request, "signup.html")


def user_login(request):

    if request.user.is_authenticated:
        return redirect("products")

    if request.method == "POST":

        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:

            login(request, user)

            return redirect("products")

        messages.error(
            request,
            "Invalid username or password."
        )

    return render(request, "login.html")


def user_logout(request):

    logout(request)

    return redirect("home")


@login_required
def products(request):

    all_products = Product.objects.filter(
        available=True
    )

    return render(
        request,
        "products.html",
        {
            "products": all_products
        }
    )


@login_required
def add_to_cart(request, product_id):

    product = get_object_or_404(
        Product,
        id=product_id,
        available=True
    )

    cart_item, created = CartItem.objects.get_or_create(
        user=request.user,
        product=product
    )

    if not created:
        cart_item.quantity += 1
        cart_item.save()

    return redirect("cart")


@login_required
def cart(request):

    items = CartItem.objects.filter(
        user=request.user
    ).select_related("product")

    total = sum(
        item.total_price()
        for item in items
    )

    return render(
        request,
        "cart.html",
        {
            "items": items,
            "total": total
        }
    )


@login_required
def increase_cart(request, item_id):

    item = get_object_or_404(
        CartItem,
        id=item_id,
        user=request.user
    )

    item.quantity += 1
    item.save()

    return redirect("cart")


@login_required
def decrease_cart(request, item_id):

    item = get_object_or_404(
        CartItem,
        id=item_id,
        user=request.user
    )

    if item.quantity > 1:
        item.quantity -= 1
        item.save()
    else:
        item.delete()

    return redirect("cart")


@login_required
def remove_from_cart(request, item_id):

    item = get_object_or_404(
        CartItem,
        id=item_id,
        user=request.user
    )

    item.delete()

    return redirect("cart")
def products(request):
    items = Product.objects.filter(available=True)
    return render(request, 'products.html', {'products': items})