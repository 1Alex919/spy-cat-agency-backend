from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import SpyCat, Mission, Target
from .serializers import (
    SpyCatSerializer,
    MissionSerializer,
    MissionDetailSerializer,
    TargetSerializer,
)


class SpyCatViewSet(viewsets.ModelViewSet):
    """
    CRUD endpoints for spy cats.
    Only salary is updatable after creation, as per requirements.
    """

    queryset = SpyCat.objects.all()
    serializer_class = SpyCatSerializer

    def get_serializer(self, *args, **kwargs):
        # Restrict update fields to salary only
        if self.action in {"update", "partial_update"}:
            kwargs.setdefault("partial", True)
        return super().get_serializer(*args, **kwargs)

    def update(self, request, *args, **kwargs):
        instance: SpyCat = self.get_object()
        serializer = self.get_serializer(
            instance,
            data={"salary": request.data.get("salary")},
            partial=True,
        )
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return Response(serializer.data)


class MissionViewSet(viewsets.ModelViewSet):
    """
    Manage missions and their targets.
    """

    queryset = Mission.objects.prefetch_related("targets", "cat").all()

    def get_serializer_class(self):
        if self.action in {"list", "retrieve"}:
            return MissionDetailSerializer
        return MissionSerializer

    @transaction.atomic
    @action(detail=True, methods=["post"], url_path="assign-cat")
    def assign_cat(self, request, pk=None):
        mission: Mission = self.get_object()
        if mission.is_completed:
            return Response(
                {"detail": "Cannot assign a cat to a completed mission."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        cat_id = request.data.get("cat_id")
        if not cat_id:
            return Response(
                {"detail": "cat_id is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        cat = get_object_or_404(SpyCat, pk=cat_id)
        # Ensure cat has no active mission
        existing_mission = getattr(cat, "mission", None)
        if existing_mission and not existing_mission.is_completed:
            return Response(
                {"detail": "This cat already has an active mission."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # If cat has a completed mission, clear it first to avoid unique constraint violation
        if existing_mission and existing_mission.is_completed:
            existing_mission.cat = None
            existing_mission.save(update_fields=["cat", "updated_at"])

        mission.cat = cat
        mission.save(update_fields=["cat", "updated_at"])
        serializer = MissionDetailSerializer(mission)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def destroy(self, request, *args, **kwargs):
        mission: Mission = self.get_object()
        if mission.cat is not None:
            return Response(
                {"detail": "Cannot delete a mission that is assigned to a cat."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return super().destroy(request, *args, **kwargs)


class TargetViewSet(
    mixins.UpdateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.ListModelMixin,
    viewsets.GenericViewSet,
):
    """
    Endpoints for updating targets (notes and completion state).
    Creation happens only through Mission creation.
    """

    queryset = Target.objects.select_related("mission").all()
    serializer_class = TargetSerializer

    def update(self, request, *args, **kwargs):
        instance: Target = self.get_object()
        mission: Mission = instance.mission

        if mission.is_completed:
            return Response(
                {"detail": "Cannot update target for a completed mission."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if instance.is_completed:
            # If already completed, only allow idempotent updates that don't change notes
            if "notes" in request.data and request.data["notes"] != instance.notes:
                return Response(
                    {"detail": "Notes cannot be updated on a completed target."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

        partial = kwargs.pop("partial", True)
        serializer = self.get_serializer(
            instance,
            data=request.data,
            partial=partial,
        )
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)

        # If all targets in a mission are now completed, mark mission as completed.
        if not mission.is_completed and mission.all_targets_completed:
            mission.is_completed = True
            mission.save(update_fields=["is_completed", "updated_at"])

        return Response(serializer.data)

