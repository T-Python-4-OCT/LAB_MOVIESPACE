from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from .models import Profile
from django.contrib.auth.decorators import login_required
from .forms import ProfileForm
from django.core.paginator import Paginator
from django.db import transaction





def register_view(request):
    if request.method == "POST":
        username = request.POST["username"]
        email = request.POST["email"]
        password = request.POST["password"]

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return render(request, "accounts/register.html")

        with transaction.atomic():
            user = User.objects.create_user(username=username, email=email, password=password)
            Profile.objects.create(user=user)
        messages.success(request, "Account created successfully! Please login.")
        return redirect("accounts:login")
    return render(request, "accounts/register.html")




def login_view(request):
    if request.method == "POST":
        username = request.POST["username"]
        password = request.POST["password"]
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect("movies:home")
        messages.error(request, "Invalid username or password")
    return render(request, "accounts/login.html")



def logout_view(request):
    logout(request)
    return redirect("movies:home")




@login_required
def profile_view(request):
    profile, created = Profile.objects.get_or_create(user=request.user)
    reviews = request.user.reviews.select_related("movie").order_by("-created_at")

    paginator = Paginator(reviews, 5)
    page_obj = paginator.get_page(request.GET.get("page"))

    context = {
        "profile": profile,
        "page_obj": page_obj,
    }
    return render(request, "accounts/profile.html", context)






@login_required
def profile_edit_view(request):
    profile, created = Profile.objects.get_or_create(user=request.user)

    if request.method == "POST":
        form = ProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully!")
            return redirect("accounts:profile")
    else:
        form = ProfileForm(instance=profile)

    return render(request, "accounts/profile_edit.html", {"form": form, "profile": profile})