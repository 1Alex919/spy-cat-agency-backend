from typing import Any, Dict, List

import requests
from django.conf import settings
from django.db import transaction
from rest_framework import serializers

from .models import SpyCat, Mission, Target


class SpyCatSerializer(serializers.ModelSerializer):
    class Meta:
        model = SpyCat
        fields = ["id", "name", "years_of_experience", "breed", "salary", "created_at", "updated_at"]
        read_only_fields = ["id", "created_at", "updated_at"]

    def validate_breed(self, value: str) -> str:
        """
        Validate cat breed via TheCatAPI.
        """
        api_url = "https://api.thecatapi.com/v1/breeds/search"
        params = {"q": value}
        headers: Dict[str, str] = {}
        api_key = getattr(settings, "THE_CAT_API_KEY", None)
        if api_key:
            headers["x-api-key"] = api_key

        try:
            response = requests.get(api_url, params=params, headers=headers, timeout=5)
            response.raise_for_status()
        except requests.RequestException:
            raise serializers.ValidationError("Unable to validate breed with external service.")

        data: List[Dict[str, Any]] = response.json()
        if not data:
            raise serializers.ValidationError("Unknown cat breed.")

        # Accept if there is at least one match.
        return value


class TargetSerializer(serializers.ModelSerializer):
    class Meta:
        model = Target
        fields = ["id", "mission", "name", "country", "notes", "is_completed", "created_at", "updated_at"]
        read_only_fields = ["id", "mission", "created_at", "updated_at"]

    def validate(self, attrs: Dict[str, Any]) -> Dict[str, Any]:
        instance: Target | None = getattr(self, "instance", None)
        mission: Mission = instance.mission if instance is not None else self.context.get("mission")

        if instance and instance.is_completed:
            # Notes cannot be changed on completed targets.
            if "notes" in attrs and attrs["notes"] != instance.notes:
                raise serializers.ValidationError("Notes cannot be updated on a completed target.")

        if mission and mission.is_completed:
            raise serializers.ValidationError("Targets cannot be modified for a completed mission.")

        return attrs


class MissionTargetInputSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=255)
    country = serializers.CharField(max_length=128)
    notes = serializers.CharField(allow_blank=True, required=False)


class MissionSerializer(serializers.ModelSerializer):
    targets = MissionTargetInputSerializer(many=True, write_only=True)
    cat_id = serializers.PrimaryKeyRelatedField(
        queryset=SpyCat.objects.all(),
        source="cat",
        required=False,
        allow_null=True,
    )

    class Meta:
        model = Mission
        fields = ["id", "cat_id", "is_completed", "targets", "created_at", "updated_at"]
        read_only_fields = ["id", "is_completed", "created_at", "updated_at"]

    def validate(self, attrs: Dict[str, Any]) -> Dict[str, Any]:
        targets_data: List[Dict[str, Any]] = self.initial_data.get("targets") or []
        if not (1 <= len(targets_data) <= 3):
            raise serializers.ValidationError("A mission must contain between 1 and 3 targets.")
        return attrs

    @transaction.atomic
    def create(self, validated_data: Dict[str, Any]) -> Mission:
        targets_data = validated_data.pop("targets", [])
        mission = Mission.objects.create(**validated_data)
        for target_data in targets_data:
            Target.objects.create(mission=mission, **target_data)
        return mission


class MissionDetailSerializer(serializers.ModelSerializer):
    cat = SpyCatSerializer(read_only=True)
    targets = TargetSerializer(many=True, read_only=True)

    class Meta:
        model = Mission
        fields = ["id", "cat", "is_completed", "targets", "created_at", "updated_at"]
        read_only_fields = fields


