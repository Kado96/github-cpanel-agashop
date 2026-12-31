from .dependancies import *
from django.utils import timezone
from datetime import timezone as tz

class SubCategoryWithCategorySerializer(serializers.ModelSerializer):
	category_name = serializers.CharField(source='category.name', read_only=True)
	class Meta:
		model = SubCategory
		fields = ("id", "name", "category", "category_name")

class ProductMediaSerializer(serializers.ModelSerializer):
	file_url = serializers.SerializerMethodField()

	class Meta:
		model = ProductMedia
		fields = ("id", "file", "file_url", "name", "sha256", "mime_type", "size_bytes", "width", "height", "created_at")

	def get_file_url(self, obj):
		if not obj.file:
			return None
		request = self.context.get('request')
		url = obj.file.url
		return request.build_absolute_uri(url) if request else url

class BasicProductSerializer(serializers.ModelSerializer):
	sub_category = SubCategoryWithCategorySerializer(read_only=True)
	media_details = ProductMediaSerializer(source='media', read_only=True)
	image_url = serializers.SerializerMethodField()

	class Meta:
		model = BasicProduct
		fields = "__all__"
		
	def get_image_url(self, obj):
		request = self.context.get('request')
		# ProductMedia est la source canonique. Le champ image reste uniquement
		# un fallback de compatibilité pendant la migration.
		if obj.media and obj.media.file:
			url = obj.media.file.url
		elif obj.image:
			url = obj.image.url
		else:
			return None
			
		if request:
			return request.build_absolute_uri(url)
		return url




class ProductCreateSerializer(serializers.ModelSerializer):
	class Meta:
		model = Product
		fields = "__all__"

class ProductSerializer(serializers.ModelSerializer):
	product = BasicProductSerializer()
	class Meta:
		model = Product
		fields = "__all__"

	def to_representation(self, obj):
		representation = super(ProductSerializer, self).to_representation(obj)
		controlled = False 
		now = timezone.now()
		
		# On utilise un cache contextuel pour éviter de requêter la fréquence à chaque produit
		frequency = None
		if 'frequency_cache' in self.context:
			frequency = self.context['frequency_cache'].get(obj.shop_id)
		else:
			frequency = ControlFrequency.objects.filter(shop=obj.shop).first()
		
		if obj.last_control_at:
			delta = now - obj.last_control_at
			
			# Tolérance augmentée à 60s pour la production
			if delta.total_seconds() < 60:
				controlled = True
			elif frequency:
				f = frequency
				if f.minutes > 0:
					diff_minutes = delta.total_seconds() / 60
					controlled = diff_minutes <= f.minutes
				elif f.hours > 0:
					diff_hours = delta.total_seconds() / 3600
					controlled = diff_hours <= f.hours
				elif f.days > 0:
					diff_days = (now.date() - obj.last_control_at.date()).days
					controlled = diff_days <= f.days
		
		representation["controlled"] = controlled
		return representation

class CategorySerializer(serializers.ModelSerializer):
	class Meta:
		model = Category
		fields = "__all__"

	def to_representation(self, obj):
		representation = super().to_representation(obj)
		sub_categories = SubCategory.objects.filter(category=obj.id)
		representation["subCategories"] = SubCategorySerializerCustom(sub_categories, many=True).data
		return representation


class SubCategorySerializer(serializers.ModelSerializer):
	class Meta:
		model = SubCategory
		fields = "__all__"

class SubCategorySerializerCustom(serializers.ModelSerializer):
	class Meta:
		model = SubCategory
		fields = "id","name"

class ControlProductSerializer(serializers.Serializer):
	quantity = serializers.FloatField(required=True)


class SupplyProductSerializer(serializers.Serializer):
	quantity = serializers.FloatField(required=True)
	total_buy_price = serializers.FloatField(required=True)
	sale_price = serializers.FloatField(required=False, allow_null=True)
	created_at = serializers.DateTimeField(required=False, allow_null=True)
