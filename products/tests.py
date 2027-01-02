from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from io import BytesIO
from PIL import Image
import tempfile
from accounts.models import User
from .services import get_vendor_catalogue
from vendor.models import VendorProfile, VendorApplication
from .models import Catalogue, Category, Product


class CatalogueModelTests(TestCase):

    def setUp(self):
        self.vendor_user = User.objects.create_user(
            email='vendor@example.com',
            password='testpassword123',
            full_name='Test Vendor',
            phone_number='0240000000',
            role=User.Role.VENDOR,
        )

        self.vendor_profile = VendorProfile.objects.create(
            user=self.vendor_user,
            business_name='Test Business',
        )

    def test_vendor_can_have_one_catalogue(self):
        catalogue = Catalogue.objects.create(
            vendor=self.vendor_profile,
        )

        self.assertEqual(
            catalogue.vendor,
            self.vendor_profile,
        )

    def test_vendor_cannot_have_multiple_catalogues(self):
        Catalogue.objects.create(
            vendor=self.vendor_profile,
        )

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Catalogue.objects.create(
                    vendor=self.vendor_profile,
                )


class ProductModelTests(TestCase):

    def setUp(self):
        self.vendor_user = User.objects.create_user(
            email='vendor@example.com',
            password='testpassword123',
            full_name='Test Vendor',
            phone_number='0240000000',
            role=User.Role.VENDOR,
        )

        self.vendor_profile = VendorProfile.objects.create(
            user=self.vendor_user,
            business_name='Test Business',
        )

        self.catalogue = Catalogue.objects.create(
            vendor=self.vendor_profile,
        )

        self.category = Category.objects.create(
            name='Audio & Earphones',
            slug='audio-earphones',
        )

    def create_product(self, **kwargs):
        defaults = {
            'catalogue': self.catalogue,
            'category': self.category,
            'name': 'Wireless Earpiece',
            'description': 'Bluetooth wireless earpiece.',
            'price': '150.00',
            'image': 'products/earpiece.jpg',
            'stock_quantity': 10,
        }

        defaults.update(kwargs)

        return Product.objects.create(**defaults)

    def test_catalogue_can_have_multiple_products(self):
        self.create_product(name='Earpiece')
        self.create_product(name='Phone Stand')

        self.assertEqual(
            self.catalogue.products.count(),
            2,
        )

    def test_product_belongs_to_its_catalogue(self):
        product = self.create_product()

        self.assertEqual(
            product.catalogue,
            self.catalogue,
        )

    def test_product_with_zero_stock_is_unavailable(self):
        product = self.create_product(stock_quantity=0)

        self.assertFalse(product.is_available)

    def test_reducing_stock_to_zero_makes_product_unavailable(self):
        product = self.create_product(stock_quantity=5)

        product.stock_quantity = 0
        product.save()

        self.assertFalse(product.is_available)

    def test_restocking_does_not_automatically_enable_product(self):
        product = self.create_product(stock_quantity=0)

        product.stock_quantity = 10
        product.save()

        self.assertFalse(product.is_available)

    def test_vendor_can_enable_restocked_product(self):
        product = self.create_product(stock_quantity=0)

        product.stock_quantity = 10
        product.is_available = True
        product.save()

        self.assertTrue(product.is_available)







class CatalogueServiceTests(TestCase):

    def setUp(self):
        self.vendor_user = User.objects.create_user(
            email='catalogue@example.com',
            password='testpassword123',
            full_name='Catalogue Vendor',
            phone_number='0240000001',
            role=User.Role.VENDOR,
        )

        self.vendor_profile = VendorProfile.objects.create(
            user=self.vendor_user,
            business_name='Catalogue Business',
        )

    def test_service_creates_catalogue_if_one_does_not_exist(self):
        catalogue = get_vendor_catalogue(self.vendor_profile)

        self.assertEqual(catalogue.vendor, self.vendor_profile)
        self.assertTrue(
            Catalogue.objects.filter(vendor=self.vendor_profile).exists()
        )

    def test_service_reuses_existing_catalogue(self):
        existing_catalogue = Catalogue.objects.create(
            vendor=self.vendor_profile,
        )

        catalogue = get_vendor_catalogue(self.vendor_profile)

        self.assertEqual(catalogue.pk, existing_catalogue.pk)
        self.assertEqual(
            Catalogue.objects.filter(vendor=self.vendor_profile).count(),
            1,
        )





