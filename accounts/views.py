from django.contrib import messages
from django.contrib.auth import get_user_model, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import Group
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Avg, Count
from django.shortcuts import get_object_or_404, render, redirect
from django.utils.http import url_has_allowed_host_and_scheme

from movies.models import Movie

from .decorators import admin_only
from .forms import ProfileForm
from .models import Profile

User = get_user_model()

# Roles on the Team page: role key -> (label, group name). "user" has no group.
ROLES = {
    'user': ('User', None),
    'editor': ('Editor', 'Editors'),
    'moderator': ('Moderator', 'Moderators'),
}
ROLE_GROUPS = [group for _, group in ROLES.values() if group]
MEMBERS_PER_PAGE = 10


def get_next_url(request):
    """The page to return to after signing up or logging in (only pages on this site)."""
    next_url = request.POST.get('next') or request.GET.get('next')
    if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
        return next_url
    return None


def signup_view(request):
    if request.user.is_authenticated:
        return redirect('main:home')

    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Every new user gets an empty profile right away
            Profile.objects.create(user=user)
            login(request, user)
            messages.success(request, f'Welcome to MovieSpace, {user.username}!')
            return redirect(get_next_url(request) or 'main:home')
        messages.error(request, 'Your account was not created. Please fix the fields marked below.')
    else:
        form = UserCreationForm()

    return render(request, 'accounts/signup.html', {
        'form': form,
        'next': get_next_url(request) or '',
    })


def login_view(request):
    if request.user.is_authenticated:
        return redirect('main:home')

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Welcome back, {user.username}.')
            return redirect(get_next_url(request) or 'main:home')
        messages.error(request, 'Wrong username or password. Please try again.')
    else:
        form = AuthenticationForm(request)

    return render(request, 'accounts/login.html', {
        'form': form,
        'next': get_next_url(request) or '',
    })


def logout_view(request):
    # Logging out changes data (the session), so it only happens with POST
    if request.method == 'POST':
        logout(request)
        messages.success(request, 'You have logged out.')
    return redirect('main:home')


def profile_view(request, username):
    profile_user = get_object_or_404(User, username=username)
    # get_or_create: users made before profiles existed (e.g. by createsuperuser) get one now
    profile, _ = Profile.objects.get_or_create(user=profile_user)
    reviews = profile_user.reviews.select_related('movie').order_by('-created_at')

    # The favorite movie is shown as a movie card, which needs its average rating
    favorite = None
    if profile.favorite_movie_id:
        favorite = Movie.objects.annotate(avg_score=Avg('reviews__score')).get(pk=profile.favorite_movie_id)

    return render(request, 'accounts/profile.html', {
        'profile_user': profile_user,
        'profile': profile,
        'reviews': reviews,
        'favorite': favorite,
        'is_owner': request.user == profile_user,
    })


@login_required
def profile_edit(request):
    # No username in the URL: you can only ever edit your own profile
    profile, _ = Profile.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        # request.FILES carries the uploaded picture
        form = ProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your profile was updated.')
            return redirect('accounts:profile', username=request.user.username)
        messages.error(request, 'Your profile was not saved. Please fix the fields marked below.')
    else:
        form = ProfileForm(instance=profile)

    return render(request, 'accounts/profile_edit.html', {'form': form})


def get_role(member):
    """The role key of a user: 'admin', 'editor', 'moderator' or 'user'."""
    if member.is_superuser:
        return 'admin'
    group_names = {group.name for group in member.groups.all()}
    for key, (_, group) in ROLES.items():
        if group and group in group_names:
            return key
    return 'user'


@admin_only
def team(request):
    """Admins see every user and can give them a role in one click."""
    query = request.GET.get('q', '').strip()
    role_filter = request.GET.get('role', '')

    members = (User.objects
               .annotate(review_count=Count('reviews'))
               .select_related('profile')
               .prefetch_related('groups')
               .order_by('-is_superuser', 'username'))
    if query:
        members = members.filter(username__icontains=query)
    if role_filter == 'admin':
        members = members.filter(is_superuser=True)
    elif role_filter in ('editor', 'moderator'):
        members = members.filter(groups__name=ROLES[role_filter][1])

    page_obj = Paginator(members, MEMBERS_PER_PAGE).get_page(request.GET.get('page'))
    for member in page_obj:
        member.role = get_role(member)

    return render(request, 'accounts/team.html', {
        'members': page_obj,
        'page_obj': page_obj,
        'page_range': page_obj.paginator.get_elided_page_range(page_obj.number, on_each_side=1, on_ends=1),
        'query': query,
        'role_filter': role_filter,
        'roles': [(key, label) for key, (label, _) in ROLES.items()],
        'filters': [('', 'Everyone'), ('admin', 'Admins'), ('editor', 'Editors'), ('moderator', 'Moderators')],
    })


@admin_only
def team_set_role(request, user_id):
    """Give a user one role: remove their old role group and add the new one."""
    # Go back to the same Team page (with its search, filter and page number)
    back = get_next_url(request) or 'accounts:team'
    if request.method != 'POST':
        return redirect(back)

    member = get_object_or_404(User, id=user_id)
    role = request.POST.get('role')

    if role not in ROLES:
        messages.error(request, 'Choose a valid role.')
    elif member.is_superuser:
        # Admins already have every permission (this also stops you changing yourself)
        messages.error(request, f'{member.username} is an admin and already has every permission.')
    else:
        label, group_name = ROLES[role]
        # transaction.atomic: removing the old role and adding the new one happen together.
        # If anything fails in the middle, both are undone, so a user never ends up half-changed.
        with transaction.atomic():
            member.groups.remove(*Group.objects.filter(name__in=ROLE_GROUPS))
            if group_name:
                member.groups.add(Group.objects.get(name=group_name))
        article = 'an' if label[0] in 'AEIOU' else 'a'
        messages.success(request, f'{member.username} is now {article} {label}.')

    return redirect(back)
