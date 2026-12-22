import time
from django.db import connection

from django.core.management.base import BaseCommand

from matches.models import Match
from matches.simulator import simulate_ball
from matches.broadcast import broadcast_ball
from matches.restart import restart_match


class Command(BaseCommand):

    help = 'Run the continuous ACCIO demo cricket match'

    def handle(self, *args, **options):

        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT pg_try_advisory_lock(%s)",
                [92731001]
            )
            acquired = cursor.fetchone()[0]

        if not acquired:
            self.stdout.write(
                self.style.WARNING(
                    'Demo simulator is already running.'
                )
            )
            return

        try:
            self.run_simulation(*args, **options)
        finally:
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT pg_advisory_unlock(%s)",
                    [92731001]
                )

    def run_simulation(self, *args, **options):

        match, created = Match.objects.get_or_create(
            id='demo',
            defaults={
                'team_a': 'India',
                'team_b': 'Australia',
                'venue': 'Mumbai',
                'total_overs': 20,
                'engine_version': 2,
                'status': 'upcoming'
            }
        )

        self.stdout.write(
            self.style.SUCCESS(
                'Continuous demo simulator started.'
            )
        )

        try:

            while True:

                started = time.monotonic()

                match = Match.objects.get(pk='demo')

                if match.status == 'completed':

                    match = restart_match('demo')

                    self.stdout.write(
                        self.style.SUCCESS(
                            f'Starting cycle {match.cycle}'
                        )
                    )

                ball = simulate_ball('demo')

                if ball:

                    broadcast_ball(ball)

                    self.stdout.write(
                        f'Cycle {ball.cycle} | '
                        f'SEQ {ball.seq} | '
                        f'{ball.commentary}'
                    )

                elapsed = time.monotonic() - started

                time.sleep(max(0, 3 - elapsed))

        except KeyboardInterrupt:

            self.stdout.write('Simulator stopped.')
