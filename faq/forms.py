from django import forms
from .models import FAQ, Category


class CategoryForm(forms.ModelForm):
    """Form for creating/editing FAQ categories"""

    class Meta:
        model = Category
        fields = ['name', 'description', 'order', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., Admissions, Academics, Student Services'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Brief description of this category'
            }),
            'order': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 0,
                'placeholder': 'Display order (lower numbers appear first)'
            }),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'})
        }


class FAQForm(forms.ModelForm):
    """Form for creating/editing FAQs"""

    class Meta:
        model = FAQ
        fields = [
            'question', 'answer', 'category', 'difficulty_level', 'keywords',
            'is_active'
        ]
        widgets = {
            'question': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter the frequently asked question'
            }),
            'answer': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 8,
                'placeholder': 'Provide a detailed answer to the question'
            }),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'difficulty_level': forms.Select(attrs={'class': 'form-select'}),
            'keywords': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Comma-separated keywords for search (e.g., admission, requirements, deadline)'
            }),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'})
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Filter active categories
        self.fields['category'].queryset = Category.objects.filter(is_active=True)

    def clean_keywords(self):
        """Clean and validate keywords"""
        keywords = self.cleaned_data.get('keywords', '')
        if keywords:
            # Split by comma, strip whitespace, remove duplicates
            keyword_list = [k.strip() for k in keywords.split(',') if k.strip()]
            # Remove duplicates while preserving order
            seen = set()
            unique_keywords = []
            for keyword in keyword_list:
                if keyword.lower() not in seen:
                    seen.add(keyword.lower())
                    unique_keywords.append(keyword)
            return ', '.join(unique_keywords)
        return keywords