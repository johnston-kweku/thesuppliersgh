
from django.db import transaction
from django.utils import timezone

from .models import User, Invitation
from customer.models import CustomerProfile
from vendor.models import VendorApplication


class InvalidInvitation(Exception):
    pass


@transaction.atomic
def register_customer(cleaned_data):
    user = User.objects.create_user(
        email=cleaned_data['email'],
        password=cleaned_data['password1'],
        full_name=cleaned_data['full_name'],
        phone_number=cleaned_data['phone_number'],
        role=User.Role.CUSTOMER,
    )

    CustomerProfile.objects.create(user=user)

    return user


@transaction.atomic
def register_vendor(cleaned_data):
    token = cleaned_data['invitation_token']

    try:
        invitation = Invitation.objects.select_for_update().get(
            token=token,
            role=User.Role.VENDOR,
        )
    except (Invitation.DoesNotExist, ValueError, TypeError):
        raise InvalidInvitation

    if not invitation.is_valid():
        raise InvalidInvitation

    user = User.objects.create_user(
        email=cleaned_data['email'],
        password=cleaned_data['password1'],
        full_name=cleaned_data['full_name'],
        phone_number=cleaned_data['phone_number'],
        role=User.Role.VENDOR,
    )

    VendorApplication.objects.create(
        user=user,
        business_name=cleaned_data['business_name'],
        business_description=cleaned_data['business_description'],
    )

    invitation.is_used = True
    invitation.used_by = user
    invitation.used_at = timezone.now()
    invitation.save(
        update_fields=['is_used', 'used_by', 'used_at']
    )

    return user
