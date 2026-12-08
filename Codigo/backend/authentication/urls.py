from django.urls import path
from .views import login, login_admin, register
from .utils import password_reset

urlpatterns = [
    path('login', login, name='login'),
    path('login/admin', login_admin, name='login-admin'),
    path('register', register, name='register'),
    path('password-reset', password_reset, name='password-reset'),
]