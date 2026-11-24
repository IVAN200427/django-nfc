import os

from django.conf import settings
from django.core.management.base import BaseCommand

from catalog.models import Product

STATIC_PRODUCTS_DIR = os.path.join(
    "catalog", "static", "catalog", "images", "products"
)


class Command(BaseCommand):
    help = (
        "Backfill empty Product.image_path values from each product's existing "
        "image filename (catalog/images/products/<basename>) when the matching "
        "static file exists. Local-only data repair; use --unset to blank all "
        "image_path values and restore the pre-repair state."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--unset",
            action="store_true",
            help="Clear every Product.image_path value (reversible rollback).",
        )

    def handle(self, *args, **options):
        if options["unset"]:
            updated = Product.objects.exclude(image_path="").count()
            Product.objects.update(image_path="")
            self.stdout.write(
                self.style.WARNING(
                    f"Cleared image_path on {updated} product(s)."
                )
            )
            return

        products_dir = os.path.join(settings.BASE_DIR, STATIC_PRODUCTS_DIR)
        missing_files = []
        filled = 0
        skipped = 0

        for product in Product.objects.filter(image_path=""):
            base = os.path.basename(product.image.name or "")
            if not base:
                skipped += 1
                self.stdout.write(
                    self.style.WARNING(
                        f"Skipped '{product.title}': no image filename set."
                    )
                )
                continue

            static_path = os.path.join(products_dir, base)
            if not os.path.isfile(static_path):
                missing_files.append((product.title, base))
                continue

            product.image_path = (
                f"catalog/images/products/{base}"
            )
            product.save(update_fields=["image_path"])
            filled += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Set image_path on {filled} product(s)."
            )
        )
        self.stdout.write(f"Products left without a matching static file: {len(missing_files)}")
        for title, base in missing_files:
            self.stdout.write(f"  {title} -> {base}")
        if skipped:
            self.stdout.write(f"Skipped (no image filename): {skipped}")