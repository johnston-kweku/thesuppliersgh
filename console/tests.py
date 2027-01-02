from django.test import TestCase
from django.urls import reverse
from vendor.models import VendorApplication, VendorProfile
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


    def test_admin_can_view_vendor_application_detail(self):
        from vendor.models import VendorApplication

        vendor = User.objects.create_user(
            email='detail@example.com',
            password='TestPassword123!',
            phone_number='0200000007',
            full_name='Detail Applicant',
            role=User.Role.VENDOR,
        )

        application = VendorApplication.objects.create(
            user=vendor,
            business_name='Detail Tech Store',
            business_description='Electronics and accessories.',
        )

        self.client.force_login(self.admin)

        response = self.client.get(
            reverse(
                'console:vendor_application_detail',
                kwargs={'pk': application.pk},
            )
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Detail Tech Store')
        self.assertContains(response, 'Detail Applicant')


    def test_customer_cannot_view_vendor_application_detail(self):
        from vendor.models import VendorApplication

        vendor = User.objects.create_user(
            email='detailvendor@example.com',
            password='TestPassword123!',
            phone_number='0200000008',
            full_name='Detail Vendor',
            role=User.Role.VENDOR,
        )

        application = VendorApplication.objects.create(
            user=vendor,
            business_name='Private Store',
        )

        self.client.force_login(self.customer)

        response = self.client.get(
            reverse(
                'console:vendor_application_detail',
                kwargs={'pk': application.pk},
            )
        )

        self.assertEqual(response.status_code, 403)


    def test_nonexistent_vendor_application_returns_404(self):
        self.client.force_login(self.admin)

        response = self.client.get(
            reverse(
                'console:vendor_application_detail',
                kwargs={'pk': 99999},
            )
        )

        self.assertEqual(response.status_code, 404)


    def test_admin_can_approve_vendor_application(self):
        vendor = User.objects.create_user(
            email='approve@example.com',
            password='TestPassword123!',
            phone_number='0200000009',
            full_name='Approval Applicant',
            role=User.Role.VENDOR,
        )

        application = VendorApplication.objects.create(
            user=vendor,
            business_name='Approval Tech Store',
        )

        self.client.force_login(self.admin)

        response = self.client.post(
            reverse(
                'console:approve_application',
                kwargs={'pk': application.pk},
            )
        )

        application.refresh_from_db()

        self.assertRedirects(
            response,
            reverse(
                'console:vendor_application_detail',
                kwargs={'pk': application.pk},
            ),
        )
        self.assertEqual(
            application.status,
            VendorApplication.Status.APPROVED,
        )
        self.assertTrue(
            VendorProfile.objects.filter(
                user=vendor,
                is_active=True,
            ).exists()
        )
        self.assertEqual(application.reviewed_by, self.admin)


    def test_admin_can_reject_vendor_application(self):
        vendor = User.objects.create_user(
            email='reject@example.com',
            password='TestPassword123!',
            phone_number='0200000010',
            full_name='Rejection Applicant',
            role=User.Role.VENDOR,
        )

        application = VendorApplication.objects.create(
            user=vendor,
            business_name='Rejection Tech Store',
        )

        self.client.force_login(self.admin)

        response = self.client.post(
            reverse(
                'console:reject_application',
                kwargs={'pk': application.pk},
            ),
            {'rejection_reason': 'Insufficient business information.'},
        )

        application.refresh_from_db()

        self.assertEqual(
            application.status,
            VendorApplication.Status.REJECTED,
        )
        self.assertEqual(
            application.rejection_reason,
            'Insufficient business information.',
        )
        self.assertEqual(application.reviewed_by, self.admin)


    def test_rejection_requires_a_reason(self):
        vendor = User.objects.create_user(
            email='noreason@example.com',
            password='TestPassword123!',
            phone_number='0200000011',
            full_name='No Reason Applicant',
            role=User.Role.VENDOR,
        )

        application = VendorApplication.objects.create(
            user=vendor,
            business_name='No Reason Store',
        )

        self.client.force_login(self.admin)

        response = self.client.post(
            reverse(
                'console:reject_application',
                kwargs={'pk': application.pk},
            ),
            {'rejection_reason': '   '},
        )

        application.refresh_from_db()

        self.assertEqual(
            application.status,
            VendorApplication.Status.PENDING,
        )
        self.assertEqual(application.rejection_reason, '')


    def test_approval_rejects_get_request(self):
        vendor = User.objects.create_user(
            email='getapprove@example.com',
            password='TestPassword123!',
            phone_number='0200000012',
            full_name='GET Approval Applicant',
            role=User.Role.VENDOR,
        )

        application = VendorApplication.objects.create(
            user=vendor,
            business_name='GET Approval Store',
        )

        self.client.force_login(self.admin)

        response = self.client.get(
            reverse(
                'console:approve_application',
                kwargs={'pk': application.pk},
            )
        )

        self.assertEqual(response.status_code, 405)

        application.refresh_from_db()
        self.assertEqual(
            application.status,
            VendorApplication.Status.PENDING,
        )


    def test_rejection_rejects_get_request(self):
        vendor = User.objects.create_user(
            email='getreject@example.com',
            password='TestPassword123!',
            phone_number='0200000013',
            full_name='GET Rejection Applicant',
            role=User.Role.VENDOR,
        )

        application = VendorApplication.objects.create(
            user=vendor,
            business_name='GET Rejection Store',
        )

        self.client.force_login(self.admin)

        response = self.client.get(
            reverse(
                'console:reject_application',
                kwargs={'pk': application.pk},
            )
        )

        self.assertEqual(response.status_code, 405)

        application.refresh_from_db()
        self.assertEqual(
            application.status,
            VendorApplication.Status.PENDING,
        )

    def test_approved_application_cannot_be_rejected(self):
        vendor = User.objects.create_user(
            email='alreadyapproved@example.com',
            password='TestPassword123!',
            phone_number='0200000015',
            full_name='Approved Applicant',
            role=User.Role.VENDOR,
        )

        application = VendorApplication.objects.create(
            user=vendor,
            business_name='Approved Tech Store',
            status=VendorApplication.Status.APPROVED,
        )

        self.client.force_login(self.admin)

        response = self.client.post(
            reverse(
                'console:reject_application',
                kwargs={'pk': application.pk},
            ),
            {'rejection_reason': 'Test rejection.'},
        )

        application.refresh_from_db()

        self.assertEqual(
            application.status,
            VendorApplication.Status.APPROVED,
        )
        self.assertEqual(application.rejection_reason, '')