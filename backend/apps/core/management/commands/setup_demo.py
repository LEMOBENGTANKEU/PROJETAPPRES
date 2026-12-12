from django.core.management.base import BaseCommand

from apps.authentication.models import User


class Command(BaseCommand):
    help = "Crée les comptes de démonstration et1/et2 avec le mot de passe et123."

    def handle(self, *args, **options):
        for username in ("et1", "et2"):
            if not User.objects.filter(username=username).exists():
                user = User.objects.create_user(
                    username=username,
                    password="et123",
                    role="STUDENT",
                )
                self.stdout.write(
                    self.style.SUCCESS(f"Utilisateur cree : {username}")
                )
            else:
                self.stdout.write(
                    self.style.WARNING(f"Existe deja : {username}")
                )
