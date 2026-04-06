from django.db import models
from django.utils.text import slugify

class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=120, unique=True, blank=True)
    description = models.TextField(blank=True, null=True)
    icon = models.CharField(max_length=50, blank=True, null=True, help_text="FontAwesome icon class")
    order = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Categories"
        ordering = ['order', 'name']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

class FAQ(models.Model):
    DIFFICULTY_LEVELS = [
        ('beginner', 'Beginner'),
        ('intermediate', 'Intermediate'),
        ('advanced', 'Advanced'),
    ]

    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='faqs')
    question = models.CharField(max_length=500)
    answer = models.TextField()
    keywords = models.CharField(max_length=500, help_text="Comma-separated keywords for matching")
    difficulty_level = models.CharField(max_length=20, choices=DIFFICULTY_LEVELS, default='beginner')
    related_links = models.TextField(blank=True, null=True, help_text="JSON array of related links")
    views_count = models.IntegerField(default=0)
    helpful_count = models.IntegerField(default=0)
    not_helpful_count = models.IntegerField(default=0)
    is_featured = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-is_featured', '-views_count']
        indexes = [
            models.Index(fields=['question']),
            models.Index(fields=['keywords']),
        ]

    def __str__(self):
        return self.question

    @property
    def helpfulness_score(self):
        """Calculate helpfulness score as percentage of helpful votes"""
        total = self.helpful_count + self.not_helpful_count
        return (self.helpful_count / total * 100) if total > 0 else 0

    @property
    def helpful_votes(self):
        """Alias for helpful_count"""
        return self.helpful_count

    @property
    def total_votes(self):
        """Total number of votes"""
        return self.helpful_count + self.not_helpful_count

    def update_helpfulness(self, is_helpful):
        if is_helpful:
            self.helpful_count += 1
        else:
            self.not_helpful_count += 1
        self.save()

    def increment_views(self):
        """Increment the FAQ views count."""
        self.views_count = models.F('views_count') + 1
        self.save(update_fields=['views_count'])
        # Refresh from DB to ensure current value after F expression
        self.refresh_from_db(fields=['views_count'])

class FAQAttachment(models.Model):
    faq = models.ForeignKey(FAQ, on_delete=models.CASCADE, related_name='attachments')
    title = models.CharField(max_length=200)
    file = models.FileField(upload_to='faq_attachments/')
    file_type = models.CharField(max_length=50, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title