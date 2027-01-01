from django.contrib import admin

from .models import VendorApplication, VendorProfile


@admin.register(VendorApplication)
class VendorApplicationAdmin(admin.ModelAdmin):
    list_display = (
        'business_name',
        'applicant',
        'status',
        'reviewed_by',
        'created_at',
    )

    list_filter = (
        'status',
        'created_at',
    )

    search_fields = (
        'business_name',
        'user__full_name',
        'user__email',
        'user__phone_number',
    )

    readonly_fields = (
        'user',
        'business_name',
        'business_description',
        'status',
        'rejection_reason',
        'reviewed_by',
        'reviewed_at',
        'created_at',
        'updated_at',
    )

    @admin.display(description='Applicant')
    def applicant(self, obj):
        return obj.user.full_name


@admin.register(VendorProfile)
class VendorProfileAdmin(admin.ModelAdmin):
    list_display = (
        'business_name',
        'user',
        'is_active',
        'created_at',
    )

    list_filter = (
        'is_active',
        'created_at',
    )

    search_fields = (
        'business_name',
        'user__full_name',
        'user__email',
    )

    readonly_fields = (
        'user',
        'created_at',
        'updated_at',
    )
