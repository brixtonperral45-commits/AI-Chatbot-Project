from django.contrib import admin
from django.db.models import Count
from django.utils.html import format_html
from .models import FAQ, Category, FAQAttachment


class FAQAttachmentInline(admin.TabularInline):
    """Inline attachments for FAQs"""
    model = FAQAttachment
    extra = 0
    readonly_fields = ('uploaded_at', 'file_size_display')
    fields = ('file', 'description', 'uploaded_at', 'file_size_display')

    def file_size_display(self, obj):
        """Display file size in human readable format"""
        if obj.file and obj.file.size:
            size = obj.file.size
            for unit in ['B', 'KB', 'MB', 'GB']:
                if size < 1024.0:
                    return f"{size:.1f} {unit}"
                size /= 1024.0
        return "Unknown"
    file_size_display.short_description = "File Size"


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    """Admin for FAQ Category model"""
    list_display = ('name', 'order', 'is_active', 'faq_count', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('name', 'description')
    readonly_fields = ('created_at',)
    ordering = ('order', 'name')

    fieldsets = (
        ('Category Info', {
            'fields': ('name', 'description', 'order', 'is_active')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )

    def faq_count(self, obj):
        return obj.faq_set.filter(is_active=True).count()
    faq_count.short_description = 'Active FAQs'


@admin.register(FAQ)
class FAQAdmin(admin.ModelAdmin):
    """Admin for FAQ model"""
    list_display = ('question_preview', 'category', 'difficulty_level', 'is_active', 'views_count', 'helpfulness_score', 'created_at')
    list_filter = ('is_active', 'difficulty_level', 'category', 'created_at', 'updated_at')
    search_fields = ('question', 'answer', 'keywords')
    readonly_fields = ('created_at', 'updated_at', 'views_count', 'helpfulness_score', 'helpful_votes', 'total_votes')
    inlines = [FAQAttachmentInline]

    fieldsets = (
        ('Question & Answer', {
            'fields': ('question', 'answer')
        }),
        ('Categorization', {
            'fields': ('category', 'difficulty_level', 'keywords')
        }),
        ('Statistics', {
            'fields': ('views_count', 'helpfulness_score', 'helpful_votes', 'total_votes'),
            'classes': ('collapse',),
        }),
        ('Management', {
            'fields': ('is_active', 'created_by', 'updated_by')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )

    def question_preview(self, obj):
        return obj.question[:50] + '...' if len(obj.question) > 50 else obj.question
    question_preview.short_description = 'Question'

    def get_queryset(self, request):
        """Optimize queryset with annotations"""
        return super().get_queryset(request).select_related('category', 'created_by', 'updated_by')


@admin.register(FAQAttachment)
class FAQAttachmentAdmin(admin.ModelAdmin):
    """Admin for FAQAttachment model"""
    list_display = ('faq', 'file_name', 'file_size_display', 'uploaded_at')
    list_filter = ('uploaded_at',)
    search_fields = ('faq__question', 'description')
    readonly_fields = ('uploaded_at', 'file_size_display')

    def file_name(self, obj):
        return obj.file.name.split('/')[-1] if obj.file else 'No file'
    file_name.short_description = 'File Name'

    def file_size_display(self, obj):
        """Display file size in human readable format"""
        if obj.file and obj.file.size:
            size = obj.file.size
            for unit in ['B', 'KB', 'MB', 'GB']:
                if size < 1024.0:
                    return f"{size:.1f} {unit}"
                size /= 1024.0
        return "Unknown"
    file_size_display.short_description = "File Size"
