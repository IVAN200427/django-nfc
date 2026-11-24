
from django import forms
from .models import QuoteInquiry
from .models import ContactMessage

from django import forms
from .models import QuoteInquiry

class QuoteInquiryForm(forms.ModelForm):

    # Honeypot anti-spam field - never visible to human users.
    website = forms.CharField(
        required=False,
        label='',
        widget=forms.TextInput(attrs={
            'class': 'hp-field',
            'tabindex': '-1',
            'autocomplete': 'off',
            'aria-hidden': 'true',
        }),
    )

    class Meta:
        model = QuoteInquiry

        fields = [
            'customer_name',
            'company_name',
            'email',
            'phone_number',
            'message'
        ]

        widgets = {

            'customer_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Your Name'
            }),

            'company_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Company Name'
            }),

            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Email Address'
            }),

            'phone_number': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Phone Number'
            }),

'message': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 6,
                'placeholder': 'List the products you need, estimated quantities, and any technical specifications...'
            }),
        }

    def clean_website(self):
        if self.cleaned_data.get('website'):
            raise forms.ValidationError(
                'Honeypot field should be left empty.'
            )
        return self.cleaned_data.get('website')


class ContactMessageForm(forms.ModelForm):

    # Honeypot anti-spam field - never visible to human users.
    website = forms.CharField(
        required=False,
        label='',
        widget=forms.TextInput(attrs={
            'class': 'hp-field',
            'tabindex': '-1',
            'autocomplete': 'off',
            'aria-hidden': 'true',
        }),
    )

    class Meta:

        model = ContactMessage

        fields = [
            'full_name',
            'email',
            'subject',
            'message',
        ]

        widgets = {

            'full_name': forms.TextInput(
                attrs={
                    'class': 'form-control',
                    'placeholder': 'Your Name',
                }
            ),

            'email': forms.EmailInput(
                attrs={
                    'class': 'form-control',
                    'placeholder': 'Email Address',
                }
            ),

            'subject': forms.TextInput(
                attrs={
                    'class': 'form-control',
                    'placeholder': 'Subject',
                }
            ),

            'message': forms.Textarea(
                attrs={
                    'class': 'form-control',
                    'placeholder': 'Your Message',
                    'rows': 6,
                }
            ),
        }

    def clean_website(self):
        if self.cleaned_data.get('website'):
            raise forms.ValidationError(
                'Honeypot field should be left empty.'
            )
        return self.cleaned_data.get('website')