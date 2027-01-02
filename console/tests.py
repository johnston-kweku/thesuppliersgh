from django.test import TestCase
from django.urls import reverse

from accounts.models import User


class ConsoleAccessTests(TestCase):

    def setUp(self):
        self.url = reverse('console:dashboard')

        self.customer = User.objects.create_user(
            email='customer@example.com',
            password='TestPassword123!',
            phone_number='0200000001',
            full_name='Test Customer',
        )

        self.vendor = User.objects.create_user(
            email='vendor@example.com',
            password='TestPassword123!',
            phone_number='0200000002',
            full_name='Test Vendor',
            role=User.Role.VENDOR,
        )

        self.admin = User.objects.create_superuser(
            email='admin@example.com',
            password='TestPassword123!',
            phone_number='0200000003',
            full_name='Test Administrator',
        )

    def test_anonymous_user_is_redirected_to_login(self):
        response = self.client.get(self.url)

        self.assertRedirects(
            response,
            reverse('accounts:login'),
        )

    def test_customer_cannot_access_console(self):
        self.client.force_login(self.customer)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 403)

    def test_vendor_cannot_access_console(self):
        self.client.force_login(self.vendor)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 403)

    def test_admin_can_access_console(self):
        self.client.force_login(self.admin)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)

    def test_admin_can_view_pending_vendor_applications(self):
        from vendor.models import VendorApplication

        vendor = User.objects.create_user(
            email='applicant@example.com',
            password='TestPassword123!',
            phone_number='0200000004',
            full_name='Test Applicant',
            role=User.Role.VENDOR,
        )

        VendorApplication.objects.create(
            user=vendor,
            business_name='Campus Tech Hub',
            business_description='Gadgets and electronics.',
        )

        self.client.force_login(self.admin)

        response = self.client.get(
            reverse('console:vendor_applications')
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Campus Tech Hub')
        self.assertContains(response, 'Test Applicant')


    def test_customer_cannot_view_vendor_applications(self):
        self.client.force_login(self.customer)

        response = self.client.get(
            reverse('console:vendor_applications')
        )

        self.assertEqual(response.status_code, 403)


    def test_only_pending_applications_are_displayed(self):
        from vendor.models import VendorApplication

        pending_vendor = User.objects.create_user(
            email='pending@example.com',
            password='TestPassword123!',
            phone_number='0200000005',
            full_name='Pending Applicant',
            role=User.Role.VENDOR,
        )

        approved_vendor = User.objects.create_user(
            email='approved@example.com',
            password='TestPassword123!',
            phone_number='0200000006',
            full_name='Approved Applicant',
            role=User.Role.VENDOR,
        )

        VendorApplication.objects.create(
            user=pending_vendor,
            business_name='Pending Store',
        )

        VendorApplication.objects.create(
            user=approved_vendor,
            business_name='Approved Store',
            status=VendorApplication.Status.APPROVED,
        )

        self.client.force_login(self.admin)

        response = self.client.get(
            reverse('console:vendor_applications')
        )

        self.assertContains(response, 'Pending Store')
        self.assertNotContains(response, 'Approved Store')