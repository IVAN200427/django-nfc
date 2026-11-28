from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from .models import Product, Category


class ProductSitemap(Sitemap):
    protocol = "https"
    changefreq = "weekly"
    priority = 0.9

    def items(self):
        return Product.objects.all()


class CategorySitemap(Sitemap):
    protocol = "https"
    changefreq = "weekly"
    priority = 0.8

    def items(self):
        return Category.objects.all()


class StaticPagesSitemap(Sitemap):
    protocol = "https"
    changefreq = "monthly"
    priority = 0.6

    def items(self):
        return [
            "homepage",
            "about_page",
            "contact_page",
            "privacy_policy",
            "terms_conditions",
        ]

    def location(self, item):
        return reverse(item)

    def priority(self, item):
        if item == "homepage":
            return 1.0
        if item in ("about_page", "contact_page"):
            return 0.7
        return 0.3

    def changefreq(self, item):
        if item in ("homepage", "about_page"):
            return "weekly"
        return "monthly"
