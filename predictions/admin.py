from django.contrib import admin

from .models import Prediction, MatchResult


@admin.register(Prediction)
class PredictionAdmin(admin.ModelAdmin):

    list_display = (
        'user',
        'match',
        'predicted_team',
        'points',
        'is_settled'
    )

    list_filter = (
        'is_settled',
        'match'
    )

    search_fields = (
        'user__name',
        'user__email',
        'predicted_team'
    )

    readonly_fields = (
        'user',
        'match',
        'predicted_team',
        'points',
        'is_settled',
        'created_at'
    )

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(MatchResult)
class MatchResultAdmin(admin.ModelAdmin):

    list_display = (
        'match',
        'winner',
        'settled_at'
    )

    readonly_fields = (
        'match',
        'winner',
        'settled_at'
    )

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False