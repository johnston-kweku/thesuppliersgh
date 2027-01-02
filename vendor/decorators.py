
from functools import wraps

from django.core.exceptions import PermissionDenied

from accounts.decorators import role_required
from accounts.models import User

from .models import VendorApplication, VendorProfile


def approved_and_active_vendor_required(view_func):

    @wraps(view_func)
    def check_vendor_status(request, *args, **kwargs):

        has_approved_application = VendorApplication.objects.filter(
            user=request.user,
            status=VendorApplication.Status.APPROVED,
        ).exists()

        has_active_profile = VendorProfile.objects.filter(
            user=request.user,
            is_active=True,
        ).exists()

        if not has_approved_application or not has_active_profile:
            raise PermissionDenied(
                'Your vendor account is not active.'
            )

        return view_func(request, *args, **kwargs)

    return role_required(User.Role.VENDOR)(check_vendor_status)
