from urllib.parse import parse_qs

from channels.generic.websocket import (
    AsyncJsonWebsocketConsumer
)

from channels.db import database_sync_to_async

from .models import Match, Ball
from .serializers import BallSerializer


class MatchConsumer(AsyncJsonWebsocketConsumer):

    async def connect(self):

        self.joined = False

        params = parse_qs(
            self.scope['query_string'].decode()
        )

        kwargs = self.scope['url_route']['kwargs']

        self.legacy = 'match_id' in kwargs

        self.match_id = kwargs.get(
            'match_id'
        ) or params.get('matchId', [''])[0]

        try:
            self.last_seq = int(
                params.get('since', ['0'])[0]
            )

            if self.last_seq < 0:
                raise ValueError

        except ValueError:

            await self.close(code=4400)
            return

        if not await self.match_exists():

            await self.close(code=4404)
            return

        self.group_name = f'match_{self.match_id}'

        await self.channel_layer.group_add(
            self.group_name,
            self.channel_name
        )

        self.joined = True

        await self.accept()

        if self.legacy:

            await self.send_json({
                'message': 'Connected to live match',
                'match_id': self.match_id
            })

        else:

            await self.replay_balls()


    async def disconnect(self, close_code):

        if self.joined:

            await self.channel_layer.group_discard(
                self.group_name,
                self.channel_name
            )


    async def replay_balls(self):

        balls = await self.get_missed_balls()

        for ball in balls:

            if ball['seq'] <= self.last_seq:
                continue

            await self.send_json({
                'type': 'ball',
                'match_id': self.match_id,
                **ball
            })

            self.last_seq = ball['seq']


    async def score_update(self, event):

        if self.legacy:

            await self.send_json(event['data'])

        else:

            await self.replay_balls()


    @database_sync_to_async
    def match_exists(self):

        return Match.objects.filter(
            pk=self.match_id
        ).exists()


    @database_sync_to_async
    def get_missed_balls(self):

        balls = Ball.objects.filter(
            match_id=self.match_id,
            seq__gt=self.last_seq
        ).order_by('seq')

        return list(
            BallSerializer(balls, many=True).data
        )

    async def commentary_update(self, event):

        await self.send_json(event['data'])
