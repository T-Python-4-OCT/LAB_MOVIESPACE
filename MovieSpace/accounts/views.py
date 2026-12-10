from django.conf import settings
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth import login as auth_login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView, redirect_to_login
from django.db.models import Avg
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from movies.models import Movie

from .forms import EmailAuthenticationForm, ProfileForm, RegistrationForm
from .models import Bookmark, Profile


def signup(request):
    if request.user.is_authenticated:
        return redirect("home")

    next_url = request.POST.get("next") or request.GET.get("next", "")
    form = RegistrationForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        user = form.save(files=request.FILES)
        auth_login(
            request,
            user,
            backend="accounts.backends.EmailOrUsernameModelBackend",
        )
        messages.success(
            request, "Your account has been created. You are now signed in."
        )
        if not url_has_allowed_host_and_scheme(
            next_url,
            allowed_hosts={request.get_host()},
            require_https=request.is_secure(),
        ):
            next_url = reverse("home")
        return HttpResponseRedirect(next_url)

    return render(
        request,
        "accounts/auth_form.html",
        {
            "form": form,
            "page_title": "Create your account",
            "submit_label": "Create account",
            "alternate_prompt": "Already have an account?",
            "alternate_url": reverse("login"),
            "alternate_label": "Log in",
            "next_url": next_url,
        },
    )


def user_profile(request, user_id):
    profile_user = get_object_or_404(get_user_model(), pk=user_id)
    profile, _ = Profile.objects.get_or_create(user=profile_user)
    reviews = (
        profile_user.movie_reviews.select_related("movie")
        .prefetch_related("movie__movie_categories")
        .all()
    )
    bookmarks = None
    if request.user.is_authenticated and request.user.pk == profile_user.pk:
        bookmarks = (
            Movie.objects.filter(bookmarks__user=profile_user)
            .prefetch_related("movie_categories")
            .annotate(average_review_score=Avg("reviews__score"))
        )
    display_name = profile_user.get_full_name() or f"Member {profile_user.pk}"
    return render(
        request,
        "accounts/profile.html",
        {
            "profile": profile,
            "profile_user": profile_user,
            "bookmarks": bookmarks,
            "profile_reviews": reviews,
            "display_name": display_name,
            "can_edit_profile": request.user.is_authenticated
            and (request.user.pk == profile_user.pk or request.user.is_superuser),
            "is_own_profile": request.user.is_authenticated
            and request.user.pk == profile_user.pk,
        },
    )


@login_required
def profile_update(request, user_id):
    profile_user = get_object_or_404(get_user_model(), pk=user_id)
    if request.user.pk != profile_user.pk and not (
        request.user.is_active and request.user.is_superuser
    ):
        messages.error(request, "You can only edit your own profile.")
        return redirect("profile_detail", user_id=profile_user.pk)
    profile, _ = Profile.objects.get_or_create(user=profile_user)
    form = ProfileForm(
        request.POST or None,
        request.FILES or None,
        instance=profile,
    )
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Your profile was updated.")
        return redirect("profile_detail", user_id=profile_user.pk)
    return render(
        request,
        "accounts/profile_form.html",
        {"form": form, "profile_user": profile_user},
    )


@require_POST
def toggle_bookmark(request, movie_id):
    movie = get_object_or_404(Movie, pk=movie_id)
    detail_url = reverse("movie_detail", args=[movie.pk])
    if not request.user.is_authenticated:
        return redirect_to_login(detail_url, login_url=reverse("login"))
    action = request.POST.get("action")
    if action == "add":
        _, created = Bookmark.objects.get_or_create(user=request.user, movie=movie)
        if created:
            messages.success(request, f"“{movie.title}” was added to your favorites.")
        else:
            messages.info(request, f"“{movie.title}” is already in your favorites.")
    elif action == "remove":
        deleted, _ = Bookmark.objects.filter(
            user=request.user, movie=movie
        ).delete()
        if deleted:
            messages.success(request, f"“{movie.title}” was removed from your favorites.")
    else:
        messages.error(request, "Invalid favorite action.")
    next_url = request.POST.get("next", "")
    if not url_has_allowed_host_and_scheme(
        next_url,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        next_url = detail_url
    return HttpResponseRedirect(next_url)


class EmailLoginView(LoginView):
    authentication_form = EmailAuthenticationForm
    template_name = "accounts/auth_form.html"
    redirect_authenticated_user = True

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(
            {
                "page_title": "Welcome back",
                "submit_label": "Log in",
                "alternate_prompt": "New to MovieSpace?",
                "alternate_url": reverse("signup"),
                "alternate_label": "Create an account",
                "next_url": self.get_redirect_url(),
            }
        )
        return context

    def form_valid(self, form):
        messages.success(self.request, "You are now signed in.")
        return super().form_valid(form)


class EmailLogoutView(LogoutView):
    next_page = settings.LOGOUT_REDIRECT_URL
