from django.contrib import admin
from django.templatetags.static import static
from django.utils.html import format_html

from .company_info import get_company_info
from .models import Category, ContactMessage, Product, QuoteInquiry


def get_product_image_url(product):
    if product.image_path:
        return static(product.image_path)

    if product.image and product.image.name and product.image.name != 'default.jpg':
        return product.image.url

    return None


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "product_count",
        "slug",
    )
    search_fields = (
        "name",
        "slug",
    )
    ordering = ("name",)
    prepopulated_fields = {"slug": ("name",)}
    list_per_page = 25
    empty_value_display = "-"

    @admin.display(description="Products")
    def product_count(self, obj):
        return obj.products.count()


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        "image_preview",
        "title",
        "category",
        "finish",
        "featured_badge",
        "created_at",
    )
    list_filter = (
        "category",
        "finish",
        "is_featured",
        "created_at",
    )
    search_fields = (
        "title",
        "slug",
        "category__name",
        "technical_description",
        "finish",
        "inlet_size",
    )
    ordering = ("-created_at",)
    date_hierarchy = "created_at"
    prepopulated_fields = {"slug": ("title",)}
    readonly_fields = (
        "image_preview_large",
        "created_at",
        "updated_at",
    )
    list_per_page = 25
    empty_value_display = "-"

    fieldsets = (
        ("Product Information", {
            "fields": (
                "title",
                "slug",
                "category",
                "is_featured",
            ),
        }),
        ("Technical Specifications", {
            "fields": (
                "inlet_size",
                "finish",
                "technical_description",
            ),
        }),
        ("Product Image", {
            "fields": (
                "image",
                "image_path",
                "image_preview_large",
            ),
            "description": "Type the image filename exactly as it exists inside catalog/static/catalog/images/products/",
        }),
        ("System Information", {
            "fields": (
                "created_at",
                "updated_at",
            ),
            "classes": ("collapse",),
        }),
    )

    @admin.display(description="Image")
    def image_preview(self, obj):
        image_url = get_product_image_url(obj)

        if not image_url:
            return self.empty_value_display

        return format_html(
            '<img src="{}" width="55" height="55" alt="{}">',
            image_url,
            obj.title,
        )

    @admin.display(description="Preview")
    def image_preview_large(self, obj):
        image_url = get_product_image_url(obj)

        if not image_url:
            return "No image available"

        return format_html(
            '<img src="{}" width="300" alt="{}">',
            image_url,
            f'Preview of {obj.title}',
        )

    @admin.display(description="Status")
    def featured_badge(self, obj):
        return "Featured" if obj.is_featured else "Normal"


@admin.register(QuoteInquiry)
class QuoteInquiryAdmin(admin.ModelAdmin):
    list_display = (
        "customer_name",
        "company_name",
        "product",
        "email",
        "phone_number",
        "created_at",
    )
    search_fields = (
        "customer_name",
        "company_name",
        "email",
        "phone_number",
        "product__title",
    )
    list_filter = (
        "created_at",
        "product",
    )
    ordering = ("-created_at",)
    date_hierarchy = "created_at"
    readonly_fields = ("created_at",)
    list_per_page = 25
    empty_value_display = "-"


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = (
        "full_name",
        "subject",
        "email",
        "created_at",
    )
    search_fields = (
        "full_name",
        "subject",
        "email",
    )
    list_filter = ("created_at",)
    ordering = ("-created_at",)
    date_hierarchy = "created_at"
    readonly_fields = ("created_at",)
    list_per_page = 25
    empty_value_display = "-"


company = get_company_info()

admin.site.site_header = f"{company['brand']} Administration"
admin.site.site_title = f"{company['brand']} Admin"
admin.site.index_title = "Product & Customer Management"
