from .models import Catalogue


def get_vendor_catalogue(vendor_profile):
    catalogue, _ = Catalogue.objects.select_related(
        'vendor'
    ).get_or_create(
        vendor=vendor_profile,
    )

    return catalogue