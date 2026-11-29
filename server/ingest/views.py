import secrets

from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from events.services import save_event
from projects.models import Project

from .serializers import EventSerializer

KEY_HEADER = "X-HataMerkezi-Key"


def authenticate_project(request, project_id):
    key = request.headers.get(KEY_HEADER, "")
    project = Project.objects.filter(pk=project_id, is_active=True).first()
    if project is None:
        return None
    if not secrets.compare_digest(project.public_key.encode(), key.encode()):
        return None
    return project


class EventIngestView(APIView):
    authentication_classes = []
    permission_classes = []

    def post(self, request, project_id):
        project = authenticate_project(request, project_id)
        if project is None:
            return Response(
                {"detail": "Geçersiz proje veya anahtar."},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        serializer = EventSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        event = save_event(project, serializer.validated_data)
        return Response({"id": str(event.event_id)}, status=status.HTTP_202_ACCEPTED)