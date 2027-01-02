from django import forms

from .models import Category, Product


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