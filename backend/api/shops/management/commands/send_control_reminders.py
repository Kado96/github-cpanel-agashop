import html
import json
import logging
import os
import urllib.error
import urllib.request
from datetime import datetime, timedelta

from django.core.management.base import BaseCommand
from django.core.mail import EmailMultiAlternatives
from django.conf import settings
from django.db.models import Max
from django.utils import timezone

from api.accounts.models import Account
from api.shops.models import ControlFrequency, ControlNotification, Product, Shop


logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = "Crée les rappels de contrôle de stock et envoie les alertes configurées."

    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run', action='store_true',
            help='Affiche les rappels qui seraient créés sans notifier ni envoyer.',
        )
        parser.add_argument(
            '--as-of', help='Date/heure ISO de simulation (défaut : maintenant).',
        )

    def handle(self, *args, **options):
        now = self.parse_datetime(options.get('as_of'))
        dry_run = options.get('dry_run', False)
        reminders = self.build_reminders(now)

        self.stdout.write(
            f"{len(reminders)} rappel(s) de contrôle détecté(s) "
            f"au {timezone.localtime(now):%d/%m/%Y %H:%M}."
        )
        for reminder in reminders:
            self.stdout.write(
                f"- {reminder['shop'].name}: {reminder['kind']} — {reminder['message']}"
            )
        if dry_run or not reminders:
            return

        for reminder in reminders:
            self.notify_accounts(reminder, now)
        self.send_external_alerts(reminders)

    def parse_datetime(self, value):
        if not value:
            return timezone.now()
        parsed = datetime.fromisoformat(value.replace('Z', '+00:00'))
        if timezone.is_naive(parsed):
            parsed = timezone.make_aware(parsed)
        return parsed

    def build_reminders(self, now):
        reminders = []
        frequencies = ControlFrequency.objects.select_related('shop').filter(shop__is_active=True)
        for frequency in frequencies:
            interval = timedelta(
                days=frequency.days,
                hours=frequency.hours,
                minutes=frequency.minutes,
            )
            if interval.total_seconds() <= 0:
                continue

            last_control = Product.objects.filter(shop=frequency.shop).aggregate(
                latest=Max('last_control_at')
            )['latest']
            if not last_control:
                last_control = self.shop_start(frequency.shop)
            next_due = last_control + interval
            remaining = next_due - now

            if remaining.total_seconds() < 0:
                kind = 'EN RETARD'
                message = (
                    f"Le contrôle est en retard depuis "
                    f"{self.duration_text(now - next_due)}."
                )
            elif remaining <= timedelta(hours=1):
                kind = 'H-1'
                message = f"Le contrôle est prévu dans {self.duration_text(remaining)}."
            elif remaining <= timedelta(days=1):
                kind = 'J-1'
                message = f"Le contrôle est prévu demain, dans {self.duration_text(remaining)}."
            else:
                continue

            reminders.append({
                'shop': frequency.shop,
                'kind': kind,
                'message': message,
                'next_due': next_due,
            })
        return reminders

    def shop_start(self, shop):
        created = datetime.combine(shop.created_at, datetime.min.time())
        return timezone.make_aware(created)

    def duration_text(self, duration):
        total_minutes = max(1, int(duration.total_seconds() // 60))
        days, minutes = divmod(total_minutes, 1440)
        hours, minutes = divmod(minutes, 60)
        parts = []
        if days:
            parts.append(f'{days} j')
        if hours:
            parts.append(f'{hours} h')
        if minutes and len(parts) < 2:
            parts.append(f'{minutes} min')
        return ' '.join(parts) or 'moins d’une minute'

    def recipient_accounts(self, shop):
        ids = [shop.owner_id]
        if shop.agent_id:
            ids.append(shop.agent_id)
        return Account.objects.select_related('user').filter(
            id__in=ids, is_active=True, user__is_active=True,
        )

    def notify_accounts(self, reminder, now):
        title = f"Contrôle de stock — {reminder['kind']}"
        for account in self.recipient_accounts(reminder['shop']):
            if not account.notification_internal_enabled:
                continue
            recent = ControlNotification.objects.filter(
                shop=reminder['shop'],
                title=title,
                created_at__gte=now - timedelta(hours=23),
            ).exists()
            if recent:
                continue
            ControlNotification.objects.create(
                shop=reminder['shop'],
                notification_type='WARNING',
                title=title,
                message=reminder['message'],
            )

    def send_external_alerts(self, reminders):
        recipients = {}
        for reminder in reminders:
            for account in self.recipient_accounts(reminder['shop']):
                recipients[account.id] = account
        subject = 'AgaShop — rappel de contrôle de stock'
        text = '\n'.join(
            f"{item['shop'].name}: {item['kind']} — {item['message']}"
            for item in reminders
        )
        body = '<br>'.join(
            f"<strong>{html.escape(item['shop'].name)}</strong>: "
            f"{html.escape(item['kind'])} — {html.escape(item['message'])}"
            for item in reminders
        )

        emails = [a.user.email for a in recipients.values() if a.notification_email_enabled and a.user.email]
        if emails:
            message = EmailMultiAlternatives(subject, text, None, emails)
            message.attach_alternative(f'<p>{body}</p>', 'text/html')
            message.send(fail_silently=False)
            self.stdout.write(self.style.SUCCESS(f'Email de rappel envoyé à {len(emails)} compte(s).'))
        else:
            self.stdout.write(self.style.WARNING('Aucun email configuré pour les rappels.'))

        self.send_sms(text, recipients.values())

    def send_sms(self, text, accounts):
        url = settings.SMS_PROVIDER_URL
        token = settings.SMS_API_TOKEN
        if not url or not token:
            self.stdout.write(self.style.WARNING(
                'SMS non envoyé : SMS_PROVIDER_URL ou SMS_API_TOKEN absent.'
            ))
            return
        message = f"AgaShop: {text[:280]}"
        for account in accounts:
            if not account.notification_sms_enabled:
                continue
            phone = (account.phone_number or '').strip()
            if not phone:
                continue
            payload = json.dumps({
                'to': phone,
                'message': message,
                'sender': settings.SMS_SENDER,
            }).encode('utf-8')
            request = urllib.request.Request(
                url, data=payload,
                headers={'Authorization': f'Bearer {token}', 'Content-Type': 'application/json'},
                method='POST',
            )
            try:
                with urllib.request.urlopen(request, timeout=settings.SMS_TIMEOUT):
                    pass
            except (urllib.error.URLError, TimeoutError) as exc:
                logger.error('Échec SMS vers %s: %s', phone, exc)
