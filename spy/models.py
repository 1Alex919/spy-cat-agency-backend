from django.db import models
from django.utils import timezone


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(default=timezone.now, editable=False)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class SpyCat(TimeStampedModel):
    name = models.CharField(max_length=255)
    years_of_experience = models.PositiveIntegerField()
    breed = models.CharField(max_length=255)
    salary = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        ordering = ["name"]

    def __str__(self) -> str:
        return f"{self.name} ({self.breed})"


class Mission(TimeStampedModel):
    cat = models.OneToOneField(
        SpyCat,
        related_name="mission",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        help_text="A cat can have at most one active mission at a time.",
    )
    is_completed = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"Mission #{self.pk} - {'completed' if self.is_completed else 'active'}"

    @property
    def all_targets_completed(self) -> bool:
        targets = self.targets.all()
        return targets.exists() and all(t.is_completed for t in targets)


class Target(TimeStampedModel):
    mission = models.ForeignKey(
        Mission,
        related_name="targets",
        on_delete=models.CASCADE,
    )
    name = models.CharField(max_length=255)
    country = models.CharField(max_length=128)
    notes = models.TextField(blank=True)
    is_completed = models.BooleanField(default=False)

    class Meta:
        unique_together = ("mission", "name")
        ordering = ["mission_id", "id"]

    def __str__(self) -> str:
        return f"Target {self.name} ({self.country})"
