from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

class UserProfile(models.Model):
    USER_TYPES = [
        ('student', 'Student'),
        ('teacher', 'Teacher'),
        ('staff', 'Staff'),
        ('admin', 'Administrator'),
    ]

    THEME_CHOICES = [
        ('light', 'Light'),
        ('dark', 'Dark'),
        ('auto', 'Auto (System)'),
    ]

    LANGUAGE_CHOICES = [
        ('en', 'English'),
        ('fil', 'Filipino'),
        ('es', 'Spanish'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='userprofile')
    user_type = models.CharField(max_length=20, choices=USER_TYPES, default='student')
    student_id = models.CharField(max_length=50, blank=True, null=True)
    grade_level = models.CharField(max_length=20, blank=True, null=True)
    section = models.CharField(max_length=50, blank=True, null=True)
    phone_number = models.CharField(max_length=20, blank=True, null=True)
    profile_picture = models.ImageField(upload_to='profile_pics/', blank=True, null=True)
    date_of_birth = models.DateField(blank=True, null=True)
    
    # New settings fields
    theme = models.CharField(max_length=10, choices=THEME_CHOICES, default='light')
    language = models.CharField(max_length=10, choices=LANGUAGE_CHOICES, default='en')
    
    # Privacy settings
    profile_visibility = models.CharField(
        max_length=20,
        choices=[('public', 'Public'), ('private', 'Private'), ('friends', 'Friends Only')],
        default='private'
    )
    show_activity_status = models.BooleanField(default=False)
    allow_messages = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username}'s Profile"


class NotificationSettings(models.Model):
    """Settings for notifications per user"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='notification_settings')
    
    # Email notifications
    email_chat_messages = models.BooleanField(default=True, help_text="Receive emails for new chat messages")
    email_faq_updates = models.BooleanField(default=True, help_text="Receive emails for FAQ updates")
    email_system_alerts = models.BooleanField(default=True, help_text="Receive system alerts and maintenance notices")
    email_weekly_summary = models.BooleanField(default=False, help_text="Receive weekly activity summary")
    
    # Push notifications (in-app)
    push_messages = models.BooleanField(default=True)
    push_reminders = models.BooleanField(default=True)
    push_updates = models.BooleanField(default=True)
    
    # Frequency settings
    NOTIFICATION_FREQUENCY = [
        ('instant', 'Instant'),
        ('hourly', 'Hourly Digest'),
        ('daily', 'Daily Digest'),
        ('weekly', 'Weekly Digest'),
    ]
    notification_frequency = models.CharField(
        max_length=20,
        choices=NOTIFICATION_FREQUENCY,
        default='instant'
    )
    
    # Quiet hours
    enable_quiet_hours = models.BooleanField(default=False)
    quiet_hours_start = models.TimeField(null=True, blank=True, help_text="Start time for quiet hours (HH:MM)")
    quiet_hours_end = models.TimeField(null=True, blank=True, help_text="End time for quiet hours (HH:MM)")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username}'s Notification Settings"

    class Meta:
        verbose_name_plural = "Notification Settings"


class ApplicationSettings(models.Model):
    """Global application settings"""
    SITE_CHOICES = [
        ('maintenance', 'Under Maintenance'),
        ('active', 'Active'),
        ('limited', 'Limited Access'),
    ]
    
    site_name = models.CharField(max_length=100, default='PCDS Chatbot')
    site_status = models.CharField(
        max_length=20,
        choices=SITE_CHOICES,
        default='active',
        help_text='Overall site status'
    )
    maintenance_message = models.TextField(
        blank=True,
        null=True,
        help_text='Message displayed when site is under maintenance'
    )
    
    # AI/Chatbot settings
    chatbot_model = models.CharField(max_length=100, default='llama2')
    max_context_length = models.IntegerField(default=2048)
    temperature = models.FloatField(default=0.7, help_text='Controls randomness in responses (0-1)')
    
    # Rate limiting
    enable_rate_limiting = models.BooleanField(default=True)
    messages_per_hour = models.IntegerField(default=100)
    
    # Security
    require_email_verification = models.BooleanField(default=True)
    enable_two_factor_auth = models.BooleanField(default=False)
    session_timeout_minutes = models.IntegerField(default=30)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Application Settings ({self.site_name})"

    class Meta:
        verbose_name_plural = "Application Settings"

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance)
        NotificationSettings.objects.get_or_create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    if hasattr(instance, 'userprofile'):
        instance.userprofile.save()
    if hasattr(instance, 'notification_settings'):
        instance.notification_settings.save()
