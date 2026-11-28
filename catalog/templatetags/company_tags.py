from django import template

from ..company_info import get_company_info

register = template.Library()


@register.simple_tag(name='company_info')
def company_info_tag():
    return get_company_info()


@register.simple_tag(name='canonical_url')
def canonical_url_tag(request):
    if request is None:
        return ''
    return request.build_absolute_uri(request.path)


@register.simple_tag(name='absolute_url')
def absolute_url_tag(request, value):
    if request is None or not value:
        return ''
    return request.build_absolute_uri(value)
