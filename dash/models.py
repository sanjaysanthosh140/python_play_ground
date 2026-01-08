from django.db import models
from ckeditor.fields import RichTextField
from django.utils.text import slugify
from django.contrib.auth.models import AbstractUser
from django.utils.timezone import now
from datetime import timedelta

class Course(models.Model):
    title = models.CharField(max_length=200)

    slug = models.SlugField(unique=True, blank=True, null=True)

    priority = models.PositiveIntegerField(default=0, help_text="Lower value = higher priority")

    description = models.TextField(null=True)

    image = models.ImageField(upload_to='course_images/')

    fee = models.CharField(max_length=100, blank=True, null=True)

    admission_fee = models.CharField(max_length=100, blank=True, null=True)

    other_description = models.TextField(max_length=300, null=True, blank=True)

    course_time = models.CharField(max_length=200, null=True, blank=True)

    updated_at = models.DateTimeField(auto_now=True)

    created_at = models.DateTimeField(auto_now_add=True)  # New field for ordering
    # New fields for SEO purposes
    meta_title = models.CharField(max_length=255, blank=True, null=True, help_text="SEO meta title for the blog post")
    meta_description = models.TextField(blank=True, null=True, help_text="SEO meta discription for the blog post")
    alt_text = models.CharField(max_length=255, blank=True, null=True, help_text="SEO alt text for the blog post")
    meta_keywords = models.CharField(max_length=255, blank=True, null=True, help_text="SEO meta keywords for the blog post")
    canonical_url = models.URLField(blank=True, null=True, help_text="Optional canonical URL for this page")

    class Meta:
        verbose_name = "Course"
        verbose_name_plural = "Courses"
        ordering = ['priority', '-created_at']  # Default ordering


    def __str__(self):
        return self.title
    
    def save(self, *args, **kwargs):
        if not self.slug:  # Generate slug only if it doesn't exist
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)




class Blog(models.Model):

    class PinStatus(models.TextChoices):
        PINNED = 'pin', 'Pin'
        UNPINNED = 'unpin', 'Unpin'


    image = models.ImageField(upload_to='blog_images/')

    heading = models.CharField(max_length=255)

    description = models.TextField(blank=True, null=True)

    slug = models.SlugField(max_length=255, unique=True, editable=True, blank=True, null=True)  # Allow blank and null
    
    body = RichTextField()

    meta_title = models.CharField(max_length=255, blank=True, null=True, help_text="SEO meta title for the blog post")
    
    meta_description = models.TextField(blank=True, null=True, help_text="SEO meta description for the blog post")

    alt_text = models.CharField(max_length=255, blank=True, null=True, help_text="SEO Alt tag for the blog post")

    meta_keywords = models.CharField(max_length=255, blank=True, null=True, help_text="SEO keywords for the blog post")

    canonical_url = models.URLField(blank=True, null=True, help_text="Optional canonical URL for this page")

    published_at = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    category = models.CharField(max_length=255, blank=True, null=True)
    
    pinned = models.CharField(max_length=10, choices=PinStatus.choices, default=PinStatus.UNPINNED)


    def _str_(self):
        return f"{self.heading} (Created: {self.created_at.strftime('%Y-%m-%d %H:%M:%S')}) (Updated: {self.updated_at.strftime('%Y-%m-%d %H:%M:%S')})"

    def save(self, *args, **kwargs):
        if not self.slug:  # Generate slug only if it doesn't exist
            self.slug = slugify(self.heading)
        super().save(*args, **kwargs)

    # def get_absolute_url(self):
    #     return reverse('blog-details', args=[self.slug])



class RobotsTxt(models.Model):

    
    content = models.TextField(default='User-agent: *\nDisallow: /admin/\nAllow: /')

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return "Robots.txt Content"
    

class SeoWork(models.Model):
    PAGE_CHOICES = [
        ('home', 'Home'),
        ('about', 'About'),
        ('contact', 'Contact'),
        ('course', 'Course'),
        ('blog', 'Blog'),
        ('python', 'Python'),
        ('digital-marketing', 'Digital Marketing'),
        ('flutter', 'Flutter'),
        ('php', 'PHP'),
        ('ielts', 'IELTS'),
        ('german', 'German'),
        ('oet', 'OET'),
        ('pte', 'PTE'),
    ]

    page = models.CharField(max_length=50, choices=PAGE_CHOICES, unique=True)
    
    meta_title = models.CharField(max_length=255, blank=True, null=True)
   
    meta_description = models.TextField(blank=True, null=True)
    
    meta_keywords = models.TextField(blank=True, null=True)

    alt_text = models.CharField(max_length=255, blank=True, null=True)  

    google_analytics_code = models.TextField(
        blank=True,
        null=True,
        help_text="Paste the full Google Analytics script here"
    )

    canonical_url = models.URLField(blank=True, null=True, help_text="Optional canonical URL for this page")

    def __str__(self):
        return self.get_page_display()