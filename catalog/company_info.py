from datetime import date

FOUNDING_YEAR = 2018


def get_company_info():
    years_in_business = date.today().year - FOUNDING_YEAR
    whatsapp_number = '263714719387'
    email = 'vumimoyo@gmail.com'
    address = '50 Galloway Road, Norton, Zimbabwe'
    name = 'Non-Ferrous Casting (Pvt) Ltd'
    brand = 'NFC Industrial'

    return {
        'name': name,
        'brand': brand,
        'default_title': f'{brand} | Brass Fittings & Industrial Valves',
        'default_description': (
            f'{name} manufactures premium brass plumbing fittings, industrial '
            'valves, taps, mixers and precision-engineered castings in Zimbabwe.'
        ),
        'default_keywords': (
            'brass fittings, industrial valves, plumbing fittings, taps, mixers, '
            'engineering castings, Zimbabwe manufacturer, NFC Industrial'
        ),
        'default_og_image': 'catalog/images/hero-factory.webp',
        'default_og_title': f'{brand} | Premium Brass Engineering',
        'founding_year': FOUNDING_YEAR,
        'years_in_business': years_in_business,
        'years_in_business_display': f'{years_in_business}+',
        'certification_text': 'ISO Quality',
        'manufacturing_excellence': f'Manufacturing excellence since {FOUNDING_YEAR}',
        'manufacturer_badge': 'Trusted Zimbabwean Manufacturer',
        'products_manufactured': 5000,
        'quality_guarantee': 100,
        'quality_guarantee_text': '100% Quality Guarantee',
        'clients_served': 500,
        'trusted_label': 'Trusted by industry leaders',
        'delivery_reach_claim': 'Delivered Worldwide',
        'marquee_text': 'Quality Brass Components — Engineered in Zimbabwe — Delivered Worldwide',
        'hero_title_lines': ['Premium Brass', 'Engineering Solutions', 'Built to Last'],
        'hero_lede': (
            'Non-Ferrous Casting (Pvt) Ltd manufactures premium brass plumbing '
            'fittings, industrial valves, taps and precision-engineered castings '
            'trusted for commercial, municipal and infrastructure projects '
            'throughout Zimbabwe.'
        ),
        'hero_phrases': [
            'Precision brass engineering for Zimbabwe',
            'Industrial valves & fittings you can trust',
            f'Manufacturing excellence since {FOUNDING_YEAR}',
            'Built for durability. Engineered for performance.',
        ],
        'hero_image_label': 'Precision cast brass',
        'hero_image_label_detail': 'Manufactured for long service life',
        'why_choose_title': 'Engineering Excellence You Can Trust',
        'why_choose_text': (
            'We manufacture premium brass fittings and engineering components '
            'designed for durability, precision and consistent industrial performance.'
        ),
        'capabilities': [
            {
                'icon': 'bi-building',
                'title': 'Industrial Manufacturing',
                'description': 'Modern brass casting techniques producing durable, high-performance industrial components.',
            },
            {
                'icon': 'bi-gear-wide-connected',
                'title': 'Precision Engineering',
                'description': 'Manufactured with strict dimensional accuracy and rigorous engineering standards.',
            },
            {
                'icon': 'bi-shield-check',
                'title': 'Quality Assurance',
                'description': 'Every component undergoes rigorous inspection to ensure consistent quality and reliability.',
            },
            {
                'icon': 'bi-truck',
                'title': 'Reliable Supply',
                'description': 'Supporting commercial, municipal and industrial projects with dependable nationwide delivery.',
            },
        ],
        'trusted_segments': [
            {'icon': 'bi-bank', 'label': 'Municipal'},
            {'icon': 'bi-gear', 'label': 'Industrial'},
            {'icon': 'bi-tools', 'label': 'Engineering'},
            {'icon': 'bi-droplet', 'label': 'Plumbing'},
            {'icon': 'bi-building-up', 'label': 'Construction'},
        ],
        'cta_tag': 'Get a Quote',
        'cta_heading': 'Need custom brass engineering solutions?',
        'cta_text': 'Contact our team for competitive pricing and expert guidance on your next project.',
        'stats': [
            {'value': years_in_business, 'suffix': '+', 'label': 'Years of Excellence'},
            {'value': 5000, 'suffix': '+', 'label': 'Products Manufactured'},
            {'value': 100, 'suffix': '%', 'label': 'Quality Guarantee'},
            {'value': 500, 'suffix': '+', 'label': 'Clients Served'},
        ],
        'phone_display': '+263 714 719 387',
        'phone_href': 'tel:+263714719387',
        'phone_alt_display': '+263 773 390 355',
        'phone_alt_href': 'tel:+263773390355',
        'call_now_display': 'Call Now',
        'call_now_href': 'tel:0773390355',
        'whatsapp_number': whatsapp_number,
        'whatsapp_enquiry_url': f'https://wa.me/{whatsapp_number}?text=Hello%20NFC%2C%20I%20would%20like%20to%20make%20an%20enquiry.',
        'whatsapp_quote_url': f'https://wa.me/{whatsapp_number}?text=Hello%20NFC%20Industrial%2C%20I%27d%20like%20a%20quote.',
        'whatsapp_product_url': f'https://wa.me/{whatsapp_number}?text=Hello%20NFC%20I%20am%20interested%20in%20',
        'email': email,
        'email_href': f'mailto:{email}',
        'address_line_1': '50 Galloway Road',
        'address_line_2': 'Norton, Zimbabwe',
        'address': address,
        'maps_url': 'https://maps.google.com/?q=50+Galloway+Road+Norton+Zimbabwe',
        'hours': '',
        'footer_description': (
            'Manufacturers of brass plumbing fittings, valves, taps and mixers, '
            f'based at {address}.'
        ),
        'about_supply_copy': (
            f'For {years_in_business} years, NFC has supplied reliable brass products '
            'to commercial, municipal, institutional, and infrastructure projects '
            'throughout Zimbabwe and beyond.'
        ),
    }


COMPANY_INFO = get_company_info()
