from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer

from matches.models import Match
from matches.serializers import MatchSerializer
from ai_features.commentary_worker import queue_commentary


def broadcast_ball(ball):

    match = Match.objects.get(pk=ball.match_id)

    payload = dict(MatchSerializer(match).data)

    payload.update({
        'match_id': match.id,
        'commentary': ball.commentary,
        'ball_innings': ball.innings,
        'seq': ball.seq
    })

    async_to_sync(get_channel_layer().group_send)(
        f'match_{match.id}',
        {
            'type': 'score_update',
            'data': payload
        }
    )

    queue_commentary(ball.pk)
