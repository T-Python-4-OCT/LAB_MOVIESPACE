
from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    path('profile/edit/', views.edit_profile, name='edit_profile'),
    path('profile/<str:username>/', views.profile_view, name='profile'),

    path('favorites/<int:movie_id>/', views.toggle_favorite, name='toggle_favorite'),
    path('reviews/<int:review_id>/delete/',views.delete_review,name='delete_review'),
]
