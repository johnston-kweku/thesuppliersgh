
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
    path(
        'vendor-applications/<int:pk>/',
        views.vendor_application_detail,
        name='vendor_application_detail',
    ),
    path(
        'vendor-applications/<int:pk>/approve/',
        views.approve_application,
        name='approve_application',
    ),
    path(
        'vendor-applications/<int:pk>/reject/',
        views.reject_application,
        name='reject_application',
    ),
]
