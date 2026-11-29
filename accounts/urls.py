from django.urls import path

from .views import (
    UserListView,
    UserLoginView,
    UserRegistrationView,
    UserTokenRefreshView,
)


urlpatterns = [
    path("register/", UserRegistrationView.as_view(), name="user-register"),
    path("login/", UserLoginView.as_view(), name="user-login"),
    path("token/refresh/", UserTokenRefreshView.as_view(), name="token-refresh"),
    path("users/", UserListView.as_view(), name="user-list"),
]