from django.contrib import admin

from .models import Event, Issue


@admin.register(Issue)
class IssueAdmin(admin.ModelAdmin):
    list_display = ("title", "project", "level", "status", "times_seen", "last_seen")
    list_filter = ("status", "level", "project")
    search_fields = ("title", "culprit", "fingerprint")
    readonly_fields = ("fingerprint", "first_seen", "last_seen", "times_seen")
    ordering = ("-last_seen",)
    list_select_related = ("project__organization",)


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ("event_id", "project", "issue", "level", "environment", "timestamp")
    list_filter = ("level", "environment", "project")
    search_fields = ("event_id", "message")
    readonly_fields = ("event_id", "received_at")
    ordering = ("-timestamp",)
    list_select_related = ("project__organization", "issue")