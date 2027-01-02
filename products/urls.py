
from django.urls import path

from . import views

app_name = 'products'

urlpatterns = [
    path('manage/', views.product_list, name='product_list'),
    path('manage/create/', views.product_create, name='product_create'),
    path(
        'manage/<int:pk>/edit/',
        views.product_update,
        name='product_update',
    ),
    path(
        'manage/<int:pk>/delete/',
        views.product_delete,
        name='product_delete',
    ),
]
