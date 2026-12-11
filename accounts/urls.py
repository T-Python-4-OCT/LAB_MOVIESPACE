from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    path('signup/', views.signup_view, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('team/', views.team, name='team'),
    path('team/<int:user_id>/role/', views.team_set_role, name='team_set_role'),
    # "edit" comes before <username>, so /profile/edit/ is not read as a user called "edit"
    path('profile/edit/', views.profile_edit, name='profile_edit'),
    path('profile/<str:username>/', views.profile_view, name='profile'),
]
