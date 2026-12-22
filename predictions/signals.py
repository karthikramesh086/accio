from django.db.models.signals import post_save
from django.dispatch import receiver

from matches.models import Ball
from .over_services import settle_over_predictions


@receiver(post_save, sender=Ball)
def settle_completed_over(sender, instance, created, **kwargs):

    if not created:
        return

    balls = Ball.objects.filter(
        match_id=instance.match_id,
        cycle=instance.cycle,
        innings=instance.innings,
        over=instance.over
    )

    legal_balls = balls.filter(
        is_legal=True
    ).count()

    if legal_balls == 6:

        settle_over_predictions(
            instance.match_id,
            instance.innings,
            instance.over,
            instance.cycle
        )
