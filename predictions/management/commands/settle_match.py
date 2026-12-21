from django.core.management.base import (
    BaseCommand,
    CommandError
)

from matches.models import Match
from predictions.services import settle_predictions


class Command(BaseCommand):

    help = 'Declare match winner and settle predictions'

    def add_arguments(self, parser):

        parser.add_argument('match_id')

        parser.add_argument('winner')

    def handle(self, *args, **options):

        try:

            result = settle_predictions(
                options['match_id'],
                options['winner']
            )

        except (Match.DoesNotExist, ValueError) as error:

            raise CommandError(str(error))

        self.stdout.write(
            self.style.SUCCESS(
                'Predictions settled successfully!'
            )
        )

        self.stdout.write(
            f"Correct: {result['correct']}"
        )

        self.stdout.write(
            f"Incorrect: {result['incorrect']}"
        )

        self.stdout.write(
            f"Points awarded: {result['points_awarded']}"
        )