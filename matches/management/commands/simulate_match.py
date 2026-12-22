import time

from django.core.management.base import BaseCommand, CommandError

from matches.models import Match
from matches.simulator import simulate_ball
from matches.broadcast import broadcast_ball


class Command(BaseCommand):

    help = 'Simulate a cricket match with background AI commentary'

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
            raise CommandError('Delay cannot be negative.')

        if not Match.objects.filter(pk=match_id).exists():
            raise CommandError('Match does not exist.')

        self.stdout.write(
            self.style.SUCCESS('Starting live AI cricket simulation')
        )

        try:

            while True:

                started = time.monotonic()

                ball = simulate_ball(match_id)

                if ball is None:
                    self.stdout.write('Match completed.')
                    break

                broadcast_ball(ball)

                match = Match.objects.get(pk=match_id)

                self.stdout.write(
                    f'SEQ {ball.seq} | '
                    f'Innings {ball.innings} | '
                    f'{ball.over}.{ball.ball_number} | '
                    f'{ball.commentary}'
                )

                self.stdout.write(
                    f'{match.batting_team}: '
                    f'{match.runs}/{match.wickets} '
                    f'({match.overs})'
                )

                if match.status == 'completed':

                    self.stdout.write(
                        self.style.SUCCESS(
                            match.result or 'Match completed'
                        )
                    )

                    break

                elapsed = time.monotonic() - started

                time.sleep(max(0, delay - elapsed))

        except KeyboardInterrupt:

            self.stdout.write(
                self.style.WARNING('Simulation paused.')
            )
