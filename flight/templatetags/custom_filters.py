from django import template

register = template.Library()

@register.filter
def dict_get(d, key):
    return d.get(str(key), [])

@register.filter
def list_index(lst, idx):
    try:
        return lst[idx]
    except (IndexError, TypeError):
        return ''
