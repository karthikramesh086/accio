from django.contrib import admin
from .models import Match, Ball


@admin.register(Match)
class MatchAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'team_a',
        'team_b',
        'runs',
        'wickets',
        'overs',
        'status'
    )

    list_filter = ['status']
    search_fields = ['team_a', 'team_b']


@admin.register(Ball)
class BallAdmin(admin.ModelAdmin):

    list_display = (
        'match',
        'seq',
        'innings',
        'runs',
        'extras',
        'is_wicket',
        'is_legal'
    )

    list_filter = ['match', 'innings', 'is_wicket']