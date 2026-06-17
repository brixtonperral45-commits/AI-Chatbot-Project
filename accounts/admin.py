from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User
from .models import UserProfile, NotificationSettings, ApplicationSettings


class UserProfileInline(admin.StackedInline):
    """Inline admin for UserProfile"""
    model = UserProfile
    can_delete = False
    verbose_name_plural = 'Profile'
    fk_name = 'user'


class NotificationSettingsInline(admin.StackedInline):
    """Inline admin for NotificationSettings"""
    model = NotificationSettings
    can_delete = False
    verbose_name_plural = 'Notification Settings'
    fk_name = 'user'


class CustomUserAdmin(UserAdmin):
    """Custom User admin with profile inline"""
    inlines = (UserProfileInline, NotificationSettingsInline)

    list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff', 'get_user_type', 'get_student_id')
    list_filter = ('is_staff', 'is_superuser', 'is_active', 'date_joined')
    search_fields = ('username', 'first_name', 'last_name', 'email', 'userprofile__student_id')

    def get_user_type(self, obj):
        return obj.userprofile.user_type.title() if hasattr(obj, 'userprofile') else 'No Profile'
    get_user_type.short_description = 'User Type'
    get_user_type.admin_order_field = 'userprofile__user_type'

    def get_student_id(self, obj):
        return obj.userprofile.student_id if hasattr(obj, 'userprofile') else ''
    get_student_id.short_description = 'Student ID'
    get_student_id.admin_order_field = 'userprofile__student_id'

    def get_inline_instances(self, request, obj=None):
        if not obj:
            return list()
        return super().get_inline_instances(request, obj)


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    """Admin for UserProfile model"""
    list_display = ('user', 'user_type', 'student_id', 'grade_level', 'section', 'phone_number', 'theme', 'language')
    list_filter = ('user_type', 'grade_level', 'section', 'theme', 'language', 'profile_visibility')
    search_fields = ('user__username', 'user__first_name', 'user__last_name', 'student_id', 'phone_number')
    readonly_fields = ('created_at', 'updated_at')

    fieldsets = (
        ('User Information', {
            'fields': ('user', 'user_type')
        }),
        ('Student Information', {
            'fields': ('student_id', 'grade_level', 'section'),
            'classes': ('collapse',),
        }),
        ('Contact Information', {
            'fields': ('phone_number', 'date_of_birth', 'profile_picture')
        }),
        ('Preferences', {
            'fields': ('theme', 'language'),
        }),
        ('Privacy Settings', {
            'fields': ('profile_visibility', 'show_activity_status', 'allow_messages'),
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )


@admin.register(NotificationSettings)
class NotificationSettingsAdmin(admin.ModelAdmin):
    """Admin for NotificationSettings model"""
    list_display = ('user', 'email_chat_messages', 'push_messages', 'notification_frequency', 'enable_quiet_hours')
    list_filter = ('notification_frequency', 'enable_quiet_hours', 'email_chat_messages', 'push_messages')
    search_fields = ('user__username', 'user__email')
    readonly_fields = ('created_at', 'updated_at')

    fieldsets = (
        ('User', {
            'fields': ('user',)
        }),
        ('Email Notifications', {
            'fields': ('email_chat_messages', 'email_faq_updates', 'email_system_alerts', 'email_weekly_summary'),
        }),
        ('Push Notifications', {
            'fields': ('push_messages', 'push_reminders', 'push_updates'),
        }),
        ('Notification Frequency', {
            'fields': ('notification_frequency',),
        }),
        ('Quiet Hours', {
            'fields': ('enable_quiet_hours', 'quiet_hours_start', 'quiet_hours_end'),
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )


@admin.register(ApplicationSettings)
class ApplicationSettingsAdmin(admin.ModelAdmin):
    """Admin for ApplicationSettings model"""
    list_display = ('site_name', 'site_status', 'chatbot_model', 'enable_rate_limiting', 'require_email_verification')
    list_filter = ('site_status', 'enable_rate_limiting', 'require_email_verification', 'enable_two_factor_auth')
    readonly_fields = ('created_at', 'updated_at')

    fieldsets = (
        ('Site Information', {
            'fields': ('site_name', 'site_status', 'maintenance_message'),
        }),
        ('Chatbot/AI Settings', {
            'fields': ('chatbot_model', 'max_context_length', 'temperature'),
        }),
        ('Rate Limiting', {
            'fields': ('enable_rate_limiting', 'messages_per_hour'),
        }),
        ('Security', {
            'fields': ('require_email_verification', 'enable_two_factor_auth', 'session_timeout_minutes'),
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )

    def has_add_permission(self, request):
        # Allow only one instance of ApplicationSettings
        return not ApplicationSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        # Prevent deletion of ApplicationSettings
        return False


# Unregister the default User admin and register our custom one
admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)
