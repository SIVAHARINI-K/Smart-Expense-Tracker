from django import template

from tracker.utils import CATEGORY_COLORS

register = template.Library()


@register.filter
def category_color(category_name):
    """Return the hex colour associated with a category, for badge styling."""
    return CATEGORY_COLORS.get(category_name, '#6B6B6B')
