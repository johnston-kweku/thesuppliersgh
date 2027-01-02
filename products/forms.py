from django import forms
from .models import Category, Product
from vendor.models import VendorProfile, VendorApplication


class ProductCreateForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = [
            'name',
            'description',
            'category',
            'price',
            'image',
            'stock_quantity',
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        active_categories = Category.objects.filter(is_active=True)

        if self.instance and self.instance.pk:
            current_category = self.instance.category
            active_categories = (
                active_categories |
                Category.objects.filter(pk=current_category.pk)
            )

        self.fields['category'].queryset = active_categories.distinct()



class ProductUpdateForm(ProductCreateForm):
    class Meta(ProductCreateForm.Meta):
        fields = ProductCreateForm.Meta.fields + [
            'is_available',
        ]



class ProductFilterForm(forms.Form):
    search = forms.CharField(
        required=False,
        max_length=200,
    )

    category = forms.ModelChoiceField(
        queryset=Category.objects.filter(is_active=True),
        required=False,
    )

    vendor = forms.ModelChoiceField(
        queryset=VendorProfile.objects.filter(
            is_active=True,
            user__vendor_application__status=VendorApplication.Status.APPROVED,
        ),
        required=False,
    )

    min_price = forms.DecimalField(
        required=False,
        min_value=0,
        max_digits=10,
        decimal_places=2,
    )

    max_price = forms.DecimalField(
        required=False,
        min_value=0,
        max_digits=10,
        decimal_places=2,
    )

    def clean(self):
        cleaned_data = super().clean()

        min_price = cleaned_data.get('min_price')
        max_price = cleaned_data.get('max_price')

        if (
            min_price is not None
            and max_price is not None
            and min_price > max_price
        ):
            raise forms.ValidationError(
                'Minimum price cannot exceed maximum price.'
            )

        return cleaned_data