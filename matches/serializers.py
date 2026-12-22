from rest_framework import serializers

from .models import Match, Ball


class MatchSerializer(serializers.ModelSerializer):

    overs = serializers.CharField(read_only=True)

    run_rate = serializers.FloatField(read_only=True)

    batting_team = serializers.CharField(read_only=True)

    bowling_team = serializers.CharField(read_only=True)

    balls_remaining = serializers.IntegerField(
        read_only=True
    )

    runs_required = serializers.IntegerField(
        read_only=True,
        allow_null=True
    )

    required_run_rate = serializers.FloatField(
        read_only=True,
        allow_null=True
    )

    class Meta:

        model = Match

        fields = [
            'id',
            'team_a',
            'team_b',
            'venue',
            'total_overs',
            'innings',
            'runs',
            'wickets',
            'overs',
            'run_rate',
            'status',
            'engine_version',
            'cycle',
            'batting_team',
            'bowling_team',
            'first_innings_runs',
            'first_innings_wickets',
            'first_innings_balls',
            'target',
            'balls_remaining',
            'runs_required',
            'required_run_rate',
            'winner',
            'result',
        ]


class BallSerializer(serializers.ModelSerializer):

    class Meta:

        model = Ball

        fields = [
            'seq',
            'cycle',
            'innings',
            'over',
            'ball_number',
            'runs',
            'extras',
            'is_wicket',
            'is_legal',
            'batsman',
            'bowler',
            'commentary',
        ]