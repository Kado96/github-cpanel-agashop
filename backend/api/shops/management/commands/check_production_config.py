import os

from django.core.management.base import BaseCommand
from django.conf import settings


class Command(BaseCommand):
    help = 'Vérifie la configuration minimale avant déploiement.'

    def handle(self, *args, **options):
        checks = {
            'SECRET_KEY': bool(os.getenv('SECRET_KEY')) and 'change-me' not in os.getenv('SECRET_KEY', '').lower() and 'votre-' not in os.getenv('SECRET_KEY', '').lower(),
            'DEBUG=False': not settings.DEBUG,
            'ALLOWED_HOSTS': bool(settings.ALLOWED_HOSTS),
            'EMAIL_HOST': bool(settings.EMAIL_HOST),
            'EMAIL_HOST_USER': bool(settings.EMAIL_HOST_USER),
            'EMAIL_HOST_PASSWORD': bool(settings.EMAIL_HOST_PASSWORD),
            'EMAIL_MODE_VALIDE': not (settings.EMAIL_USE_SSL and settings.EMAIL_USE_TLS),
            'SMS_PROVIDER_URL': bool(settings.SMS_PROVIDER_URL),
            'SMS_API_TOKEN': bool(settings.SMS_API_TOKEN),
            'MEDIA_ROOT': os.path.isdir(settings.MEDIA_ROOT),
        }
        for name, passed in checks.items():
            label = self.style.SUCCESS('OK') if passed else self.style.WARNING('À CONFIGURER')
            self.stdout.write(f'{name}: {label}')
        if not all(checks.values()):
            self.stdout.write(self.style.WARNING('Configuration incomplète : le mode local peut fonctionner, la production n’est pas prête.'))
        else:
            self.stdout.write(self.style.SUCCESS('Configuration production minimale valide.'))
