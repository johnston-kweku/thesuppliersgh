
from django.contrib import admin

from .models import CustomerProfile


@admin.register(CustomerProfile)
class CustomerProfileAdmin(admin.ModelAdmin):
    list_display = (
        'user',
        'hall',
        'created_at',
        'updated_at',
    )

    search_fields = (
        'user__full_name',
        'user__email',
        'hall',
    )

    list_filter = (
        'hall',
        'created_at',
    )

    readonly_fields = (
        'created_at',
        'updated_at',
    )
