from rest_framework import serializers

from events.models import Level


class FrameSerializer(serializers.Serializer):
    """Stack trace'teki tek bir satır."""
    filename = serializers.CharField(max_length=500)
    function = serializers.CharField(max_length=255)
    lineno = serializers.IntegerField(required=False, min_value=0)
    in_app = serializers.BooleanField(default=True)
    pre_context = serializers.ListField(
        child=serializers.CharField(allow_blank=True, trim_whitespace=False),
        required=False,
    )
    context_line = serializers.CharField(required=False, allow_blank=True, trim_whitespace=False)
    post_context = serializers.ListField(
        child=serializers.CharField(allow_blank=True, trim_whitespace=False),
        required=False,
    )


class ExceptionSerializer(serializers.Serializer):
    type = serializers.CharField(max_length=255)
    value = serializers.CharField(allow_blank=True, default="")
    stacktrace = FrameSerializer(many=True, default=list)


class EventSerializer(serializers.Serializer):
    event_id = serializers.UUIDField(required=False)
    timestamp = serializers.DateTimeField(required=False)
    level = serializers.ChoiceField(choices=Level.choices, default=Level.ERROR)
    platform = serializers.CharField(max_length=20)
    environment = serializers.CharField(max_length=50, allow_blank=True, default="")
    release = serializers.CharField(max_length=100, allow_blank=True, default="")
    message = serializers.CharField(allow_blank=True, default="")
    exception = ExceptionSerializer(required=False)
    breadcrumbs = serializers.ListField(child=serializers.DictField(), default=list)
    tags = serializers.DictField(child=serializers.CharField(), default=dict)
    user = serializers.DictField(default=dict)

    def validate(self, attrs):
        if not attrs.get("message") and not attrs.get("exception"):
            raise serializers.ValidationError(
                "Olayda en az 'message' veya 'exception' alanı olmalı."
            )
        return attrs