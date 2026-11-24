from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from django.templatetags.static import static

from .models import Category, Product
from .forms import QuoteInquiryForm
from django.db.models import Q
from django.core.paginator import Paginator
from .forms import (
    QuoteInquiryForm,
    ContactMessageForm)
from .company_info import get_company_info

from django.http import HttpResponse
from django.template.loader import render_to_string
from .models import Product

CATEGORY_HOME_IMAGES = {
    'basin-taps': ('catalog/images/home.jpeg', 1600, 1066),
    'shower-fittings': ('catalog/images/home1.jpeg', 1024, 683),
    'stop-cocks': ('catalog/images/workers3.jpeg', 1600, 1066),
    'waste-outlets': ('catalog/images/workers.jpg', 1600, 1066),
    'kitchen-mixers': ('catalog/images/molding.jpeg', 1600, 1066),
}

CATALOG_SORT_FIELDS = {
    'name': 'title',
    'newest': '-created_at',
    'oldest': 'created_at',
}

CATALOG_SORT_OPTIONS = [
    {'value': 'name', 'label': 'Name A-Z'},
    {'value': 'newest', 'label': 'Newest first'},
    {'value': 'oldest', 'label': 'Oldest first'},
]


def get_product_image_info(product):
    if product.image_path:
        return static(product.image_path), product.title, False

    if product.image and product.image.name and product.image.name != 'default.jpg':
        return product.image.url, product.title, False

    return (
        static('catalog/images/no-image.png'),
        f'No image available for {product.title}',
        True,
    )


def get_catalog_query_string(request):
    params = request.GET.copy()
    params.pop('page', None)
    for key in list(params.keys()):
        if not params.get(key):
            del params[key]
    return params.urlencode()


def get_available_finishes(queryset):
    return list(
        queryset.order_by('finish')
        .values_list('finish', flat=True)
        .distinct()
    )


def filter_catalog_query(queryset, query):
    if not query:
        return queryset
    return queryset.filter(
        Q(title__icontains=query)
        | Q(inlet_size__icontains=query)
        | Q(technical_description__icontains=query)
        | Q(finish__icontains=query)
    )


def get_catalog_sort(request):
    sort = request.GET.get('sort', 'name')
    return sort if sort in CATALOG_SORT_FIELDS else 'name'


def sort_catalog(queryset, sort):
    return queryset.order_by(CATALOG_SORT_FIELDS.get(sort, 'title'))


def product_list(request):
    query = request.GET.get('q', '')
    finish = request.GET.get('finish', '')
    sort = get_catalog_sort(request)

    products = filter_catalog_query(Product.objects.all(), query)
    finishes = get_available_finishes(products)

    if finish:
        products = products.filter(finish=finish)

    products = sort_catalog(products, sort)
    paginator = Paginator(products, 12)
    page_obj = paginator.get_page(request.GET.get('page'))

    context = {
        'page_obj': page_obj,
        'result_count': paginator.count,
        'query': query,
        'finish': finish,
        'sort': sort,
        'finishes': finishes,
        'sort_options': CATALOG_SORT_OPTIONS,
        'query_string': get_catalog_query_string(request),
        'categories': Category.objects.all(),
        'company': get_company_info(),
    }

    return render(request, 'catalog/product_list.html', context)


def robots_txt(request):
    sitemap_url = request.build_absolute_uri('sitemap.xml')
    content = render_to_string("robots.txt", {"sitemap_url": sitemap_url})
    return HttpResponse(content, content_type="text/plain")
def homepage(request):

    featured_products = Product.objects.filter(
        is_featured=True
    )[:6]

    categories = Category.objects.all()

    for category in categories:
        image_path, image_width, image_height = CATEGORY_HOME_IMAGES.get(
            category.slug,
            ('catalog/images/no-image.png', 800, 600),
        )
        category.home_image_path = image_path
        category.home_image_width = image_width
        category.home_image_height = image_height

    context = {
        'featured_products': featured_products,
        'categories': categories,
        'company': get_company_info(),
    }

    return render(
        request,
        'catalog/homepage.html',
        context
    )
def search_products(request):
    query = request.GET.get('q', '')
    finish = request.GET.get('finish', '')
    sort = get_catalog_sort(request)

    products = filter_catalog_query(Product.objects.all(), query)
    finishes = get_available_finishes(products)

    if finish:
        products = products.filter(finish=finish)

    products = sort_catalog(products, sort)
    paginator = Paginator(products, 12)
    page_obj = paginator.get_page(request.GET.get('page'))

    context = {
        'query': query,
        'finish': finish,
        'sort': sort,
        'finishes': finishes,
        'sort_options': CATALOG_SORT_OPTIONS,
        'page_obj': page_obj,
        'result_count': paginator.count,
        'query_string': get_catalog_query_string(request),
        'categories': Category.objects.all(),
        'company': get_company_info(),
    }

    return render(request, 'catalog/search_results.html', context)
