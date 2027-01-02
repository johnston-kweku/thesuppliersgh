from django.shortcuts import render

from accounts.decorators import role_required
from accounts.models import User
from vendor.models import VendorApplication


@role_required(User.Role.ADMIN)
def dashboard(request):
    return render(request, 'console/dashboard.html')


@role_required(User.Role.ADMIN)
def vendor_applications(request):
    applications = VendorApplication.objects.filter(
        status=VendorApplication.Status.PENDING
    ).select_related('user').order_by('-created_at')

    context = {
        'applications': applications,
    }

    return render(
        request,
        'console/vendor_applications.html',
        context,
    )