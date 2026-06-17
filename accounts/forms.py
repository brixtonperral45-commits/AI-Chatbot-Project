from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm, PasswordChangeForm
from django.contrib.auth.models import User
from .models import UserProfile, NotificationSettings, ApplicationSettings


class UserRegistrationForm(UserCreationForm):
    """Form for user registration"""
    email = forms.EmailField(required=True, help_text="Required. Enter a valid email address.")
    first_name = forms.CharField(max_length=30, required=True, help_text="Required.")
    last_name = forms.CharField(max_length=30, required=True, help_text="Required.")

    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'password1', 'password2')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Add Bootstrap classes and placeholders
        for field_name, field in self.fields.items():
            field.widget.attrs.update({
                'class': 'form-control',
                'placeholder': field.label
            })

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("A user with this email already exists.")
        return email


class LoginForm(AuthenticationForm):
    """Custom login form with Bootstrap styling"""
    username = forms.CharField(
        max_length=254,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Username or Email',
            'autocomplete': 'username'
        }),
        help_text=None
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Password',
            'autocomplete': 'current-password'
        }),
        help_text=None
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Ensure fields are marked as required
        for field in self.fields.values():
            field.required = True


class UserProfileForm(forms.ModelForm):
    """Form for updating user profile"""

    class Meta:
        model = UserProfile
        fields = [
            'user_type', 'student_id', 'grade_level', 'section',
            'phone_number', 'profile_picture', 'date_of_birth'
        ]
        widgets = {
            'user_type': forms.Select(attrs={'class': 'form-select'}),
            'student_id': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., 2021-00123'
            }),
            'grade_level': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., Grade 12, College Level'
            }),
            'section': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., STEM-1, ABM-A'
            }),
            'phone_number': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '+63 9XX XXX XXXX'
            }),
            'profile_picture': forms.FileInput(attrs={'class': 'form-control'}),
            'date_of_birth': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            })
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Make certain fields required based on user type
        if self.instance and self.instance.pk:
            if self.instance.user_type == 'student':
                self.fields['student_id'].required = True
                self.fields['grade_level'].required = True

    def clean(self):
        cleaned_data = super().clean()
        user_type = cleaned_data.get('user_type')

        if user_type == 'student':
            if not cleaned_data.get('student_id'):
                raise forms.ValidationError("Student ID is required for students.")
            if not cleaned_data.get('grade_level'):
                raise forms.ValidationError("Grade level is required for students.")

        return cleaned_data


class PreferencesForm(forms.ModelForm):
    """Form for user preferences (theme, language, privacy)"""
    
    class Meta:
        model = UserProfile
        fields = ['theme', 'language', 'profile_visibility', 'show_activity_status', 'allow_messages']
        widgets = {
            'theme': forms.RadioSelect(attrs={'class': 'form-check-input'}),
            'language': forms.Select(attrs={'class': 'form-select'}),
            'profile_visibility': forms.Select(attrs={'class': 'form-select'}),
            'show_activity_status': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'allow_messages': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class NotificationSettingsForm(forms.ModelForm):
    """Form for notification preferences"""
    
    class Meta:
        model = NotificationSettings
        fields = [
            'email_chat_messages', 'email_faq_updates', 'email_system_alerts', 'email_weekly_summary',
            'push_messages', 'push_reminders', 'push_updates',
            'notification_frequency',
            'enable_quiet_hours', 'quiet_hours_start', 'quiet_hours_end'
        ]
        widgets = {
            'email_chat_messages': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'email_faq_updates': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'email_system_alerts': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'email_weekly_summary': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'push_messages': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'push_reminders': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'push_updates': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'notification_frequency': forms.RadioSelect(attrs={'class': 'form-check-input'}),
            'enable_quiet_hours': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'quiet_hours_start': forms.TimeInput(attrs={
                'class': 'form-control',
                'type': 'time'
            }),
            'quiet_hours_end': forms.TimeInput(attrs={
                'class': 'form-control',
                'type': 'time'
            }),
        }


class PasswordChangeFormCustom(PasswordChangeForm):
    """Custom password change form with Bootstrap styling"""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({'class': 'form-control'})


class UserDetailsForm(forms.ModelForm):
    """Form for updating basic user details"""
    first_name = forms.CharField(max_length=30, required=True)
    last_name = forms.CharField(max_length=30, required=True)
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({'class': 'form-control'})

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("This email is already in use.")
        return email