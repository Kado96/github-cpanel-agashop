from datetime import timedelta

from django.contrib.auth.models import Group, User
from django.test import SimpleTestCase, TestCase
from django.utils import timezone
from rest_framework.test import APIRequestFactory

from api.shops.management.commands.send_control_reminders import Command
from api.accounts.models import Account
from api.shops.models import Shop
from api.shops.viewsets.ShopViewSet import ShopViewSet
from api.shops.subscription_policy import get_agent_commission, get_platform_revenue


class ControlReminderCommandTests(SimpleTestCase):
    def setUp(self):
        self.command = Command()

    def test_duration_text_is_readable(self):
        self.assertEqual(self.command.duration_text(timedelta(days=1, hours=2)), '1 j 2 h')
        self.assertEqual(self.command.duration_text(timedelta(minutes=15)), '15 min')

    def test_parse_datetime_accepts_utc_iso_value(self):
        value = self.command.parse_datetime('2026-12-28T10:30:00Z')
        self.assertTrue(timezone.is_aware(value))
        self.assertEqual(value.hour, 10)
        self.assertEqual(value.minute, 30)

    def test_parse_datetime_defaults_to_now(self):
        before = timezone.now()
        value = self.command.parse_datetime(None)
        after = timezone.now()
        self.assertGreaterEqual(value, before)
        self.assertLessEqual(value, after)


class SubscriptionPolicyTests(SimpleTestCase):
    def test_fixed_agent_commissions_and_platform_revenue(self):
        self.assertEqual(get_agent_commission('MONTHLY'), 5000)
        self.assertEqual(get_agent_commission('3MONTHS'), 10000)
        self.assertEqual(get_agent_commission('6MONTHS'), 20000)
        self.assertEqual(get_agent_commission('YEARLY'), 40000)
        self.assertEqual(get_platform_revenue('MONTHLY'), 10000)
        self.assertEqual(get_platform_revenue('3MONTHS'), 30000)
        self.assertEqual(get_platform_revenue('6MONTHS'), 55000)
        self.assertEqual(get_platform_revenue('YEARLY'), 100000)


class ShopAccessQuerysetTests(TestCase):
    def setUp(self):
        self.factory = APIRequestFactory()
        self.owner_user = User.objects.create_user('owner', password='test-pass')
        self.other_user = User.objects.create_user('other', password='test-pass')
        self.agent_user = User.objects.create_user('agent', password='test-pass')
        self.admin_user = User.objects.create_superuser('root', 'root@example.com', 'test-pass')
        Group.objects.create(name='agent').user_set.add(self.agent_user)

        self.owner = Account.objects.create(user=self.owner_user)
        self.other = Account.objects.create(user=self.other_user)
        self.agent = Account.objects.create(user=self.agent_user)
        self.owner_shop = Shop.objects.create(owner=self.owner, name='Boutique propriétaire')
        self.other_shop = Shop.objects.create(owner=self.other, name='Boutique privée')
        self.assigned_shop = Shop.objects.create(owner=self.other, agent=self.agent, name='Boutique affectée')

    def queryset_for(self, user):
        request = self.factory.get('/api/shops/shops/')
        request.user = user
        view = ShopViewSet()
        view.request = request
        return view.get_queryset()

    def test_owner_only_sees_own_shop(self):
        shops = self.queryset_for(self.owner_user)
        self.assertEqual(set(shops.values_list('id', flat=True)), {self.owner_shop.id})

    def test_agent_sees_assigned_shop_but_not_unrelated_shop(self):
        shops = self.queryset_for(self.agent_user)
        ids = set(shops.values_list('id', flat=True))
        self.assertIn(self.assigned_shop.id, ids)
        self.assertNotIn(self.owner_shop.id, ids)
        self.assertNotIn(self.other_shop.id, ids)

    def test_superuser_sees_all_shops(self):
        shops = self.queryset_for(self.admin_user)
        self.assertEqual(shops.count(), 3)

    def call_shop_action(self, action, user, shop_id, query=None):
        request = self.factory.get(f'/api/shops/shops/{shop_id}/{action}/', query or {})
        from rest_framework.test import force_authenticate
        force_authenticate(request, user=user)
        view = ShopViewSet.as_view({'get': action})
        return view(request, pk=shop_id)

    def test_owner_can_read_daily_report(self):
        response = self.call_shop_action('daily_report', self.owner_user, self.owner_shop.id, {'date': '2026-12-28'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['shop_id'], self.owner_shop.id)
        self.assertEqual(response.data['date'].isoformat(), '2026-12-28')

    def test_daily_report_rejects_invalid_date(self):
        response = self.call_shop_action('daily_report', self.owner_user, self.owner_shop.id, {'date': '28-12-2026'})
        self.assertEqual(response.status_code, 400)

    def test_owner_cannot_read_another_shop_report(self):
        response = self.call_shop_action('daily_report', self.owner_user, self.other_shop.id)
        self.assertEqual(response.status_code, 404)

    def test_owner_can_read_control_details_and_history(self):
        details = self.call_shop_action('control_details', self.owner_user, self.owner_shop.id)
        history = self.call_shop_action('control_history', self.owner_user, self.owner_shop.id)
        self.assertEqual(details.status_code, 200)
        self.assertEqual(history.status_code, 200)
        self.assertEqual(history.data['shop_id'], self.owner_shop.id)

    def test_owner_can_read_period_report(self):
        response = self.call_shop_action(
            'period_report', self.owner_user, self.owner_shop.id,
            {'start': '2026-12-01', 'end': '2026-12-28'},
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['period']['start'].isoformat(), '2026-12-01')

    def test_period_report_rejects_reversed_range(self):
        response = self.call_shop_action(
            'period_report', self.owner_user, self.owner_shop.id,
            {'start': '2026-12-28', 'end': '2026-12-01'},
        )
        self.assertEqual(response.status_code, 400)

    def test_only_superuser_can_activate_subscription(self):
        from rest_framework.test import force_authenticate

        request = self.factory.post(
            f'/api/shops/shops/{self.owner_shop.id}/activate_subscription/',
            {'plan': 'FREE'}, format='json',
        )
        force_authenticate(request, user=self.agent_user)
        view = ShopViewSet.as_view({'post': 'activate_subscription'})
        response = view(request, pk=self.owner_shop.id)
        # Le queryset masque aussi les boutiques non autorisées en 404.
        # Dans les deux cas, l'agent ne peut jamais activer l'abonnement.
        self.assertIn(response.status_code, (403, 404))
