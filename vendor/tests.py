from django.test import TestCase

from accounts.models import User
from vendor.models import VendorApplication, VendorProfile
from vendor.services import (
    approve_vendor_application,
    reject_vendor_application,
)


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