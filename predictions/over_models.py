from django.db import models
from django.conf import settings


class OverPrediction(models.Model):

    BUCKET_CHOICES = [
        ('0-5', '0-5'),
        ('6-10', '6-10'),
        ('11+', '11+'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='over_predictions'
    )

    match = models.ForeignKey(
        'matches.Match',
        on_delete=models.CASCADE,
        related_name='over_predictions'
    )

    cycle = models.PositiveIntegerField(default=1)

    innings = models.PositiveIntegerField()

    over = models.PositiveIntegerField()

    bucket = models.CharField(
        max_length=5,
        choices=BUCKET_CHOICES
    )

    actual_runs = models.PositiveIntegerField(
        null=True,
        blank=True
    )

    points = models.PositiveIntegerField(default=0)

    is_settled = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:

        constraints = [
            models.UniqueConstraint(
                fields=['user', 'match', 'cycle', 'innings', 'over'],
                name='unique_fan_over_prediction'
            )
        ]

    def __str__(self):

        return (
            f'{self.user} - {self.match_id} - '
            f'Innings {self.innings} - Over {self.over}'
        )