from django.conf import settings
from django.db import models
from django.utils import timezone


class VendorApplication(models.Model):

    class Status(models.TextChoices):
        PENDING = 'PENDING', 'Pending'
        APPROVED = 'APPROVED', 'Approved'
        REJECTED = 'REJECTED', 'Rejected'

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='vendor_application',
    )

    business_name = models.CharField(max_length=150)

    business_description = models.TextField(
        blank=True,
    )


    status = models.CharField(
        max_length=15,
        choices=Status.choices,
        default=Status.PENDING,
    )

    rejection_reason = models.TextField(
        blank=True,
    )

    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reviewed_vendor_applications',
    )

    reviewed_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    def approve(self, administrator):
        self.status = self.Status.APPROVED
        self.reviewed_by = administrator
        self.reviewed_at = timezone.now()
        self.rejection_reason = ''
        self.save()

    def reject(self, administrator, reason):
        self.status = self.Status.REJECTED
        self.reviewed_by = administrator
        self.reviewed_at = timezone.now()
        self.rejection_reason = reason
        self.save()

    def __str__(self):
        return f'{self.business_name} - {self.status}'





class VendorProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='vendor_profile',
    )
    business_name = models.CharField(max_length=150)
    business_description = models.TextField(blank=True)
    logo = models.ImageField(
        upload_to='vendor/logos/',
        blank=True,
        null=True,
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'{self.business_name} - Vendor Profile'