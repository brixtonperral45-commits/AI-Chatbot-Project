from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User
from .models import UserProfile


class UserProfileInline(admin.StackedInline):
    """Inline admin for UserProfile"""
    model = UserProfile
    can_delete = False
    verbose_name_plural = 'Profile'
    fk_name = 'user'


class CustomUserAdmin(UserAdmin):
    """Custom User admin with profile inline"""
    inlines = (UserProfileInline,)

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
    list_display = ('user', 'user_type', 'student_id', 'grade_level', 'section', 'phone_number')
    list_filter = ('user_type', 'grade_level', 'section')
    search_fields = ('user__username', 'user__first_name', 'user__last_name', 'student_id', 'phone_number')
    readonly_fields = ('created_at', 'updated_at')

    fieldsets = (
        ('User Information', {
            'fields': ('user', 'user_type')
        }),
        ('Student Information', {
            'fields': ('student_id', 'year_level', 'course'),
            'classes': ('collapse',),
        }),
        ('Employee Information', {
            'fields': ('employee_id', 'department'),
            'classes': ('collapse',),
        }),
        ('Contact Information', {
            'fields': ('phone_number', 'bio', 'avatar')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )


# Unregister the default User admin and register our custom one
admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)
