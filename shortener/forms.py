from django import forms
import re
from .models import ShortenedURL

class URLForm(forms.Form):
    original_url = forms.URLField(
        label='Enter Your Destination URL',
        max_length=2000,
        widget=forms.URLInput(attrs={
            'class': 'form-control',
            'id': 'longUrlInput',
            'placeholder': 'https://example.com/very/long/url...'
        })
    )

    custom_code = forms.CharField(
        label='Custom short code (optional)',
        max_length=10,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'id': 'customCodeField',
            'placeholder': 'e.g. myBrand13'
        })
    )

    def clean_custom_code(self):
        code = self.cleaned_data.get('custom_code', '').strip()

        if not code:
            return code
        
        if not re.match(r'^[a-zA-Z0-9_-]+$', code):
            raise forms.ValidationError(
                'only letters, numbers, hypens and underscores allowed.'
            )
        
        if len(code)<3:
            raise forms.ValidationError(
                'Custom code must be at least 3 characters.'
            )
        
        if ShortenedURL.objects.filter(short_code=code).exists():
            raise forms.ValidationError(
                f'"{code}" is already taken. Try another one.'
            )
        
        return code