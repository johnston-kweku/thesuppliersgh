from django.contrib import admin

from .models import Catalogue, Category, Product


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('name', 'description')
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ('created_at',)


@admin.register(Catalogue)
class CatalogueAdmin(admin.ModelAdmin):
    list_display = ('id', 'vendor', 'created_at', 'updated_at')
    search_fields = ('vendor__business_name', 'vendor__user__email')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        'name',
        'catalogue',
        'category',
        'price',
        'stock_quantity',
        'is_available',
        'created_at',
    )
    list_filter = ('category', 'is_available', 'created_at')
    search_fields = (
        'name',
        'description',
        'catalogue__vendor__business_name',
    )
    readonly_fields = ('created_at', 'updated_at')