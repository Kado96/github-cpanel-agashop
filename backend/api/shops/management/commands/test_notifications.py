import json
import urllib.error
import urllib.request

from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = 'Teste explicitement la configuration SMTP et/ou SMS.'

    def add_arguments(self, parser):
        parser.add_argument('--email', help='Adresse email de test.')
        parser.add_argument('--phone', help='Numéro SMS de test au format international.')
        parser.add_argument('--dry-run', action='store_true', help='Valide la configuration sans envoyer.')

    def handle(self, *args, **options):
        email = (options.get('email') or '').strip()
        phone = (options.get('phone') or '').strip()
        if not email and not phone:
            raise CommandError('Indiquez --email et/ou --phone. Aucun destinataire implicite n’est utilisé.')
        if email:
            self.test_email(email, options['dry_run'])
        if phone:
            self.test_sms(phone, options['dry_run'])

    def test_email(self, recipient, dry_run):
        missing = [name for name, value in (
            ('EMAIL_HOST', settings.EMAIL_HOST),
            ('EMAIL_HOST_USER', settings.EMAIL_HOST_USER),
            ('EMAIL_HOST_PASSWORD', settings.EMAIL_HOST_PASSWORD),
        ) if not value]
        if missing:
            raise CommandError('SMTP incomplet : ' + ', '.join(missing))
        if settings.EMAIL_USE_SSL and settings.EMAIL_USE_TLS:
            raise CommandError('EMAIL_USE_SSL et EMAIL_USE_TLS ne peuvent pas être activés ensemble.')
        if dry_run:
            self.stdout.write(self.style.WARNING(f'[dry-run] SMTP valide pour {recipient}.'))
            return
        message = EmailMultiAlternatives(
            subject='AgaShop — test de notification',
            body='La configuration SMTP AgaShop fonctionne.',
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[recipient],
        )
        message.send(fail_silently=False)
        self.stdout.write(self.style.SUCCESS(f'Email de test envoyé à {recipient}.'))

    def test_sms(self, phone, dry_run):
        if not settings.SMS_PROVIDER_URL or not settings.SMS_API_TOKEN:
            raise CommandError('SMS incomplet : SMS_PROVIDER_URL et SMS_API_TOKEN sont obligatoires.')
        if dry_run:
            self.stdout.write(self.style.WARNING(f'[dry-run] Fournisseur SMS valide pour {phone}.'))
            return
        payload = json.dumps({
            'to': phone,
            'message': 'AgaShop — test de notification SMS.',
            'sender': settings.SMS_SENDER,
        }).encode('utf-8')
        request = urllib.request.Request(
            settings.SMS_PROVIDER_URL,
            data=payload,
            headers={
                'Authorization': f'Bearer {settings.SMS_API_TOKEN}',
                'Content-Type': 'application/json',
            },
            method='POST',
        )
        try:
            with urllib.request.urlopen(request, timeout=settings.SMS_TIMEOUT) as response:
                if response.status < 200 or response.status >= 300:
                    raise CommandError(f'Le fournisseur SMS a répondu HTTP {response.status}.')
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError) as exc:
            raise CommandError(f'Échec du test SMS : {exc}') from exc
        self.stdout.write(self.style.SUCCESS(f'SMS de test envoyé à {phone}.'))
