
from django.urls import path
from django.contrib.auth.views import LogoutView

from . import views

app_name = 'accounts'

urlpatterns = [
    path('', views.home, name='home'),
    path('invalid-invite/', views.invalid_invite, name='invalid_invite'),
    path('register/', views.registration_view, name='registration'),
    path('login/', views.login_view, name='login'),
    path(
        'logout/',
        LogoutView.as_view(next_page='accounts:home'),
        name='logout',
    ),
]