def category_products(request, category_slug):
    category = get_object_or_404(Category, slug=category_slug)
    query = request.GET.get('q', '')
    finish = request.GET.get('finish', '')
    sort = get_catalog_sort(request)
    category_products_qs = Product.objects.filter(category=category)
    category_total = category_products_qs.count()

    products = filter_catalog_query(category_products_qs, query)
    finishes = get_available_finishes(products)

    if finish:
        products = products.filter(finish=finish)

    products = sort_catalog(products, sort)
    paginator = Paginator(products, 12)
    page_obj = paginator.get_page(request.GET.get('page'))

    context = {
        'category': category,
        'page_obj': page_obj,
        'category_total': category_total,
        'result_count': paginator.count,
        'query': query,
        'finish': finish,
        'sort': sort,
        'finishes': finishes,
        'sort_options': CATALOG_SORT_OPTIONS,
        'query_string': get_catalog_query_string(request),
        'categories': Category.objects.all(),
        'company': get_company_info(),
    }

    return render(request, 'catalog/category_products.html', context)


def product_detail(request, product_slug):

    product = get_object_or_404(
        Product,
        slug=product_slug
    )

    related_products = Product.objects.filter(
        category=product.category
    ).exclude(id=product.id).select_related('category')[:4]

    product_image_url, product_image_alt, product_image_is_fallback = (
        get_product_image_info(product)
    )

    if request.method == 'POST':

        form = QuoteInquiryForm(request.POST)

        if form.is_valid():

            inquiry = form.save(commit=False)

            inquiry.product = product

            inquiry.save()

            # SEND EMAIL TO NFC SALES TEAM

            subject = f'New Bulk Quote Inquiry - {product.title}'

            message = f"""
A new quote inquiry has been submitted.

PRODUCT:
{product.title}

CUSTOMER NAME:
{inquiry.customer_name}

COMPANY:
{inquiry.company_name}

EMAIL:
{inquiry.email}

PHONE:
{inquiry.phone_number}

MESSAGE:
{inquiry.message}
"""

            send_mail(
                subject,
                message,
                settings.DEFAULT_FROM_EMAIL,
                [settings.SALES_EMAIL],
                fail_silently=False,
            )

            # CUSTOMER CONFIRMATION EMAIL

            customer_subject = (
                'We Received Your Quote Inquiry - NFC Industrial'
            )

            customer_message = f"""
Dear {inquiry.customer_name},

Thank you for contacting Non-Ferrous Casting (NFC).

We have received your inquiry regarding:

{product.title}

Our sales team will review your request and contact you shortly.

Regards,
Non-Ferrous Casting (NFC)
50 Galloway Road
Norton, Zimbabwe
"""

            send_mail(
                customer_subject,
                customer_message,
                settings.DEFAULT_FROM_EMAIL,
                [inquiry.email],
                fail_silently=False,
            )

            messages.success(
                request,
                'Your quote inquiry has been submitted successfully.'
            )

            return redirect(
                'product_detail',
                product_slug=product.slug
            )

    else:

        form = QuoteInquiryForm()

    context = {
        'product': product,
        'related_products': related_products,
        'form': form,
        'categories': Category.objects.all(),
        'company': get_company_info(),
        'product_image_url': product_image_url,
        'product_image_alt': product_image_alt,
        'product_image_is_fallback': product_image_is_fallback,
        'product_image_absolute': request.build_absolute_uri(product_image_url),
        'canonical_url': request.build_absolute_uri(product.get_absolute_url()),
    }

    return render(
        request,
        'catalog/product_detail.html',
        context
    )


def about_page(request):

    context = {
        'categories': Category.objects.all(),
        'page_title': 'About Non-Ferrous Casting (NFC)',
        'company': get_company_info(),
    }

    return render(
        request,
        'catalog/about.html',
        context
    )


def contact_page(request):

    if request.method == 'POST':

        form = ContactMessageForm(request.POST)

        if form.is_valid():

            contact_message = form.save()

            # ADMIN EMAIL

            subject = (
                f'New Contact Message - '
                f'{contact_message.subject}'
            )

            message = f"""
A new contact message was submitted.

NAME:
{contact_message.full_name}

EMAIL:
{contact_message.email}

SUBJECT:
{contact_message.subject}

MESSAGE:
{contact_message.message}
"""

            send_mail(
                subject,
                message,
                settings.DEFAULT_FROM_EMAIL,
                [settings.CONTACT_EMAIL],
                fail_silently=False,
            )

            messages.success(
                request,
                'Your message has been sent successfully.'
            )

            return redirect('contact_page')

    else:

        form = ContactMessageForm()

    context = {
        'form': form,
        'categories': Category.objects.all(),
        'company': get_company_info(),
    }

    return render(
        request,
        'catalog/contact.html',
        context
    )


def privacy_policy(request):

    context = {
        'categories': Category.objects.all(),
        'page_title': 'Privacy Policy - NFC Industrial',
    }

    return render(
        request,
        'catalog/privacy_policy.html',
        context
    )


def terms_conditions(request):

    context = {
        'categories': Category.objects.all(),
        'page_title': 'Terms & Conditions - NFC Industrial',
    }

    return render(
        request,
        'catalog/terms_conditions.html',
        context
    )