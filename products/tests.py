
from django.db import IntegrityError, transaction
from django.test import TestCase

from accounts.models import User
from vendor.models import VendorProfile

from .models import Catalogue, Product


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

    def create_product(self, **kwargs):
        defaults = {
            'catalogue': self.catalogue,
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
