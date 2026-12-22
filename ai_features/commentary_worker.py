import logging
from threading import BoundedSemaphore
from concurrent.futures import ThreadPoolExecutor

from django.db import close_old_connections

from ai_features.gemini_service import generate_commentary

logger = logging.getLogger(__name__)

executor = ThreadPoolExecutor(max_workers=2)
slots = BoundedSemaphore(4)


def update_commentary(ball_id):

    close_old_connections()

    try:
        from matches.models import Ball

        ball = Ball.objects.get(pk=ball_id)

        ball_data = {
            'innings': ball.innings,
            'over': ball.over,
            'ball_number': ball.ball_number,
            'runs': ball.runs,
            'extras': ball.extras,
            'is_wicket': ball.is_wicket,
            'is_legal': ball.is_legal,
            'batsman': ball.batsman,
            'bowler': ball.bowler
        }

        commentary = generate_commentary(ball_data)

        if commentary:
            Ball.objects.filter(pk=ball_id).update(
                commentary=commentary[:500]
            )

    except Exception:
        logger.exception('AI commentary generation failed')

    finally:
        close_old_connections()
        slots.release()


def queue_commentary(ball_id):

    if not slots.acquire(blocking=False):
        return False

    try:
        executor.submit(update_commentary, ball_id)
        return True

    except Exception:
        slots.release()
        return False
