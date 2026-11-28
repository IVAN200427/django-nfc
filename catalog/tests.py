from datetime import date
from urllib.parse import quote

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse
from django.contrib.staticfiles.storage import StaticFilesStorage
from django.core import mail
from django.utils import timezone
from django.conf import settings

from .forms import QuoteInquiryForm, ContactMessageForm
from .models import Category, Product, QuoteInquiry, ContactMessage
from .company_info import get_company_info

# Real (in-memory) email backend for asserting outbox contents.
LOCMEM_OVERRIDE = override_settings(
    EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
)

# Non-hashed static storage so pages render without running collectstatic,
# and no SSL redirect so the test client gets 200s instead of 301s.
STATIC_OVERRIDE = override_settings(
    SECURE_SSL_REDIRECT=False,
    STORAGES={
        "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
        "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
    }
)


@STATIC_OVERRIDE
class CatalogPageTests(TestCase):
    """Smoke tests for every public page + form flow."""

    @classmethod
    def setUpTestData(cls):
        cls.category = Category.objects.create(name="Kitchen Mixers")
        cls.product = Product.objects.create(
            category=cls.category,
            title="Test Chrome Mixer Tap",
            inlet_size="15mm",
            finish="Polished Chrome",
            technical_description="A durable test mixer for commercial kitchens.",
            is_featured=True,
        )
        # A product with no static image path, to exercise the fallback image.
        cls.product_no_image = Product.objects.create(
            category=cls.category,
            title="Product Without Static Image",
            inlet_size="20mm",
            finish="Natural Brass",
            technical_description="Tests the no-image fallback.",
        )
        # Build enough products to exceed one page of pagination (12/page).
        for i in range(13):
            Product.objects.create(
                category=cls.category,
                title=f"Paginated Product {i}",
                inlet_size="15mm",
                finish="Matte Black",
                technical_description="Paginated test product.",
            )

    def test_homepage(self):
        response = self.client.get(reverse("homepage"))
        self.assertEqual(response.status_code, 200)

    def test_homepage_uses_phase_two_structure(self):
        company = get_company_info()
        response = self.client.get(reverse("homepage"))
        html = response.content.decode()
        self.assertIn("hero-factory.webp", html)
        self.assertIn("bi bi-whatsapp", html)
        self.assertIn(company["manufacturing_excellence"], html)
        self.assertIn(company["trusted_label"], html)
        self.assertIn(company["delivery_reach_claim"], html)
        self.assertNotIn("Company at a glance", html)
        self.assertNotIn("hero-proof", html)
        self.assertNotIn("stats-strip", html)
        self.assertNotIn("data-count", html)
        self.assertNotIn("TODO", html)
        self.assertIn("section-navy", html)
        self.assertNotIn("theme-dark", html)
        self.assertNotIn("<style", html)
        self.assertNotIn(" style=", html)

    def test_company_details_are_centralised(self):
        company = get_company_info()
        about_html = self.client.get(reverse("about_page")).content.decode()
        contact_html = self.client.get(reverse("contact_page")).content.decode()
        homepage_html = self.client.get(reverse("homepage")).content.decode()

        for html in (about_html, contact_html):
            self.assertIn(company["email"], html)
            self.assertIn(company["address"], html)

        self.assertIn(company["whatsapp_quote_url"], homepage_html)
        self.assertIn(company["phone_href"], contact_html)
        self.assertIn(company["phone_alt_href"], contact_html)
        self.assertEqual(
            company["years_in_business"],
            date.today().year - company["founding_year"],
        )

    def test_catalog_pages_use_blue_white_theme(self):
        urls = [
            reverse("product_list"),
            reverse("category_products", args=[self.category.slug]),
            reverse("search_products"),
        ]
        for url in urls:
            html = self.client.get(url).content.decode()
            self.assertNotIn("theme-dark", html)
            self.assertIn("catalog-hero", html)
            self.assertIn("catalog-toolbar", html)

    def test_shared_vendor_assets_are_served_locally(self):
        html = self.client.get(reverse("homepage")).content.decode()
        self.assertIn("/static/catalog/vendor/bootstrap/bootstrap.min.css", html)
        self.assertIn("/static/catalog/vendor/bootstrap-icons/bootstrap-icons.min.css", html)
        self.assertIn("/static/catalog/vendor/bootstrap/bootstrap.bundle.min.js", html)
        self.assertNotIn("cdn.jsdelivr.net", html)
        self.assertNotIn("cdnjs.cloudflare.com", html)

    def test_product_card_uses_shared_light_structure(self):
        company = get_company_info()
        html = self.client.get(reverse("product_list")).content.decode()
        self.assertIn("product-card h-100", html)
        self.assertIn("product-card__media", html)
        self.assertIn("product-card__stretched-link", html)
        self.assertIn("product-card__quote", html)
        self.assertIn('loading="lazy"', html)
        self.assertIn('loading="eager"', html)
        self.assertIn('fetchpriority="high"', html)
        self.assertIn('width="800"', html)
        self.assertIn("no-image.png", html)
        self.assertIn(company["whatsapp_product_url"], html)
        self.assertNotIn("<style", html)
        self.assertNotIn(" style=", html)

    def test_finish_options_only_come_from_existing_data(self):
        Product.objects.filter(finish="Matte Black").delete()
        html = self.client.get(reverse("product_list")).content.decode()
        self.assertNotIn("Matte Black", html)
        self.assertIn("Natural Brass", html)
        self.assertIn("Polished Chrome", html)

    def test_invalid_sort_falls_back_to_name(self):
        response = self.client.get(reverse("product_list"), {"sort": "not-a-real-sort"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["sort"], "name")

    def test_pagination_preserves_query_without_empty_params(self):
        response = self.client.get(
            reverse("product_list"),
            {"q": "Paginated", "finish": "Matte Black", "sort": "name", "page": 2},
        )
        html = response.content.decode()
        self.assertEqual(response.status_code, 200)
        self.assertIn("q=Paginated", html)
        self.assertIn("sort=name", html)
        self.assertIn('aria-current="page"', html)
        self.assertIn('aria-disabled="true"', html)

        empty_finish_html = self.client.get(
            reverse("product_list"),
            {"finish": "", "page": 1},
        ).content.decode()
        self.assertNotIn('href="?finish=', empty_finish_html)

    def test_search_empty_state_offers_suggestions(self):
        response = self.client.get(reverse("search_products"), {"q": "zzzz-no-such-product"})
        html = response.content.decode()
        self.assertContains(response, "No products found")
        self.assertIn("All products", html)
        self.assertIn(reverse("category_products", args=[self.category.slug]), html)

    def test_category_page_has_chips_and_banner(self):
        html = self.client.get(
            reverse("category_products", args=[self.category.slug])
        ).content.decode()
        self.assertIn("category-chips", html)
        self.assertIn("15 products in this category", html)
        self.assertIn('aria-current="page"', html)

    def test_product_detail_related_cards_use_company_quote_url(self):
        company = get_company_info()
        html = self.client.get(
            reverse("product_detail", args=[self.product.slug])
        ).content.decode()
        self.assertIn(company["whatsapp_product_url"], html)

    def test_product_list_contains_navbar_categories(self):
        response = self.client.get(reverse("product_list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Kitchen Mixers")
        self.assertContains(response, "Paginated Product 0")

    def test_product_list_pagination_second_page(self):
        response = self.client.get(reverse("product_list"), {"page": 2})
        self.assertEqual(response.status_code, 200)
        # Products beyond the 12-per-page limit appear on page 2.
        self.assertContains(response, "Test Chrome Mixer Tap")

    def test_category_page(self):
        response = self.client.get(reverse("category_products", args=[self.category.slug]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Paginated Product 0")
        self.assertContains(response, "Kitchen Mixers")

    def test_category_pagination_second_page(self):
        response = self.client.get(reverse("category_products", args=[self.category.slug]), {"page": 2})
        self.assertEqual(response.status_code, 200)
        # Page 2 holds products beyond the 12-per-page limit.
        self.assertContains(response, "Test Chrome Mixer Tap")

    def test_product_detail(self):
        company = get_company_info()
        response = self.client.get(reverse("product_detail", args=[self.product.slug]))
        html = response.content.decode()
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Home")
        self.assertContains(response, "Products")
        self.assertContains(response, self.category.name)
        self.assertContains(response, f'<h1 class="product-detail-title">{self.product.title}</h1>')
        self.assertContains(response, "Technical Specifications")
        self.assertContains(response, f"Request a quotation for {self.product.title}")
        self.assertContains(response, 'href="#quote-form"')
        self.assertContains(response, company["quality_guarantee_text"])
        self.assertContains(response, company["address"])
        self.assertContains(response, company["delivery_reach_claim"])
        self.assertContains(response, "data-lightbox-open")
        self.assertContains(response, 'role="dialog"')
        self.assertContains(response, 'aria-modal="true"')
        self.assertNotContains(response, "Request Bulk Quote")

    def test_product_detail_bad_slug_returns_404(self):
        response = self.client.get(reverse("product_detail", args=["no-such-product"]))
        self.assertEqual(response.status_code, 404)

    def test_product_detail_without_image(self):
        response = self.client.get(
            reverse("product_detail", args=[self.product_no_image.slug])
        )
        html = response.content.decode()
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["product_image_is_fallback"])
        self.assertIn("no-image.png", response.context["product_image_url"])
        self.assertIn(
            f'alt="No image available for {self.product_no_image.title}"',
            html,
        )
        self.assertIn('class="product-detail-image"', html)
        self.assertIn('width="1200"', html)
        self.assertIn('height="900"', html)

    def test_product_detail_uses_uploaded_image_when_no_static_path(self):
        product = Product.objects.create(
            category=self.category,
            title="Uploaded Media Product",
            inlet_size="15mm",
            finish="Natural Brass",
            technical_description="Uses the uploaded media fallback.",
            image="products/uploaded-test.jpeg",
        )
        response = self.client.get(reverse("product_detail", args=[product.slug]))
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.context["product_image_is_fallback"])
        self.assertIn("/media/products/uploaded-test.jpeg", response.context["product_image_url"])

    def test_related_products_exclude_current_and_limit_four(self):
        response = self.client.get(reverse("product_detail", args=[self.product.slug]))
        related = list(response.context["related_products"])
        self.assertEqual(len(related), 4)
        self.assertNotIn(self.product, related)
        self.assertTrue(all(item.category_id == self.product.category_id for item in related))

    def test_related_products_section_hidden_when_empty(self):
        category = Category.objects.create(name="Single Product Category")
        product = Product.objects.create(
            category=category,
            title="Only Product",
            inlet_size="15mm",
            finish="Natural Brass",
            technical_description="No related products.",
        )
        response = self.client.get(reverse("product_detail", args=[product.slug]))
        self.assertNotContains(response, "Related Products")

    def test_search_returns_results(self):
        response = self.client.get(reverse("search_products"), {"q": "Mixer"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Test Chrome Mixer Tap")

    def test_search_empty_results(self):
        response = self.client.get(reverse("search_products"), {"q": "zzzz-no-such-product"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No products found")

    def test_search_finish_filter(self):
        response = self.client.get(reverse("search_products"), {"q": "Paginated", "finish": "Matte Black"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Paginated Product 0")

    def test_search_without_query(self):
        response = self.client.get(reverse("search_products"))
        self.assertEqual(response.status_code, 200)

    def test_quote_inquiry_post(self):
        url = reverse("product_detail", args=[self.product.slug])
        response = self.client.post(
            url,
            {
                "customer_name": "Jane Doe",
                "company_name": "Acme Plumbing",
                "email": "jane@example.com",
                "phone_number": "+263771234567",
                "message": "Need 100 units please.",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertIn("quote_submitted=1", response["Location"])
        self.assertEqual(QuoteInquiry.objects.filter(product=self.product).count(), 1)

        success_page = self.client.get(response["Location"])
        self.assertContains(success_page, "Quote request received")
        self.assertContains(success_page, self.product.title)
        self.assertContains(success_page, "Our sales team will review it")
        self.assertContains(success_page, reverse("product_list"))

    def test_quote_inquiry_invalid_post(self):
        url = reverse("product_detail", args=[self.product.slug])
        response = self.client.post(url, {"customer_name": ""})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "There is a problem")
        self.assertContains(response, "Please enter your name.")
        self.assertContains(response, 'data-quote-error-summary')
        self.assertContains(response, 'aria-invalid="true"')
        self.assertContains(
            response,
            'aria-describedby="id_customer_name_help id_customer_name_errors"',
        )

    def test_contact_post(self):
        response = self.client.post(
            reverse("contact_page"),
            {
                "full_name": "John Smith",
                "email": "john@example.com",
                "subject": "Product availability",
                "message": "Do you stock stopcocks?",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(ContactMessage.objects.count(), 1)

    def test_contact_invalid_post(self):
        response = self.client.post(reverse("contact_page"), {"full_name": ""})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Please correct the errors")

    def test_about_page(self):
        self.assertEqual(self.client.get(reverse("about_page")).status_code, 200)

    def test_robots_txt_uses_request_host(self):
        response = self.client.get("/robots.txt")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "text/plain")
        self.assertContains(response, "Sitemap: http://testserver/sitemap.xml")
        self.assertNotContains(response, "127.0.0.1")

    def test_sitemap_xml(self):
        response = self.client.get("/sitemap.xml")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.product.get_absolute_url())

    def test_unknown_page_returns_404(self):
        response = self.client.get("/this-page-does-not-exist/")
        self.assertEqual(response.status_code, 404)

    def test_invalid_category_slug_returns_404(self):
        response = self.client.get(reverse("category_products", args=["no-such-category"]))
        self.assertEqual(response.status_code, 404)

    def test_whatsapp_link_present_on_detail(self):
        company = get_company_info()
        response = self.client.get(reverse("product_detail", args=[self.product.slug]))
        html = response.content.decode()
        self.assertIn(company["whatsapp_number"], html)
        self.assertIn(quote(self.product.title), html)
        self.assertIn('rel="noopener noreferrer"', html)
        self.assertIn("Quote via WhatsApp", html)

    def test_card_request_quote_links_to_product_form(self):
        html = self.client.get(
            reverse("product_detail", args=[self.product.slug])
        ).content.decode()
        self.assertIn("product-card__quote", html)
        self.assertIn('href="/product/paginated-product-0/#quote-form"', html)
        self.assertIn("product-card__whatsapp", html)
        self.assertIn('rel="noopener noreferrer"', html)

    def test_privacy_policy_page(self):
        response = self.client.get(reverse("privacy_policy"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Privacy Policy")

    def test_terms_conditions_page(self):
        response = self.client.get(reverse("terms_conditions"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Terms &amp; Conditions")

    def test_policy_links_in_footer(self):
        response = self.client.get(reverse("homepage"))
        self.assertContains(response, reverse("privacy_policy"))
        self.assertContains(response, reverse("terms_conditions"))

    def test_footer_copyright_year_is_current(self):
        response = self.client.get(reverse("homepage"))
        self.assertContains(response, str(timezone.now().year))

    def test_contact_honeypot_rejects_bots(self):
        response = self.client.post(
            reverse("contact_page"),
            {
                "full_name": "John Smith",
                "email": "john@example.com",
                "subject": "Spam",
                "message": "Bots should not reach us",
                "website": "http://spam.example.com",  # Honeypot filled -> spam
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(ContactMessage.objects.count(), 0)
        self.assertEqual(len(mail.outbox), 0)

    def test_quote_honeypot_rejects_bots(self):
        url = reverse("product_detail", args=[self.product.slug])
        response = self.client.post(
            url,
            {
                "customer_name": "Bot Botson",
                "company_name": "Spam Co",
                "email": "bot@spam.example.com",
                "phone_number": "000",
                "message": "Bots should not reach us",
                "website": "http://spam.example.com",  # Honeypot filled -> spam
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(QuoteInquiry.objects.count(), 0)
        self.assertEqual(len(mail.outbox), 0)

    @LOCMEM_OVERRIDE
    def test_contact_email_uses_configured_recipient(self):
        self.client.post(
            reverse("contact_page"),
            {
                "full_name": "John Smith",
                "email": "john@example.com",
                "subject": "Product availability",
                "message": "Do you stock stopcocks?",
            },
        )
        self.assertEqual(len(mail.outbox), 1)
        message = mail.outbox[0]
        self.assertEqual(message.to, [settings.CONTACT_EMAIL])
        self.assertEqual(message.from_email, settings.DEFAULT_FROM_EMAIL)

    @LOCMEM_OVERRIDE
    def test_quote_email_sends_to_sales_and_customer(self):
        self.client.post(
            reverse("product_detail", args=[self.product.slug]),
            {
                "customer_name": "Jane Doe",
                "company_name": "Acme Plumbing",
                "email": "jane@example.com",
                "phone_number": "+263771234567",
                "message": "Need 100 units please.",
            },
        )
        self.assertEqual(len(mail.outbox), 2)
        sales_message, customer_message = mail.outbox
        self.assertEqual(sales_message.to, [settings.SALES_EMAIL])
        self.assertEqual(customer_message.to, ["jane@example.com"])
        for message in mail.outbox:
            self.assertEqual(message.from_email, settings.DEFAULT_FROM_EMAIL)

    @LOCMEM_OVERRIDE
    def test_quote_inquiry_visible_in_admin(self):
        admin_user = get_user_model().objects.create_superuser(
            username="quote-reviewer",
            email="reviewer@example.com",
            password="temporary-password",
        )
        self.client.force_login(admin_user)
        self.client.post(
            reverse("product_detail", args=[self.product.slug]),
            {
                "customer_name": "Admin Visible Customer",
                "company_name": "Admin Visible Co",
                "email": "visible@example.com",
                "phone_number": "+263771234567",
                "message": "Please show this in admin.",
            },
        )
        response = self.client.get(reverse("admin:catalog_quoteinquiry_changelist"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Admin Visible Customer")
        self.assertContains(response, "Admin Visible Co")
        self.assertContains(response, self.product.title)

    def test_product_detail_seo_metadata(self):
        url = reverse("product_detail", args=[self.product.slug])
        response = self.client.get(f"{url}?utm_source=newsletter")
        html = response.content.decode()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.context["canonical_url"],
            f"http://testserver{url}",
        )
        self.assertIn(f'<link rel="canonical" href="http://testserver{url}">', html)
        self.assertIn(f"{self.product.title} | {self.category.name}", html)
        self.assertIn('property="og:image" content="http://testserver/static/catalog/images/no-image.png"', html)
        self.assertIn('application/ld+json', html)
        self.assertIn('"@type": "Product"', html)
        self.assertIn('"category": "Kitchen Mixers"', html)
        self.assertIn('"brand": {', html)
        self.assertNotIn('"offers"', html)
        self.assertNotIn('"aggregateRating"', html)


class QuoteInquiryFormTests(TestCase):
    def test_form_fields(self):
        form = QuoteInquiryForm()
        self.assertIn("customer_name", form.fields)
        self.assertIn("message", form.fields)
        # The product itself is not part of the public form.
        self.assertNotIn("product", form.fields)
        # Honeypot anti-spam field is present (and not a model field).
        self.assertIn("website", form.fields)

    def test_honeypot_filled_is_invalid(self):
        form = QuoteInquiryForm(data={"website": "spam"})
        self.assertFalse(form.is_valid())
        self.assertIn("website", form.errors)

    def test_form_fields_are_accessible(self):
        form = QuoteInquiryForm()

        self.assertEqual(
            form.fields["customer_name"].widget.attrs["autocomplete"],
            "name",
        )
        self.assertEqual(
            form.fields["company_name"].widget.attrs["autocomplete"],
            "organization",
        )
        self.assertEqual(form.fields["email"].widget.input_type, "email")
        self.assertEqual(
            form.fields["email"].widget.attrs["autocomplete"],
            "email",
        )
        self.assertEqual(form.fields["phone_number"].widget.input_type, "tel")
        self.assertEqual(
            form.fields["phone_number"].widget.attrs["autocomplete"],
            "tel",
        )
        for name in (
            "customer_name",
            "company_name",
            "email",
            "phone_number",
            "message",
        ):
            attrs = form.fields[name].widget.attrs
            self.assertIn("aria-describedby", attrs)
            self.assertEqual(attrs["required"], "required")

    def test_form_error_messages_are_friendly(self):
        form = QuoteInquiryForm(data={"email": "not-an-email"})
        self.assertFalse(form.is_valid())
        self.assertIn("Please enter a valid email address.", form.errors["email"])


class ContactMessageFormTests(TestCase):
    def test_form_fields(self):
        form = ContactMessageForm()
        self.assertIn("full_name", form.fields)
        self.assertNotIn("created_at", form.fields)
        # Honeypot anti-spam field is present (and not a model field).
        self.assertIn("website", form.fields)

    def test_honeypot_filled_is_invalid(self):
        form = ContactMessageForm(data={"website": "spam"})
        self.assertFalse(form.is_valid())
        self.assertIn("website", form.errors)