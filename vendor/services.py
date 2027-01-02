
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from .models import VendorApplication, VendorProfile


@transaction.atomic
def approve_vendor_application(application, administrator):
    application = VendorApplication.objects.select_for_update().get(
        pk=application.pk
    )

    if application.status == VendorApplication.Status.APPROVED:
        return application

    profile, created = VendorProfile.objects.get_or_create(
        user=application.user,
        defaults={
            'business_name': application.business_name,
            'business_description': application.business_description,
        },
    )

    if not created:
        profile.business_name = application.business_name
        profile.business_description = application.business_description
        profile.is_active = True
        profile.save(
            update_fields=[
                'business_name',
                'business_description',
                'is_active',
                'updated_at',
            ]
        )

    application.status = VendorApplication.Status.APPROVED
    application.reviewed_by = administrator
    application.reviewed_at = timezone.now()
    application.rejection_reason = ''
    application.save(
        update_fields=[
            'status',
            'reviewed_by',
            'reviewed_at',
            'rejection_reason',
            'updated_at',
        ]
    )

    return application


@transaction.atomic
def reject_vendor_application(application, administrator, reason):
    application = VendorApplication.objects.select_for_update().get(
        pk=application.pk
    )

    if application.status != VendorApplication.Status.PENDING:
        raise ValidationError(
            'Only pending applications can be rejected.'
        )

    if not reason or not reason.strip():
        raise ValidationError('A rejection reason is required.')
    

    application.status = VendorApplication.Status.REJECTED
    application.reviewed_by = administrator
    application.reviewed_at = timezone.now()
    application.rejection_reason = reason.strip()
    application.save(
        update_fields=[
            'status',
            'reviewed_by',
            'reviewed_at',
            'rejection_reason',
            'updated_at',
        ]
    )

    VendorProfile.objects.filter(
        user=application.user
    ).update(is_active=False)

    return application
