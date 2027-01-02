from django.urls import path

from . import views

app_name = 'console'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path(
        'vendor-applications/',
        views.vendor_applications,
        name='vendor_applications',
    ),
]