import time

from django.core.management.base import (
    BaseCommand,
    CommandError
)

from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync

from matches.models import Match
from matches.simulator import simulate_ball
from matches.serializers import MatchSerializer


class Command(BaseCommand):

    help = 'Simulate a cricket match'

    def add_arguments(self, parser):

        parser.add_argument('match_id')

        parser.add_argument(
            '--delay',
            type=float,
            default=3
        )

    def handle(self, *args, **options):

        match_id = options['match_id']
        delay = options['delay']

        if delay < 0:
            raise CommandError(
                'Delay cannot be negative.'
            )

        if not Match.objects.filter(pk=match_id).exists():

            raise CommandError(
                'Match does not exist.'
            )

        channel_layer = get_channel_layer()

        self.stdout.write(
            self.style.SUCCESS(
                'Starting cricket simulation...'
            )
        )

        try:

            while True:

                ball = simulate_ball(match_id)

                if ball is None:

                    self.stdout.write(
                        'Match already completed.'
                    )

                    break

                match = Match.objects.get(
                    pk=match_id
                )

                payload = dict(
                    MatchSerializer(match).data
                )

                payload['match_id'] = match.id

                payload['commentary'] = ball.commentary

                payload['ball_innings'] = ball.innings

                async_to_sync(channel_layer.group_send)(
                    f'match_{match_id}',
                    {
                        'type': 'score_update',
                        'data': payload
                    }
                )

                self.stdout.write(
                    f'Innings {ball.innings} | '
                    f'{ball.over}.{ball.ball_number} | '
                    f'{ball.commentary}'
                )

                self.stdout.write(
                    f'{match.batting_team}: '
                    f'{match.runs}/{match.wickets} '
                    f'({match.overs})'
                )

                if match.innings == 2:

                    self.stdout.write(
                        f'Target: {match.target} | '
                        f'Required: {match.runs_required} | '
                        f'Balls: {match.balls_remaining}'
                    )

                if match.status == 'completed':

                    self.stdout.write(
                        self.style.SUCCESS(
                            match.result or 'Match completed'
                        )
                    )

                    if match.engine_version == 2:

                        self.stdout.write(
                            self.style.SUCCESS(
                                'Predictions automatically settled!'
                            )
                        )

                    break

                time.sleep(delay)

        except KeyboardInterrupt:

            self.stdout.write(
                self.style.WARNING(
                    'Simulation paused.'
                )
            )