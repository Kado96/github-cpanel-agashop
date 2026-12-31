from .dependancies import *
from django.db.models import Q
from api.mixins import ExportMixin
class HistoryViewSet(ExportMixin,viewsets.ModelViewSet):
	authentication_classes = SessionAuthentication, JWTAuthentication
	permission_classes = IsAdminUser, IsAuthenticated
	queryset = History.objects.all()
	serializer_class = HistorySerializer
	ordering = ['-created_at']
	filter_backends = [filters.DjangoFilterBackend, ]
	export_fields = "__all__"
	filterset_fields = {
		'shop_name': ['exact'],
		'shop_owner': ['exact'],
		'action' : ['exact'],
		'sub_category' : ['exact'],
		'product_name' : ['exact'],
		'product_id' : ['exact'],
		'created_at': ['gte', 'lte'],
		'id': ['gt'],
	}

	def get_permissions(self):
		if self.action in ('list', 'retrieve'):
			return [IsAuthenticated()]
		return [IsAdminUser(), IsAuthenticated()]

	def get_queryset(self):
		user = self.request.user
		queryset = History.objects.all()
		if user.is_superuser:
			return queryset
		shop_ids = Shop.objects.filter(
			Q(owner__user=user) | Q(agent__user=user)
		).values_list('id', flat=True)
		return queryset.filter(shop_id__in=shop_ids)
