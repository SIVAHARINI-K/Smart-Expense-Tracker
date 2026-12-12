from django.conf import settings
from django.db import models
from django.urls import reverse

from .utils import category_choices


class Expense(models.Model):
    """A single expense entry belonging to one user."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='expenses',
    )
    description = models.CharField(max_length=200)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    category = models.CharField(
        max_length=30,
        choices=category_choices(),
        default='Other',
    )
    date = models.DateField()
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-date', '-created_at']

    def __str__(self):
        return f'{self.description} - ₹{self.amount} ({self.category})'

    def get_absolute_url(self):
        return reverse('dashboard')
