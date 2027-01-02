
from django.core.exceptions import PermissionDenied
from django.http import HttpResponse
from django.test import RequestFactory, TestCase

from django.urls import reverse
from accounts.models import User
from vendor.decorators import approved_and_active_vendor_required
from vendor.models import VendorApplication, VendorProfile

from vendor.services import (
    approve_vendor_application,
    reject_vendor_application,
)


@approved_and_active_vendor_required
def protected_vendor_view(request):
    return HttpResponse('Vendor access granted.')

class VendorApprovalServiceTests(TestCase):

    def setUp(self):
        self.administrator = User.objects.create_superuser(
            email='admin@example.com',
            password='TestPassword123!',
            phone_number='0200000001',
            full_name='Test Administrator',
        )

        self.vendor = User.objects.create_user(
            email='vendor@example.com',
            password='TestPassword123!',
            phone_number='0200000002',
            full_name='Test Vendor',
            role=User.Role.VENDOR,
        )

        self.application = VendorApplication.objects.create(
            user=self.vendor,
            business_name='Campus Tech Hub',
            business_description='Gadgets and electronics.',
        )

    def test_approval_creates_vendor_profile(self):
        approve_vendor_application(
            self.application,
            self.administrator,
        )

        self.assertTrue(
            VendorProfile.objects.filter(user=self.vendor).exists()
        )

    def test_approval_activates_vendor_profile(self):
        approve_vendor_application(
            self.application,
            self.administrator,
        )

        profile = VendorProfile.objects.get(user=self.vendor)

        self.assertTrue(profile.is_active)

    def test_rejection_records_reason(self):
        reason = 'Insufficient business information.'

        reject_vendor_application(
            self.application,
            self.administrator,
            reason,
        )

        self.application.refresh_from_db()

        self.assertEqual(
            self.application.status,
            VendorApplication.Status.REJECTED,
        )

        self.assertEqual(
            self.application.rejection_reason,
            reason,
        )

    def test_rejection_deactivates_existing_vendor_profile(self):
        profile = VendorProfile.objects.create(
            user=self.vendor,
            business_name='Campus Tech Hub',
            business_description='Gadgets and electronics.',
            is_active=True,
        )

        self.assertTrue(profile.is_active)

        reject_vendor_application(
            self.application,
            self.administrator,
            'Business information requires review.',
        )

        profile.refresh_from_db()

        self.assertFalse(profile.is_active)

    def test_rejected_application_can_be_approved_again(self):
        reject_vendor_application(
            self.application,
            self.administrator,
            'Initial rejection.',
        )

        approve_vendor_application(
            self.application,
            self.administrator,
        )

        self.application.refresh_from_db()

        profile = VendorProfile.objects.get(user=self.vendor)

        self.assertEqual(
            self.application.status,
            VendorApplication.Status.APPROVED,
        )

        self.assertEqual(
            self.application.rejection_reason,
            '',
        )

        self.assertTrue(profile.is_active)

    def test_repeated_approval_does_not_create_duplicate_profiles(self):
        approve_vendor_application(
            self.application,
            self.administrator,
        )

        approve_vendor_application(
            self.application,
            self.administrator,
        )

        self.assertEqual(
            VendorProfile.objects.filter(user=self.vendor).count(),
            1,
        )





class ApprovedAndActiveVendorRequiredTests(TestCase):

    def setUp(self):
        self.factory = RequestFactory()

        self.vendor = User.objects.create_user(
            email='vendor@example.com',
            password='testpassword123',
            full_name='Test Vendor',
            phone_number='0240000000',
            role=User.Role.VENDOR,
        )

        self.application = VendorApplication.objects.create(
            user=self.vendor,
            business_name='Test Business',
            business_description='A test business.',
        )

        self.profile = VendorProfile.objects.create(
            user=self.vendor,
            business_name='Test Business',
            business_description='A test business.',
        )

    def get_response(self, user):
        request = self.factory.get('/vendor/dashboard/')
        request.user = user

        return protected_vendor_view(request)

    def test_anonymous_user_is_redirected_to_login(self):
        from django.contrib.auth.models import AnonymousUser

        response = self.get_response(AnonymousUser())

        self.assertEqual(response.status_code, 302)
        self.assertEqual(
            response.url,
            '/login/',
        )

    def test_customer_cannot_access_vendor_view(self):
        customer = User.objects.create_user(
            email='customer@example.com',
            password='testpassword123',
            full_name='Test Customer',
            phone_number='0240000001',
            role=User.Role.CUSTOMER,
        )

        with self.assertRaises(PermissionDenied):
            self.get_response(customer)

    def test_pending_vendor_cannot_access_vendor_view(self):
        with self.assertRaises(PermissionDenied):
            self.get_response(self.vendor)

    def test_rejected_vendor_cannot_access_vendor_view(self):
        self.application.status = VendorApplication.Status.REJECTED
        self.application.save()

        with self.assertRaises(PermissionDenied):
            self.get_response(self.vendor)

    def test_approved_vendor_without_profile_cannot_access(self):
        self.application.status = VendorApplication.Status.APPROVED
        self.application.save()

        self.profile.delete()

        with self.assertRaises(PermissionDenied):
            self.get_response(self.vendor)

    def test_approved_but_inactive_vendor_cannot_access(self):
        self.application.status = VendorApplication.Status.APPROVED
        self.application.save()

        self.profile.is_active = False
        self.profile.save()

        with self.assertRaises(PermissionDenied):
            self.get_response(self.vendor)

    def test_approved_and_active_vendor_can_access(self):
        self.application.status = VendorApplication.Status.APPROVED
        self.application.save()

        self.profile.is_active = True
        self.profile.save()

        response = self.get_response(self.vendor)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.content,
            b'Vendor access granted.',
        )







class VendorDashboardAccessTests(TestCase):

    def setUp(self):
        self.vendor = User.objects.create_user(
            email='vendor@example.com',
            password='testpassword123',
            full_name='Test Vendor',
            phone_number='0240000000',
            role=User.Role.VENDOR,
        )

        self.application = VendorApplication.objects.create(
            user=self.vendor,
            business_name='Test Business',
        )

        self.profile = VendorProfile.objects.create(
            user=self.vendor,
            business_name='Test Business',
        )

        self.url = reverse('vendor:dashboard')

    def test_anonymous_user_is_redirected_to_login(self):
        response = self.client.get(self.url)

        self.assertRedirects(
            response,
            reverse('accounts:login'),
            fetch_redirect_response=False,
        )

    def test_pending_vendor_is_denied(self):
        self.client.force_login(self.vendor)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 403)

    def test_approved_and_active_vendor_can_access(self):
        self.application.status = VendorApplication.Status.APPROVED
        self.application.save()

        self.client.force_login(self.vendor)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'vendor/dashboard.html')
