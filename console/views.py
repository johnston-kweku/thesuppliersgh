
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.shortcuts import render, get_object_or_404, redirect
from django.views.decorators.http import require_POST

from accounts.decorators import role_required
from accounts.models import User
from vendor.models import VendorApplication
from vendor.services import (
    approve_vendor_application,
    reject_vendor_application,
)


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


@role_required(User.Role.ADMIN)
def vendor_application_detail(request, pk):
    application = get_object_or_404(
        VendorApplication.objects.select_related(
            'user',
            'reviewed_by',
        ),
        pk=pk,
    )

    context = {
        'application': application,
    }

    return render(
        request,
        'console/vendor_application_detail.html',
        context,
    )


@role_required(User.Role.ADMIN)
@require_POST
def approve_application(request, pk):
    application = get_object_or_404(
        VendorApplication,
        pk=pk,
    )

    try:
        approve_vendor_application(
            application,
            request.user,
        )
    except ValidationError as error:
        messages.error(request, error.messages[0])
    else:
        messages.success(
            request,
            'Vendor application approved successfully.',
        )

    return redirect(
        'console:vendor_application_detail',
        pk=application.pk,
    )


@role_required(User.Role.ADMIN)
@require_POST
def reject_application(request, pk):
    application = get_object_or_404(
        VendorApplication,
        pk=pk,
    )

    reason = request.POST.get('rejection_reason', '')

    try:
        reject_vendor_application(
            application,
            request.user,
            reason,
        )
    except ValidationError as error:
        messages.error(request, error.messages[0])
    else:
        messages.success(
            request,
            'Vendor application rejected successfully.',
        )

    return redirect(
        'console:vendor_application_detail',
        pk=application.pk,
    )
