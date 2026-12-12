from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Expense
from .utils import category_choices


class SignUpForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            field.widget.attrs.update({'class': 'field-input', 'placeholder': field.label})


class ExpenseForm(forms.ModelForm):
    # Category is optional on submit: if left on "Auto-detect" the view
    # will run the keyword predictor against the description instead.
    category = forms.ChoiceField(
        choices=[('', 'Auto-detect from description')] + category_choices(),
        required=False,
    )

    class Meta:
        model = Expense
        fields = ['description', 'amount', 'category', 'date', 'notes']
        widgets = {
            'description': forms.TextInput(attrs={
                'placeholder': 'e.g. Uber ride to airport',
                'class': 'field-input',
            }),
            'amount': forms.NumberInput(attrs={
                'placeholder': '0.00',
                'step': '0.01',
                'min': '0',
                'class': 'field-input field-mono',
            }),
            'date': forms.DateInput(attrs={
                'type': 'date',
                'class': 'field-input',
            }),
            'notes': forms.Textarea(attrs={
                'rows': 3,
                'placeholder': 'Optional notes...',
                'class': 'field-input',
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['category'].widget.attrs.update({'class': 'field-input'})

    def clean_amount(self):
        amount = self.cleaned_data['amount']
        if amount <= 0:
            raise forms.ValidationError('Amount must be greater than zero.')
        return amount
