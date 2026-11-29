import hashlib

from django.db import transaction
from django.db.models import F
from django.db.models.functions import Greatest
from django.utils import timezone

from .models import Event, Issue


def _app_frames(exception):
    """Mümkünse sadece bizim kodumuza ait frame'leri döndürür."""
    frames = exception.get("stacktrace", [])
    in_app = [frame for frame in frames if frame.get("in_app")]
    return in_app or frames


def compute_fingerprint(data):
    exception = data.get("exception")
    if exception:
        parts = [exception["type"]]
        for frame in _app_frames(exception):
            parts.append(f'{frame["filename"]}:{frame["function"]}')
    else:
        parts = [data["message"]]
    raw = "|".join(parts)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def build_title(data):
    exception = data.get("exception")
    if exception:
        if exception["value"]:
            title = f'{exception["type"]}: {exception["value"]}'
        else:
            title = exception["type"]
    else:
        title = data["message"].splitlines()[0]
    return title[:255]


def build_culprit(data):
    exception = data.get("exception")
    if not exception:
        return ""
    frames = _app_frames(exception)
    if not frames:
        return ""
    last = frames[-1]
    return f'{last["filename"]} in {last["function"]}'[:255]


@transaction.atomic
def save_event(project, data):
    # Aynı olay ikinci kez gelirse yeniden kaydetme
    event_id = data.get("event_id")
    if event_id:
        existing = Event.objects.filter(event_id=event_id).first()
        if existing:
            return existing

    timestamp = data.get("timestamp") or timezone.now()
    fingerprint = compute_fingerprint(data)

    issue, created = Issue.objects.get_or_create(
        project=project,
        fingerprint=fingerprint,
        defaults={
            "title": build_title(data),
            "culprit": build_culprit(data),
            "level": data["level"],
            "first_seen": timestamp,
            "last_seen": timestamp,
        },
    )

    if not created:
        updates = {
            "times_seen": F("times_seen") + 1,
            "last_seen": Greatest(F("last_seen"), timestamp),
        }
        # Çözüldü denmiş bir hata tekrar geldiyse yeniden aç (regression)
        if issue.status == Issue.Status.RESOLVED:
            updates["status"] = Issue.Status.UNRESOLVED
        Issue.objects.filter(pk=issue.pk).update(**updates)

    event_fields = {
        "project": project,
        "issue": issue,
        "timestamp": timestamp,
        "level": data["level"],
        "platform": data["platform"],
        "environment": data["environment"],
        "release": data["release"],
        "message": data["message"],
        "data": {
            "exception": data.get("exception"),
            "breadcrumbs": data["breadcrumbs"],
            "tags": data["tags"],
            "user": data["user"],
        },
    }
    if event_id:
        event_fields["event_id"] = event_id
    return Event.objects.create(**event_fields)