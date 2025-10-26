from django.urls import path
from rest_framework.routers import DefaultRouter
from users import views

router = DefaultRouter()

urlpatterns = [
    path('register/', views.UserRegistrationView.as_view(), name='user-register'),
    path('login/', views.UserLoginView.as_view(), name='user-login'),
    path('logout/', views.UserLogoutView.as_view(), name='user-logout'),
    path('profile/', views.UserProfileView.as_view(), name='user-profile'),
    path('me/', views.UserDetailView.as_view(), name='user-detail'),
    path('public-key/', views.get_user_public_key, name='user-public-key'),
]
