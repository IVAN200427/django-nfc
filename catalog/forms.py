from django import forms

from .models import ContactMessage, QuoteInquiry


HONEYPOT_ATTRS = {
    'class': 'hp-field',
    'tabindex': '-1',
    'autocomplete': 'off',
    'aria-hidden': 'true',
    'aria-label': 'Leave this field empty',
}


class QuoteInquiryForm(forms.ModelForm):
    website = forms.CharField(
        required=False,
        label='',
        widget=forms.TextInput(attrs=HONEYPOT_ATTRS.copy()),
    )

    class Meta:
        model = QuoteInquiry
        fields = [
            'customer_name',
            'company_name',
            'email',
            'phone_number',
            'message',
        ]
        widgets = {
            'customer_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Your Name',
                'autocomplete': 'name',
                'aria-describedby': 'id_customer_name_help id_customer_name_errors',
            }),
            'company_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Company Name',
                'autocomplete': 'organization',
                'aria-describedby': 'id_company_name_help id_company_name_errors',
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Email Address',
                'autocomplete': 'email',
                'aria-describedby': 'id_email_help id_email_errors',
            }),
            'phone_number': forms.TelInput(attrs={
                'class': 'form-control',
                'placeholder': 'Phone Number',
                'autocomplete': 'tel',
                'inputmode': 'tel',
                'aria-describedby': 'id_phone_number_help id_phone_number_errors',
            }),
            'message': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 6,
                'placeholder': 'List the products you need, estimated quantities, and any technical specifications...',
                'aria-describedby': 'id_message_help id_message_errors',
            }),
        }
        error_messages = {
            'customer_name': {
                'required': 'Please enter your name.',
            },
            'company_name': {
                'required': 'Please enter your company name.',
            },
            'email': {
                'required': 'Please enter your email address.',
                'invalid': 'Please enter a valid email address.',
            },
            'phone_number': {
                'required': 'Please enter your phone number.',
            },
            'message': {
                'required': 'Please tell us what you need for the quote.',
            },
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for name, field in self.fields.items():
            if name == 'website':
                continue
            field.widget.attrs.setdefault('required', 'required')
            if self.is_bound and name in self.errors:
                field.widget.attrs['aria-invalid'] = 'true'

    def clean_website(self):
        if self.cleaned_data.get('website'):
            raise forms.ValidationError('Honeypot field should be left empty.')
        return self.cleaned_data.get('website')


class ContactMessageForm(forms.ModelForm):
    website = forms.CharField(
        required=False,
        label='',
        widget=forms.TextInput(attrs=HONEYPOT_ATTRS.copy()),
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
            'full_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Your Name',
                'autocomplete': 'name',
                'aria-describedby': 'id_full_name_help id_full_name_errors',
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Email Address',
                'autocomplete': 'email',
                'aria-describedby': 'id_email_help id_email_errors',
            }),
            'subject': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Subject',
                'autocomplete': 'off',
                'aria-describedby': 'id_subject_help id_subject_errors',
            }),
            'message': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Your Message',
                'rows': 6,
                'aria-describedby': 'id_message_help id_message_errors',
            }),
        }
        help_texts = {
            'full_name': 'We will use this name when we reply.',
            'email': 'We will only use this address to respond to your message.',
            'subject': 'A short summary of your enquiry.',
            'message': 'Include product names, quantities and any specifications.',
        }
        error_messages = {
            'full_name': {
                'required': 'Please enter your name.',
            },
            'email': {
                'required': 'Please enter your email address.',
                'invalid': 'Please enter a valid email address.',
            },
            'subject': {
                'required': 'Please enter a subject.',
            },
            'message': {
                'required': 'Please enter your message.',
            },
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for name, field in self.fields.items():
            if name == 'website':
                continue
            field.widget.attrs.setdefault('required', 'required')
            if self.is_bound and name in self.errors:
                field.widget.attrs['aria-invalid'] = 'true'

    def clean_website(self):
        if self.cleaned_data.get('website'):
            raise forms.ValidationError('Honeypot field should be left empty.')
        return self.cleaned_data.get('website')