class ProductCreateViewTests(TestCase):

    def setUp(self):
        self.vendor_user = User.objects.create_user(
            email='creator@example.com',
            password='testpassword123',
            full_name='Product Creator',
            phone_number='0240000002',
            role=User.Role.VENDOR,
        )

        self.vendor_profile = VendorProfile.objects.create(
            user=self.vendor_user,
            business_name='Creator Business',
        )

        self.category = Category.objects.create(
            name='Audio & Earphones',
            slug='audio-earphones',
        )

        self.application = VendorApplication.objects.create(
            user=self.vendor_user,
            business_name='Creator Business',
            status=VendorApplication.Status.APPROVED,
        )

        self.client.force_login(self.vendor_user)

    def test_approved_vendor_can_open_product_creation_page(self):
        response = self.client.get(
            reverse('products:product_create')
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'products/product_form.html')

    def test_product_is_created_under_vendor_catalogue(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            with override_settings(MEDIA_ROOT=temp_dir):
                image_file = BytesIO()

                Image.new('RGB', (100, 100), color='red').save(
                    image_file,
                    format='JPEG',
                )

                image = SimpleUploadedFile(
                    'earpiece.jpg',
                    image_file.getvalue(),
                    content_type='image/jpeg',
                )

                response = self.client.post(
                    reverse('products:product_create'),
                    {
                        'name': 'Wireless Earpiece',
                        'description': 'Bluetooth earpiece',
                        'price': '150.00',
                        'image': image,
                        'stock_quantity': 10,
                        'category': self.category.pk,
                    },
                )

                self.assertRedirects(
                    response,
                    reverse('products:product_list'),
                )

                product = Product.objects.get(
                    name='Wireless Earpiece'
                )

                self.assertEqual(
                    product.catalogue.vendor,
                    self.vendor_profile,
                )

    def test_customer_cannot_create_products(self):
        customer = User.objects.create_user(
            email='customer@example.com',
            password='testpassword123',
            full_name='Test Customer',
            phone_number='0240000003',
            role=User.Role.CUSTOMER,
        )

        self.client.force_login(customer)

        response = self.client.get(
            reverse('products:product_create')
        )

        self.assertEqual(response.status_code, 403)

    def test_pending_vendor_cannot_create_products(self):
        self.application.status = VendorApplication.Status.PENDING
        self.application.save()

        response = self.client.get(
            reverse('products:product_create')
        )

        self.assertEqual(response.status_code, 403)




class ProductUpdateViewTests(TestCase):

    def setUp(self):
        self.vendor_user = User.objects.create_user(
            email='editor@example.com',
            password='testpassword123',
            full_name='Product Editor',
            phone_number='0240000004',
            role=User.Role.VENDOR,
        )

        self.vendor_profile = VendorProfile.objects.create(
            user=self.vendor_user,
            business_name='Editor Business',
        )

        VendorApplication.objects.create(
            user=self.vendor_user,
            business_name='Editor Business',
            status=VendorApplication.Status.APPROVED,
        )

        self.catalogue = Catalogue.objects.create(
            vendor=self.vendor_profile,
        )

        self.category = Category.objects.create(
            name='Audio & Earphones',
            slug='audio-earphones',
        )

        self.product = Product.objects.create(
            catalogue=self.catalogue,
            name='Wireless Earpiece',
            description='Original description',
            price='150.00',
            image='products/earpiece.jpg',
            stock_quantity=10,
            category=self.category,
        )

        self.client.force_login(self.vendor_user)

        self.url = reverse(
            'products:product_update',
            kwargs={'pk': self.product.pk},
        )

    def test_vendor_can_open_own_product_edit_page(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response,
            'products/product_form.html',
        )

    def test_vendor_can_update_own_product(self):
        response = self.client.post(
            self.url,
            {
                'name': 'Updated Earpiece',
                'description': 'Updated description',
                'price': '180.00',
                'image': 'products/earpiece.jpg',
                'stock_quantity': 15,
                'is_available': True,
                'category': self.category.pk,
            },
        )

        self.product.refresh_from_db()

        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.product.name, 'Updated Earpiece')
        self.assertEqual(self.product.price, 180)
        self.assertEqual(self.product.stock_quantity, 15)

    def test_vendor_cannot_edit_another_vendors_product(self):
        other_user = User.objects.create_user(
            email='other@example.com',
            password='testpassword123',
            full_name='Other Vendor',
            phone_number='0240000005',
            role=User.Role.VENDOR,
        )

        other_profile = VendorProfile.objects.create(
            user=other_user,
            business_name='Other Business',
        )

        other_catalogue = Catalogue.objects.create(
            vendor=other_profile,
        )

        other_product = Product.objects.create(
            catalogue=other_catalogue,
            name='Other Product',
            price='200.00',
            image='products/other.jpg',
            stock_quantity=5,
            category=self.category,
        )

        response = self.client.get(
            reverse(
                'products:product_update',
                kwargs={'pk': other_product.pk},
            )
        )

        self.assertEqual(response.status_code, 404)

    def test_reducing_stock_to_zero_disables_product(self):
        response = self.client.post(
            self.url,
            {
                'name': self.product.name,
                'description': self.product.description,
                'price': '150.00',
                'image': 'products/earpiece.jpg',
                'stock_quantity': 0,
                'is_available': True,
                'category': self.category.pk,
            },
        )

        self.product.refresh_from_db()

        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.product.stock_quantity, 0)
        self.assertFalse(self.product.is_available)

    def test_restocking_does_not_automatically_enable_product(self):
        self.product.stock_quantity = 0
        self.product.is_available = False
        self.product.save()

        response = self.client.post(
            self.url,
            {
                'name': self.product.name,
                'description': self.product.description,
                'price': '150.00',
                'image': 'products/earpiece.jpg',
                'stock_quantity': 10,
                'is_available': False,
                'category': self.category.pk,
            },
        )

        self.product.refresh_from_db()

        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.product.stock_quantity, 10)
        self.assertFalse(self.product.is_available)

    def test_vendor_can_reactivate_restocked_product(self):
        self.product.stock_quantity = 0
        self.product.is_available = False
        self.product.save()

        response = self.client.post(
            self.url,
            {
                'name': self.product.name,
                'description': self.product.description,
                'price': '150.00',
                'image': 'products/earpiece.jpg',
                'stock_quantity': 10,
                'is_available': True,
                'category': self.category.pk,
            },
        )

        self.product.refresh_from_db()

        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.product.stock_quantity, 10)
        self.assertTrue(self.product.is_available)





