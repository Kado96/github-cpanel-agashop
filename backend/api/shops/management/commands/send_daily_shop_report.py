import json
import logging
import os
import urllib.error
import urllib.request
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.core.mail import EmailMultiAlternatives
from django.conf import settings
from django.db.models import F, Sum
from django.utils import timezone

from api.accounts.models import Account
from api.shops.models import Expense, Product, Sales, Shop, Supply


logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = "Envoie le rapport quotidien des boutiques aux administrateurs."

    def add_arguments(self, parser):
        parser.add_argument('--date', help='Date ISO à analyser (défaut: aujourd’hui).')
        parser.add_argument('--dry-run', action='store_true', help='Affiche le rapport sans envoyer email/SMS.')

    def handle(self, *args, **options):
        report_date = timezone.localdate()
        if options.get('date'):
            report_date = timezone.datetime.fromisoformat(options['date']).date()
        rows = self.build_rows(report_date)
        subject = f"AgaShop — rapport quotidien du {report_date:%d/%m/%Y}"
        html = self.render_html(report_date, rows)
        text = self.render_text(report_date, rows)
        recipients = list(self.admin_recipients())

        self.stdout.write(f"{len(rows)} boutique(s), {len(recipients)} administrateur(s), date {report_date:%Y-%m-%d}")
        if options.get('dry_run'):
            self.stdout.write(text)
            return

        self.send_email(subject, text, html, recipients)
        self.send_sms(report_date, rows, recipients)

    def build_rows(self, report_date):
        rows = []
        for shop in Shop.objects.select_related('owner__user', 'agent__user').filter(is_active=True):
            sales = Sales.objects.filter(product__shop=shop, created_at__date=report_date).aggregate(
                units=Sum('quantity'), amount=Sum('amount'),
                cost=Sum(F('quantity') * F('buy_price')),
            )
            supplies = Supply.objects.filter(product__shop=shop, created_at__date=report_date).aggregate(
                quantity=Sum('quantity'), amount=Sum('total_buy_price'),
            )
            expenses = Expense.objects.filter(shop=shop, expense_date=report_date).aggregate(amount=Sum('amount'))
            products = Product.objects.filter(shop=shop)
            revenue = Decimal(str(sales['amount'] or 0))
            cost = Decimal(str(sales['cost'] or 0))
            expenses_total = Decimal(str(expenses['amount'] or 0))
            rows.append({
                'shop': shop.name,
                'owner': shop.owner.user.email if shop.owner and shop.owner.user else '',
                'sales': revenue,
                'profit': revenue - cost - expenses_total,
                'expenses': expenses_total,
                'sales_quantity': sales['units'] or 0,
                'purchase_quantity': supplies['quantity'] or 0,
                'purchase_amount': supplies['amount'] or 0,
                'stock': products.aggregate(total=Sum('quantity'))['total'] or 0,
                'critical': products.filter(quantity__gt=0, quantity__lt=5).count(),
            })
        return rows

    def admin_recipients(self):
        accounts = Account.objects.select_related('user', 'role').filter(is_active=True, user__is_active=True)
        seen = set()
        for account in accounts:
            role_name = (account.role.name if account.role else '').lower()
            if account.user.is_superuser or 'admin' in role_name:
                if account.id not in seen:
                    seen.add(account.id)
                    yield account

    def render_html(self, report_date, rows):
        body = ''.join(
            f"<tr><td>{row['shop']}</td><td>{row['sales']:,.0f} BIF</td>"
            f"<td>{row['profit']:,.0f} BIF</td><td>{row['stock']:,.0f}</td>"
            f"<td>{row['critical']}</td></tr>" for row in rows
        ) or '<tr><td colspan="5">Aucune boutique active</td></tr>'
        return f"""<html><body><h2>AgaShop — Rapport du {report_date:%d/%m/%Y}</h2>
        <table border="1" cellpadding="8" cellspacing="0"><thead><tr>
        <th>Boutique</th><th>Chiffre d'affaires</th><th>Bénéfice estimé</th><th>Stock</th><th>Stock critique</th>
        </tr></thead><tbody>{body}</tbody></table>
        <p>Le bénéfice est estimé à partir des ventes, du coût d'achat enregistré et des dépenses du jour.</p>
        </body></html>"""

    def render_text(self, report_date, rows):
        lines = [f"AgaShop — Rapport du {report_date:%d/%m/%Y}", '']
        for row in rows:
            lines.append(f"{row['shop']} | CA {row['sales']:,.0f} BIF | bénéfice {row['profit']:,.0f} BIF | stock {row['stock']:,.0f} | critiques {row['critical']}")
        return '\n'.join(lines)

    def send_email(self, subject, text, html, recipients):
        emails = [account.user.email for account in recipients if account.user.email]
        if not emails:
            self.stdout.write(self.style.WARNING('Aucun email administrateur configuré.'))
            return
        message = EmailMultiAlternatives(subject, text, None, emails)
        message.attach_alternative(html, 'text/html')
        message.send(fail_silently=False)
        self.stdout.write(self.style.SUCCESS(f'Email envoyé à {len(emails)} administrateur(s).'))

    def send_sms(self, report_date, rows, recipients):
        url = settings.SMS_PROVIDER_URL
        token = settings.SMS_API_TOKEN
        if not url or not token:
            self.stdout.write(self.style.WARNING('SMS non envoyé : SMS_PROVIDER_URL ou SMS_API_TOKEN absent.'))
            return
        critical = sum(row['critical'] for row in rows)
        total_sales = sum((row['sales'] for row in rows), Decimal('0'))
        message = f"AgaShop {report_date:%d/%m}: CA {total_sales:,.0f} BIF, {critical} stock(s) critique(s). Consultez le rapport."
        for account in recipients:
            phone = (account.phone_number or '').strip()
            if not phone:
                continue
            payload = json.dumps({'to': phone, 'message': message, 'sender': settings.SMS_SENDER}).encode('utf-8')
            request = urllib.request.Request(url, data=payload, headers={'Authorization': f'Bearer {token}', 'Content-Type': 'application/json'}, method='POST')
            try:
                with urllib.request.urlopen(request, timeout=settings.SMS_TIMEOUT):
                    pass
            except (urllib.error.URLError, TimeoutError) as exc:
                logger.error('Échec SMS vers %s: %s', phone, exc)
