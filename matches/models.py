from django.db import models


class Match(models.Model):

    STATUS_CHOICES = [
        ('upcoming', 'Upcoming'),
        ('live', 'Live'),
        ('completed', 'Completed'),
    ]

    id = models.CharField(
        max_length=50,
        primary_key=True
    )

    team_a = models.CharField(max_length=100)
    team_b = models.CharField(max_length=100)
    venue = models.CharField(max_length=150)

    total_overs = models.PositiveIntegerField(default=20)

    innings = models.PositiveIntegerField(default=1)

    runs = models.PositiveIntegerField(default=0)
    wickets = models.PositiveIntegerField(default=0)
    legal_balls = models.PositiveIntegerField(default=0)

    cycle = models.PositiveIntegerField(default=1)

    engine_version = models.PositiveIntegerField(default=1)

    first_innings_runs = models.PositiveIntegerField(default=0)
    first_innings_wickets = models.PositiveIntegerField(default=0)
    first_innings_balls = models.PositiveIntegerField(default=0)

    target = models.PositiveIntegerField(default=0)

    winner = models.CharField(max_length=100, blank=True)
    result = models.CharField(max_length=255, blank=True)

    striker = models.PositiveIntegerField(default=1)
    non_striker = models.PositiveIntegerField(default=2)
    next_batter = models.PositiveIntegerField(default=3)

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='upcoming'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def overs(self):
        return f'{self.legal_balls // 6}.{self.legal_balls % 6}'

    @property
    def run_rate(self):
        if self.legal_balls == 0:
            return 0.0

        return round(
            self.runs * 6 / self.legal_balls, 2
        )

    @property
    def batting_team(self):
        return self.team_a if self.innings == 1 else self.team_b

    @property
    def bowling_team(self):
        return self.team_b if self.innings == 1 else self.team_a

    @property
    def balls_remaining(self):
        return max(
            0,
            self.total_overs * 6 - self.legal_balls
        )

    @property
    def runs_required(self):
        if self.innings != 2:
            return None

        return max(0, self.target - self.runs)

    @property
    def required_run_rate(self):
        if self.innings != 2:
            return None

        if self.runs_required == 0:
            return 0.0

        if self.balls_remaining == 0:
            return None

        return round(
            self.runs_required * 6 / self.balls_remaining,
            2
        )

    def __str__(self):
        return f'{self.team_a} vs {self.team_b}'


class Ball(models.Model):

    match = models.ForeignKey(
        Match,
        on_delete=models.CASCADE,
        related_name='balls'
    )

    cycle = models.PositiveIntegerField(default=1)

    seq = models.PositiveIntegerField()

    innings = models.PositiveIntegerField()

    over = models.PositiveIntegerField()

    ball_number = models.PositiveIntegerField()

    runs = models.PositiveIntegerField(default=0)

    extras = models.PositiveIntegerField(default=0)

    is_wicket = models.BooleanField(default=False)

    is_legal = models.BooleanField(default=True)

    batsman = models.CharField(max_length=100)

    bowler = models.CharField(max_length=100)

    commentary = models.TextField()

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['seq']
        unique_together = ('match', 'seq')

    def __str__(self):
        return f'{self.match_id} - Ball {self.seq}'