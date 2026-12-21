from django.db import models
from django.conf import settings
from matches.models import Match


class MatchResult(models.Model):

    match = models.OneToOneField(
        Match,
        on_delete=models.CASCADE,
        related_name='prediction_result'
    )

    winner = models.CharField(max_length=100)

    settled_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f'{self.match_id} - {self.winner}'


class Prediction(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='predictions'
    )

    match = models.ForeignKey(
        Match,
        on_delete=models.CASCADE,
        related_name='predictions'
    )

    predicted_team = models.CharField(
        max_length=100
    )

    points = models.PositiveIntegerField(
        default=0
    )

    is_settled = models.BooleanField(
        default=False
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:

        ordering = ['-created_at']

        constraints = [

            models.UniqueConstraint(
                fields=['user', 'match'],
                name='unique_user_match_prediction'
            )

        ]

    def __str__(self):

        return (
            f'{self.user.name} - '
            f'{self.predicted_team}'
        )