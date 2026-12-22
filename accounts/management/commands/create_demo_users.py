import getpass

from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from accounts.models import User


class Command(BaseCommand):
    help = "Create dedicated evaluator accounts for demonstration."

    def handle(self, *args, **options):
        accounts = [
            ("fan@example.com", "Demo Fan", "fan"),
            ("admin@example.com", "Demo Admin", "admin"),
        ]

        for email, name, role in accounts:
            password = getpass.getpass(f"Password for {email}: ")

            try:
                validate_password(password)
            except ValidationError as error:
                raise CommandError("; ".join(error.messages))

            user, created = User.objects.get_or_create(
                email=email,
                defaults={"username": email, "name": name}
            )

            user.role = role
            user.is_staff = False
            user.is_superuser = False
            user.set_password(password)
            user.save()

            self.stdout.write(
                self.style.SUCCESS(f"Ready: {email} | Role: {role}")
            )
