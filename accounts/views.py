"""Sign up, log in and log out.

* Sign up creates a regular user (not staff) and logs them in straight away.
* Both pages respect ?next= so a visitor who clicked "Sign in to review" comes back to the movie.
* Log out is POST only (Django 5 LogoutView), so a link cannot log someone out by accident.
* Profiles: a public page per user (/accounts/users/<username>/), editable only by its owner.
"""
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth import views as auth_views
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.core.paginator import Paginator
from django.db.models import Avg, Count
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme

from core.permissions import user_role
from movies.models import Movie

from .forms import AccountForm, LoginForm, ProfileForm, SignUpForm
from .models import Profile
from .roles import make_viewer


def safe_next(request, fallback="core:home"):
    """Only redirect to ?next= if it points to this site (prevents open redirects)."""
    nxt = request.POST.get("next") or request.GET.get("next")
    if nxt and url_has_allowed_host_and_scheme(nxt, allowed_hosts={request.get_host()}, require_https=request.is_secure()):
        return nxt
    return fallback


def signup(request):
    if request.user.is_authenticated:
        return redirect(safe_next(request))
    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()   # a normal user: not staff, not superuser, no permissions of its own
            make_viewer(user)    # every new account joins the "Viewer" group automatically
            login(request, user)
            messages.success(request, f"Welcome to H&HMDb, {user.username}! Your account was created.")
            return redirect(safe_next(request))
        messages.error(request, "Your account wasn't created. Please fix the errors below.")
    else:
        form = SignUpForm()
    return render(request, "accounts/signup.html", {"form": form, "next": safe_next(request, "")})


class SignInView(auth_views.LoginView):
    template_name = "accounts/login.html"
    authentication_form = LoginForm
    redirect_authenticated_user = True

    def form_valid(self, form):
        messages.success(self.request, f"Welcome back, {form.get_user().username}!")
        return super().form_valid(form)

    def form_invalid(self, form):
        messages.error(self.request, "Wrong username or password.")
        return super().form_invalid(form)


class SignOutView(auth_views.LogoutView):
    def post(self, request, *args, **kwargs):
        response = super().post(request, *args, **kwargs)
        messages.info(request, "You have been signed out.")
        return response


# ------------------------------------------------------------------------------------------------ profiles

REVIEWS_PER_PAGE = 6


def get_profile(user):
    """The user's profile (created on the fly for accounts made before profiles existed)."""
    return Profile.objects.get_or_create(user=user)[0]


def profile_detail(request, username):
    """Public profile: who they are, their rating stats, top-rated movies and every review they wrote."""
    person = get_object_or_404(User, username=username, is_active=True)
    profile = get_profile(person)
    reviews = person.reviews.select_related("movie").order_by("-created_at")
    stats = reviews.aggregate(total=Count("id"), average=Avg("score"), movies=Count("movie", distinct=True))
    # .order_by() clears the "newest first" ordering: otherwise SQL groups by date too and splits the counts
    counts = dict(reviews.order_by().values_list("score").annotate(n=Count("id")).values_list("score", "n"))
    distribution = [{"score": s, "count": counts.get(s, 0),
                     "percent": round(100 * counts.get(s, 0) / stats["total"]) if stats["total"] else 0}
                    for s in range(5, 0, -1)]
    genres = (reviews.values("movie__category").annotate(n=Count("id")).order_by("-n", "movie__category"))
    labels = dict(Movie.Category.choices)
    top_genre = labels.get(genres[0]["movie__category"]) if genres else None
    top_rated, seen = [], set()
    for review in reviews.order_by("-score", "-created_at"):
        if review.score >= 4 and review.movie_id not in seen:
            seen.add(review.movie_id)
            top_rated.append(review)
        if len(top_rated) == 6:
            break
    page_obj = Paginator(reviews, REVIEWS_PER_PAGE).get_page(request.GET.get("page"))
    return render(request, "accounts/profile_detail.html", {
        "person": person, "person_role": user_role(person), "profile": profile, "is_owner": request.user == person,
        "stats": stats,
        "distribution": distribution, "top_genre": top_genre, "top_rated": top_rated,
        "reviews": page_obj, "page_obj": page_obj,
        "last_review": reviews.first(),
    })


@login_required
def my_profile(request):
    return redirect("accounts:profile", username=request.user.username)


@login_required
def profile_edit(request):
    """Edit your own profile only — there is no username in the URL, so nobody can edit someone else's."""
    profile = get_profile(request.user)
    if request.method == "POST":
        account_form = AccountForm(request.POST, instance=request.user)
        profile_form = ProfileForm(request.POST, request.FILES, instance=profile)
        if account_form.is_valid() and profile_form.is_valid():
            account_form.save()
            saved = profile_form.save(commit=False)
            if profile_form.cleaned_data.get("remove_avatar") and not request.FILES.get("avatar"):
                saved.avatar.delete(save=False)
                saved.avatar = ""
            saved.save()
            messages.success(request, "Your profile was updated.")
            return redirect(profile)
        messages.error(request, "Your profile wasn't saved. Please fix the errors below.")
    else:
        account_form = AccountForm(instance=request.user)
        profile_form = ProfileForm(instance=profile)
    return render(request, "accounts/profile_edit.html", {
        "account_form": account_form, "profile_form": profile_form, "profile": profile})


class ChangePasswordView(auth_views.PasswordChangeView):
    """Change password; Django keeps you signed in afterwards."""
    template_name = "accounts/password_change.html"

    def get_success_url(self):
        return get_profile(self.request.user).get_absolute_url()

    def form_valid(self, form):
        messages.success(self.request, "Your password was changed.")
        return super().form_valid(form)
