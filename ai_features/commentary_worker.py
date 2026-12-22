import logging

from concurrent.futures import ThreadPoolExecutor
from threading import BoundedSemaphore

from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from django.db import close_old_connections

from matches.models import Ball
from .gemini_service import generate_commentary


logger = logging.getLogger(__name__)

executor = ThreadPoolExecutor(max_workers=2)
slots = BoundedSemaphore(4)


def update_commentary(ball_id):

    close_old_connections()

    try:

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

        if not commentary:
            if ball.is_wicket:
                commentary = "Wicket!"
            elif not ball.is_legal:
                commentary = f"Extra delivery: {ball.extras} extra runs."
            elif ball.runs == 0:
                commentary = "Dot ball."
            else:
                commentary = f"{ball.runs} runs scored."

            commentary = "[Fallback] " + commentary

        commentary = commentary[:500]

        Ball.objects.filter(pk=ball_id).update(
            commentary=commentary
        )

        channel_layer = get_channel_layer()

        async_to_sync(channel_layer.group_send)(
            f'match_{ball.match_id}',
            {
                'type': 'commentary_update',
                'data': {
                    'type': 'commentary',
                    'match_id': ball.match_id,
                    'cycle': ball.cycle,
                    'seq': ball.seq,
                    'commentary': commentary
                }
            }
        )

    except Exception:

        logger.exception('AI commentary update failed.')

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
        logger.exception('Unable to queue commentary.')
        return False

