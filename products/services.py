from .models import Catalogue
from django.db.models import F, Q, Window
from django.db.models.functions import RowNumber
from vendor.models import VendorApplication
from .models import Product


def get_vendor_catalogue(vendor_profile):
    catalogue, _ = Catalogue.objects.select_related(
        'vendor'
    ).get_or_create(
        vendor=vendor_profile,
    )

    return catalogue


def get_public_products(filters=None):
    filters = filters or {}

    products = Product.objects.filter(
        is_available=True,
        stock_quantity__gt=0,
        catalogue__vendor__is_active=True,
        catalogue__vendor__user__vendor_application__status=(
            VendorApplication.Status.APPROVED
        ),
        category__is_active=True,
    ).select_related(
        'category',
        'catalogue__vendor',
    )

    search = filters.get('search')
    category = filters.get('category')
    vendor = filters.get('vendor')
    min_price = filters.get('min_price')
    max_price = filters.get('max_price')

    if search:
        products = products.filter(
            Q(name__icontains=search) |
            Q(description__icontains=search)
        )

    if category:
        products = products.filter(category=category)

    if vendor:
        products = products.filter(catalogue__vendor=vendor)

    if min_price is not None:
        products = products.filter(price__gte=min_price)

    if max_price is not None:
        products = products.filter(price__lte=max_price)

    products = products.annotate(
        vendor_position=Window(
            expression=RowNumber(),
            partition_by=[F('catalogue__vendor_id')],
            order_by=[
                F('created_at').desc(),
                F('pk').desc(),
            ],
        )
    ).order_by(
        'vendor_position',
        '-created_at',
        '-pk',
    )

    return products