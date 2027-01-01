
from django.contrib.auth import authenticate, login as auth_login
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.utils.http import url_has_allowed_host_and_scheme
from django.core.exceptions import ValidationError

from .models import User, Invitation
from .forms import (
    CustomerRegistrationForm,
    VendorRegistrationForm,
    LoginForm,
)
from .services import (
    register_customer,
    register_vendor,
    InvalidInvitation,
)


def home(request):
    return render(request, 'accounts/index.html')

def registration_view(request):
    if request.user.is_authenticated:
        return redirect('accounts:home')

    token = (
        request.POST.get('invitation_token')
        if request.method == 'POST'
        else request.GET.get('token', '')
    )

    invitation = None

    if token:
        try:
            invitation = Invitation.objects.get(
                token=token,
                role=User.Role.VENDOR,
            )
        except (
            Invitation.DoesNotExist,
            ValidationError,
            ValueError,
            TypeError,
        ):
            return redirect('accounts:invalid_invite')

        if not invitation.is_valid():
            return redirect('accounts:invalid_invite')

    is_vendor_registration = invitation is not None

    if is_vendor_registration:
        form_class = VendorRegistrationForm
        template_name = 'registration/vendor_sign_up.html'
    else:
        form_class = CustomerRegistrationForm
        template_name = 'registration/customer_sign_up.html'

    if request.method == 'POST':
        form = form_class(request.POST)

        if form.is_valid():
            try:
                if is_vendor_registration:
                    user = register_vendor(form.cleaned_data)
                else:
                    user = register_customer(form.cleaned_data)

            except InvalidInvitation:
                return redirect('accounts:invalid_invite')

            auth_login(request, user)
            return redirect('accounts:home')

    else:
        initial = (
            {'invitation_token': token}
            if is_vendor_registration
            else None
        )
        form = form_class(initial=initial)

    return render(request, template_name, {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('accounts:home')

    form = LoginForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        user = authenticate(
            request,
            email=form.cleaned_data['email'],
            password=form.cleaned_data['password'],
        )

        if user is not None:
            auth_login(request, user)

            next_url = request.POST.get('next') or request.GET.get('next')

            if next_url and url_has_allowed_host_and_scheme(
                next_url,
                allowed_hosts={request.get_host()},
                require_https=request.is_secure(),
            ):
                return redirect(next_url)

            return redirect('accounts:home')

        form.add_error(None, 'Invalid email or password.')

    return render(
        request,
        'accounts/login.html',
        {
            'form': form,
            'next': request.GET.get('next', ''),
        },
    )


def invalid_invite(request):
    return render(request, 'errors/invalid_invite.html')
