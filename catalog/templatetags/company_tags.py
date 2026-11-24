from django import template

from ..company_info import get_company_info

register = template.Library()


@register.simple_tag(name='company_info')
def company_info_tag():
    return get_company_info()
