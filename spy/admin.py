from django.contrib import admin

from .models import SpyCat, Mission, Target


@admin.register(SpyCat)
class SpyCatAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "breed", "years_of_experience", "salary")
    search_fields = ("name", "breed")


class TargetInline(admin.TabularInline):
    model = Target
    extra = 0
    readonly_fields = ("created_at", "updated_at")


@admin.register(Mission)
class MissionAdmin(admin.ModelAdmin):
    list_display = ("id", "cat", "is_completed", "created_at")
    list_filter = ("is_completed",)
    inlines = [TargetInline]


@admin.register(Target)
class TargetAdmin(admin.ModelAdmin):
    list_display = ("id", "mission", "name", "country", "is_completed")
    list_filter = ("is_completed", "country")
    search_fields = ("name", "country")

from django.contrib import admin

# Register your models here.
