from django.contrib import admin
from django.db.models import Count, Avg
from django.utils.html import format_html
from .models import ChatSession, Message, Feedback, ConversationRating


class MessageInline(admin.TabularInline):
    """Inline messages for chat sessions"""
    model = Message
    extra = 0
    readonly_fields = ('timestamp', 'sender', 'content')
    fields = ('timestamp', 'sender', 'content')
    ordering = ('timestamp',)
    show_change_link = True


class FeedbackInline(admin.TabularInline):
    """Inline feedback for messages"""
    model = Feedback
    extra = 0
    readonly_fields = ('created_at', 'feedback_type', 'rating', 'comment')
    fields = ('created_at', 'feedback_type', 'rating', 'comment')


@admin.register(ChatSession)
class ChatSessionAdmin(admin.ModelAdmin):
    """Admin for ChatSession model"""
    list_display = ('user', 'session_id', 'status', 'started_at', 'ended_at', 'message_count', 'duration', 'average_rating')
    list_filter = ('status', 'started_at', 'ended_at')
    search_fields = ('user__username', 'user__first_name', 'user__last_name', 'session_id')
    readonly_fields = ('started_at', 'last_activity')
    inlines = [MessageInline]

    fieldsets = (
        ('Session Info', {
            'fields': ('user', 'session_id', 'status')
        }),
        ('Timestamps', {
            'fields': ('started_at', 'last_activity', 'ended_at'),
            'classes': ('collapse',),
        }),
    )

    def message_count(self, obj):
        return obj.messages.count()
    message_count.short_description = 'Messages'

    def duration(self, obj):
        if obj.ended_at and obj.started_at:
            duration = obj.ended_at - obj.started_at
            return f"{duration.total_seconds() / 60:.1f} min"
        elif obj.status == 'active' and obj.last_activity:
            duration = obj.last_activity - obj.started_at
            return f"{duration.total_seconds() / 60:.1f} min (active)"
        return "N/A"
    duration.short_description = 'Duration'

    def average_rating(self, obj):
        avg_rating = ConversationRating.objects.filter(session=obj).aggregate(Avg('overall_rating'))['overall_rating__avg']
        return f"{avg_rating:.1f}" if avg_rating else "N/A"
    average_rating.short_description = 'Avg Rating'


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    """Admin for Message model"""
    list_display = ('session', 'sender', 'content_preview', 'timestamp', 'is_edited', 'has_feedback')
    list_filter = ('sender', 'timestamp', 'is_edited')
    search_fields = ('content', 'session__user__username', 'session__session_id')
    readonly_fields = ('timestamp',)
    inlines = [FeedbackInline]

    fieldsets = (
        ('Message Info', {
            'fields': ('session', 'sender', 'content', 'is_edited')
        }),
        ('Timestamps', {
            'fields': ('timestamp',),
            'classes': ('collapse',),
        }),
    )

    def content_preview(self, obj):
        return obj.content[:50] + '...' if len(obj.content) > 50 else obj.content
    content_preview.short_description = 'Content'

    def has_feedback(self, obj):
        return hasattr(obj, 'feedback')
    has_feedback.boolean = True
    has_feedback.short_description = 'Has Feedback'


@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    """Admin for Feedback model"""
    list_display = ('message_preview', 'user', 'feedback_type', 'rating', 'comment_preview', 'created_at')
    list_filter = ('feedback_type', 'rating', 'created_at')
    search_fields = ('message__content', 'comment', 'message__session__user__username')
    readonly_fields = ('created_at',)

    def message_preview(self, obj):
        return obj.message.content[:30] + '...' if len(obj.message.content) > 30 else obj.message.content
    message_preview.short_description = 'Message'

    def user(self, obj):
        return obj.message.session.user
    user.short_description = 'User'

    def comment_preview(self, obj):
        return obj.comment[:30] + '...' if len(obj.comment) > 30 else obj.comment
    comment_preview.short_description = 'Comment'


@admin.register(ConversationRating)
class ConversationRatingAdmin(admin.ModelAdmin):
    """Admin for ConversationRating model"""
    list_display = ('session', 'user', 'overall_rating', 'comment_preview', 'created_at')
    list_filter = ('overall_rating', 'created_at')
    search_fields = ('session__user__username', 'comment', 'session__session_id')
    readonly_fields = ('created_at',)

    def user(self, obj):
        return obj.session.user
    user.short_description = 'User'

    def comment_preview(self, obj):
        return obj.comment[:50] + '...' if len(obj.comment) > 50 else obj.comment
    comment_preview.short_description = 'Comment'
