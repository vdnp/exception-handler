import secrets
from django.conf import settings
from django.db import models

# Create your models here.


def generate_key():
    return secrets.token_hex(16)

class Organization(models.Model):
    name = models.CharField('Ad', max_length=100)
    slug = models.SlugField(unique=True)
    members = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name='organizations', blank=True)
    created_at= models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class Project(models.Model):
    class Platform(models.TextChoices):
        PYTHON = "python", "Python"
        JAVASCRIPT = "javascript", "JavaScript"
        OTHER = "other", "Diğer"

    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='projects')
    name = models.CharField('Ad', max_length=100)
    slug = models.SlugField()
    platform = models.CharField(max_length=20, choices=Platform.choices, default=Platform.PYTHON)
    public_key = models.CharField(max_length=32, default=generate_key, unique=True, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['organization', 'slug'], name='unique_project_per_organization')
        ]

    def __str__(self):
        return f"{self.organization.name} - {self.name}"