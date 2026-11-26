import uuid
from projects.models import Project
from django.db import models

# Create your models here.


class Level(models.TextChoices):
    DEBUG = "debug", "Debug"
    INFO = "info", "Bilgi"
    WARNING = "warning", "Uyarı"
    ERROR = "error", "Hata"
    FATAL = "fatal", "Kritik"
    
class Issue(models.Model):
    class Status(models.TextChoices):
        UNRESOLVED = "unresolved", "Çözülmedi"
        RESOLVED = "resolved", "Çözüldü"
        IGNORED = "ignored", "Yok sayıldı"

    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name="issues",
    )
    fingerprint = models.CharField(max_length=64)
    title = models.CharField("Başlık", max_length=255)
    culprit = models.CharField("Kaynak", max_length=255, blank=True)
    level = models.CharField(max_length=10, choices=Level.choices, default=Level.ERROR)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.UNRESOLVED)
    first_seen = models.DateTimeField()
    last_seen = models.DateTimeField()
    times_seen = models.PositiveIntegerField(default=1)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["project", "fingerprint"],
                name="unique_issue_fingerprint_per_project",
            )
        ]
        indexes = [
            models.Index(fields=["project", "status", "-last_seen"]),
        ]

    def __str__(self):
        return self.title


class Event(models.Model):
    event_id = models.UUIDField(unique=True, default=uuid.uuid4)
    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name="events",
    )
    issue = models.ForeignKey(
        Issue,
        on_delete=models.CASCADE,
        related_name="events",
        null=True,
        blank=True,
    )
    timestamp = models.DateTimeField()
    received_at = models.DateTimeField(auto_now_add=True)
    level = models.CharField(max_length=10, choices=Level.choices, default=Level.ERROR)
    platform = models.CharField(max_length=20)
    environment = models.CharField(max_length=50, blank=True)
    release = models.CharField(max_length=100, blank=True)
    message = models.TextField(blank=True)
    data = models.JSONField(default=dict)

    class Meta:
        indexes = [
            models.Index(fields=["issue", "-timestamp"]),
        ]

    def __str__(self):
        return str(self.event_id)