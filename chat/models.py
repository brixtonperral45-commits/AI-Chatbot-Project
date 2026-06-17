from django.conf import settings
from django.db import models
from django.utils import timezone


class ChatSession(models.Model):
    SESSION_STATUS = [
        ('active', 'Active'),
        ('ended', 'Ended'),
        ('expired', 'Expired'),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='chat_sessions', null=True, blank=True)
    session_id = models.CharField(max_length=100, unique=True, default='temp-session')
    title = models.CharField(max_length=100, default='New Chat', blank=True)
    status = models.CharField(max_length=20, choices=SESSION_STATUS, default='active')
    started_at = models.DateTimeField(auto_now_add=True)
    ended_at = models.DateTimeField(null=True, blank=True)
    last_activity = models.DateTimeField(auto_now=True)
    total_messages = models.IntegerField(default=0)

    class Meta:
        ordering = ['-started_at']

    def __str__(self):
        username = self.user.username if self.user else "Anonymous"
        return f"Session {self.session_id} - {username}"

    def end_session(self):
        self.status = 'ended'
        self.ended_at = timezone.now()
        self.save()

    def add_message(self):
        self.total_messages += 1
        self.save()

    def update_activity(self):
        """Update the last activity timestamp"""
        from django.utils import timezone
        self.last_activity = timezone.now()
        self.save(update_fields=['last_activity'])


class Message(models.Model):
    SENDER_CHOICES = [
        ('user', 'User'),
        ('bot', 'Bot'),
    ]

    session = models.ForeignKey(ChatSession, on_delete=models.CASCADE, related_name='messages')
    sender = models.CharField(max_length=10, choices=SENDER_CHOICES)
    content = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    is_edited = models.BooleanField(default=False)
    from_faq = models.BooleanField(default=False)
    confidence_score = models.FloatField(null=True, blank=True)
    
    # File upload support
    file = models.FileField(upload_to='chat_uploads/%Y/%m/%d/', null=True, blank=True)
    file_name = models.CharField(max_length=255, null=True, blank=True)
    file_type = models.CharField(max_length=100, null=True, blank=True)

    class Meta:
        ordering = ['timestamp']

    def __str__(self):
        return f"{self.sender} - {self.timestamp}"


class Feedback(models.Model):
    FEEDBACK_CHOICES = [
        ('helpful', 'Helpful'),
        ('not_helpful', 'Not Helpful'),
        ('partially_helpful', 'Partially Helpful'),
        ('incorrect', 'Incorrect'),
    ]

    message = models.OneToOneField(Message, on_delete=models.CASCADE, related_name='feedback')
    feedback_type = models.CharField(max_length=20, choices=FEEDBACK_CHOICES, default='helpful')
    comment = models.TextField(blank=True, null=True)
    rating = models.IntegerField(choices=[(i, i) for i in range(1, 6)], blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Feedback for Message {self.message.id}"


class ConversationRating(models.Model):
    session = models.ForeignKey(ChatSession, on_delete=models.CASCADE, related_name='ratings')
    overall_rating = models.IntegerField(choices=[(i, i) for i in range(1, 6)], default=5)
    comment = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['session']