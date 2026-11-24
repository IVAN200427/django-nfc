from datetime import date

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
        self.assertIn("theme-dark", html)
        self.assertIn("hero-glow", html)
        self.assertIn("stat-rule", html)
        self.assertIn("trusted-marquee", html)
        self.assertIn("bi bi-whatsapp", html)
        self.assertIn(company["certification_text"], html)
        self.assertIn(company["manufacturing_excellence"], html)
        self.assertIn(company["trusted_label"], html)
        self.assertIn(company["delivery_reach_claim"], html)
        self.assertIn(str(company["products_manufactured"]), html)
        self.assertIn(str(company["clients_served"]), html)
        self.assertNotIn("TODO", html)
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
        response = self.client.get(reverse("product_detail", args=[self.product.slug]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Technical Specifications")
        self.assertContains(response, "Request Bulk Quote")

    def test_product_detail_without_image(self):
        response = self.client.get(reverse("product_detail", args=[self.product_no_image.slug]))
        self.assertEqual(response.status_code, 200)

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
        self.assertEqual(QuoteInquiry.objects.filter(product=self.product).count(), 1)

    def test_quote_inquiry_invalid_post(self):
        url = reverse("product_detail", args=[self.product.slug])
        response = self.client.post(url, {"customer_name": ""})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Please correct the errors")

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
        response = self.client.get(reverse("product_detail", args=[self.product.slug]))
        self.assertContains(response, "wa.me/263714719387")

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