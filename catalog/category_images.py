from functools import lru_cache

from django.contrib.staticfiles import finders
from django.templatetags.static import static
from PIL import Image

CATEGORY_TILE_IMAGES = {
    # Basin Taps: client-selected brass waste photo.
    'basin-taps': 'catalog/images/40mm laundry waste cp.jpeg',
    # Shower Fittings: client-selected swivel shower photo.
    'shower-fittings': 'catalog/images/products/Texas_swivel_shower.jpeg',
    # Stop cocks: client-selected stop cock photo.
    'stop-cocks': 'catalog/images/products/15mm_RB_Stop_cock_WcAc3Nh.jpg',
    # Waste Outlets: client-selected shower P-trap photo.
    'waste-outlets': 'catalog/images/products/40mm_RB_shower_Ptrap_.jpeg',
    # kitchen Mixers: client-selected sink wall mixer photo.
    'kitchen-mixers': 'catalog/images/products/15MM_Sink_wall_mixer1.jpeg',
}

CATEGORY_TILE_FALLBACK_IMAGE = 'catalog/images/no-image.png'


@lru_cache(maxsize=None)
def get_static_image_dimensions(path):
    absolute_path = finders.find(path)
    if not absolute_path:
        return 800, 600
    with Image.open(absolute_path) as image:
        return image.size


def get_category_tile_image(category):
    mapped_path = CATEGORY_TILE_IMAGES.get(category.slug)
    if mapped_path and finders.find(mapped_path):
        width, height = get_static_image_dimensions(mapped_path)
        return static(mapped_path), width, height

    for product in category.products.all().order_by('id'):
        if product.image_path:
            if finders.find(product.image_path):
                width, height = get_static_image_dimensions(product.image_path)
                return static(product.image_path), width, height
            continue
        if (
            product.image
            and product.image.name
            and product.image.name != 'default.jpg'
            and product.image.storage.exists(product.image.name)
        ):
            return product.image.url, product.image.width, product.image.height

    return (
        static(CATEGORY_TILE_FALLBACK_IMAGE),
        *get_static_image_dimensions(CATEGORY_TILE_FALLBACK_IMAGE),
    )
