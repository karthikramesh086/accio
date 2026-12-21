from django.core.management.base import BaseCommand, CommandError
from django.utils.text import slugify
from matches.models import Match


class Command(BaseCommand):

    help = 'Create a new cricket match'

    def add_arguments(self, parser):

        parser.add_argument('match_id')
        parser.add_argument('team_a')
        parser.add_argument('team_b')
        parser.add_argument('venue')

        parser.add_argument(
            '--overs',
            type=int,
            default=20
        )

    def handle(self, *args, **options):

        match_id = slugify(options['match_id'])

        if not match_id or len(match_id) > 50:
            raise CommandError('Invalid match ID.')

        if options['overs'] < 1:
            raise CommandError('Overs must be greater than zero.')

        if Match.objects.filter(pk=match_id).exists():
            raise CommandError('Match ID already exists.')

        match = Match.objects.create(

            id=match_id,
            team_a=options['team_a'],
            team_b=options['team_b'],
            venue=options['venue'],
            total_overs=options['overs'],
            status='upcoming'

        )

        self.stdout.write(
            self.style.SUCCESS(
                f'Match created: {match.id} | {match}'
            )
        )