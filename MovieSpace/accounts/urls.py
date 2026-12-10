from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    path('signin/', views.signin, name='signin'),
    path('signup/', views.signup, name='signup'),
    path('signout/', views.signout, name='signout'),
    path('profile/', views.profile, name='profile'),
    path('profile/update/', views.update_profile, name='update_profile'),
    path('profile/<int:user_id>/', views.public_profile, name='public_profile'),
    path('bookmark/<int:movie_id>/', views.add_bookmark, name='add_bookmark'),
]