from django.urls import path

from .views import EventIngestView

urlpatterns = [
    path("api/<int:project_id>/events/", EventIngestView.as_view(), name="event-ingest"),
]