from django.urls import path
from .views import (
    RegisterView, LoginView, RefreshView, LogoutView,
    UserMeView, ChangePasswordView, UserDetailView
)

urlpatterns = [
    path('auth/register', RegisterView.as_view(), name='register'),
    path('auth/login', LoginView.as_view(), name='login'),
    path('auth/refresh', RefreshView.as_view(), name='refresh'),
    path('auth/logout', LogoutView.as_view(), name='logout'),
    
    path('users/me', UserMeView.as_view(), name='user-me'),
    path('users/me/change-password', ChangePasswordView.as_view(), name='change-password'),
    path('users/<int:id>', UserDetailView.as_view(), name='user-detail'),
]