class ProductDeleteViewTests(TestCase):

    def setUp(self):
        self.vendor_user = User.objects.create_user(
            email='delete@example.com',
            password='testpassword123',
            full_name='Delete Vendor',
            phone_number='0240000006',
            role=User.Role.VENDOR,
        )

        self.vendor_profile = VendorProfile.objects.create(
            user=self.vendor_user,
            business_name='Delete Business',
        )

        VendorApplication.objects.create(
            user=self.vendor_user,
            business_name='Delete Business',
            status=VendorApplication.Status.APPROVED,
        )

        self.catalogue = Catalogue.objects.create(
            vendor=self.vendor_profile,
        )

        self.category = Category.objects.create(
            name='Audio & Earphones',
            slug='audio-earphones',
        )

        self.product = Product.objects.create(
            catalogue=self.catalogue,
            category=self.category,
            name='Product to Delete',
            price='100.00',
            image='products/delete.jpg',
            stock_quantity=5,
        )

        self.client.force_login(self.vendor_user)

        self.url = reverse(
            'products:product_delete',
            kwargs={'pk': self.product.pk},
        )

    def test_vendor_can_delete_own_product(self):
        response = self.client.post(self.url)

        self.assertEqual(response.status_code, 302)
        self.assertFalse(
            Product.objects.filter(pk=self.product.pk).exists()
        )

    def test_vendor_cannot_delete_another_vendors_product(self):
        other_user = User.objects.create_user(
            email='otherdelete@example.com',
            password='testpassword123',
            full_name='Other Vendor',
            phone_number='0240000007',
            role=User.Role.VENDOR,
        )

        other_profile = VendorProfile.objects.create(
            user=other_user,
            business_name='Other Business',
        )

        other_catalogue = Catalogue.objects.create(
            vendor=other_profile,
        )

        other_product = Product.objects.create(
            catalogue=other_catalogue,
            name='Protected Product',
            price='200.00',
            image='products/protected.jpg',
            stock_quantity=5,
            category=self.category,
        )

        response = self.client.post(
            reverse(
                'products:product_delete',
                kwargs={'pk': other_product.pk},
            )
        )

        self.assertEqual(response.status_code, 404)
        self.assertTrue(
            Product.objects.filter(pk=other_product.pk).exists()
        )

    def test_get_request_does_not_delete_product(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 405)
        self.assertTrue(
            Product.objects.filter(pk=self.product.pk).exists()
        )
