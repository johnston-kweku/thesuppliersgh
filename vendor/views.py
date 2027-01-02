from django.shortcuts import render
from .decorators import approved_and_active_vendor_required


@approved_and_active_vendor_required
def dashboard(request):
    return render(request, 'vendor/dashboard.html')
