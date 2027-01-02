from django.shortcuts import render
from vendor.decorators import approved_and_active_vendor_required
from django.shortcuts import render, redirect
from django.contrib import messages
from django.shortcuts import get_object_or_404
from django.core.paginator import Paginator
from django.views.decorators.http import require_POST
from .forms import ProductUpdateForm
from .models import Product
from .forms import ProductCreateForm
from .services import get_vendor_catalogue
from .forms import ProductFilterForm, ProductCreateForm, ProductUpdateForm
from .services import get_vendor_catalogue, get_public_products






def public_catalogue(request):
    filter_form = ProductFilterForm(request.GET)

    if filter_form.is_valid():
        products = get_public_products(
            filter_form.cleaned_data
        )
    else:
        products = get_public_products()

    paginator = Paginator(products, 20)

    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'filter_form': filter_form,
        'page_obj': page_obj,
        'products': page_obj.object_list,
    }

    return render(
        request,
        'products/public_catalogue.html',
        context,
    )

@approved_and_active_vendor_required
def product_list(request):
    catalogue = get_vendor_catalogue(request.user.vendor_profile)

    products = catalogue.products.all().order_by('-created_at')

    context = {
        'catalogue': catalogue,
        'products': products,
    }

    return render(request, 'products/product_list.html', context)




@approved_and_active_vendor_required
def product_create(request):
    catalogue = get_vendor_catalogue(request.user.vendor_profile)

    if request.method == 'POST':
        form = ProductCreateForm(request.POST, request.FILES)

        if form.is_valid():
            product = form.save(commit=False)
            product.catalogue = catalogue
            product.save()

            messages.success(
                request,
                'Product created successfully.'
            )

            return redirect('products:product_list')

    else:
        form = ProductCreateForm()

    context = {
        'form': form,
        'catalogue': catalogue,
    }

    return render(request, 'products/product_form.html', context)





@approved_and_active_vendor_required
def product_update(request, pk):
    product = get_object_or_404(
        Product,
        pk=pk,
        catalogue__vendor=request.user.vendor_profile,
    )

    if request.method == 'POST':
        form = ProductUpdateForm(
            request.POST,
            request.FILES,
            instance=product,
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                'Product updated successfully.',
            )

            return redirect('products:product_list')

    else:
        form = ProductUpdateForm(instance=product)

    context = {
        'form': form,
        'product': product,
    }

    return render(request, 'products/product_form.html', context)





@approved_and_active_vendor_required
@require_POST
def product_delete(request, pk):
    product = get_object_or_404(
        Product,
        pk=pk,
        catalogue__vendor=request.user.vendor_profile,
    )

    product.delete()

    messages.success(
        request,
        'Product deleted successfully.',
    )

    return redirect('products:product_list')
