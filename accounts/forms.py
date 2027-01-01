
from django import forms
from django.contrib.auth.password_validation import validate_password

from .models import User


class BaseRegistrationForm(forms.Form):
    full_name = forms.CharField(max_length=100)
    phone_number = forms.CharField(max_length=15)
    email = forms.EmailField()
    password1 = forms.CharField(
        widget=forms.PasswordInput,
        label='Password',
    )
    password2 = forms.CharField(
        widget=forms.PasswordInput,
        label='Confirm password',
    )

    def clean_email(self):
        email = User.objects.normalize_email(
            self.cleaned_data['email']
        )

        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                'An account with this email already exists.'
            )

        return email

    def clean_phone_number(self):
        phone_number = self.cleaned_data['phone_number'].strip()

        if User.objects.filter(phone_number=phone_number).exists():
            raise forms.ValidationError(
                'An account with this phone number already exists.'
            )

        return phone_number

    def clean(self):
        cleaned_data = super().clean()

        password1 = cleaned_data.get('password1')
        password2 = cleaned_data.get('password2')

        if password1 and password2 and password1 != password2:
            self.add_error('password2', 'Passwords do not match.')

        if password1:
            try:
                validate_password(password1)
            except forms.ValidationError as error:
                self.add_error('password1', error)

        return cleaned_data


class CustomerRegistrationForm(BaseRegistrationForm):
    pass


class VendorRegistrationForm(BaseRegistrationForm):
    invitation_token = forms.UUIDField(
        widget=forms.HiddenInput()
    )

    business_name = forms.CharField(max_length=150)
    business_description = forms.CharField(
        required=False,
        widget=forms.Textarea,
    )


class LoginForm(forms.Form):
    email = forms.EmailField()
    password = forms.CharField(
        widget=forms.PasswordInput,
    )
