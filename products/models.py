
from django.db import models


class Catalogue(models.Model):
    vendor = models.OneToOneField(
        'vendor.VendorProfile',
        on_delete=models.CASCADE,
        related_name='catalogue',
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'{self.vendor.business_name} Catalogue'


class Product(models.Model):
    catalogue = models.ForeignKey(
        Catalogue,
        on_delete=models.CASCADE,
        related_name='products',
    )

    name = models.CharField(max_length=200)

    description = models.TextField(blank=True)

    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
    )

    image = models.ImageField(
        upload_to='products/',
    )

    stock_quantity = models.PositiveIntegerField(default=0)

    is_available = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        if self.stock_quantity == 0:
            self.is_available = False

        super().save(*args, **kwargs)

    def __str__(self):
        return self.name
