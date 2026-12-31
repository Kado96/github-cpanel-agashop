from django.db import models
from django.utils import timezone
from api.accounts.models import Account, User
from django.utils.translation import gettext_lazy as _


class AbstractFileMetadata(models.Model):
    """Champs de métadonnées locaux, sans import à effets de bord.

    Le paquet jarvis_storage charge des fournisseurs externes dans son
    ``__init__``. Un import manquant faisait auparavant remplacer cette base
    par une classe vide, ce qui créait une fausse dérive de migration.
    """
    provider_file_id = models.CharField(_('Provider File ID'), max_length=255, db_index=True)
    file_name = models.CharField(_('File Name'), max_length=255)
    mime_type = models.CharField(_('MIME Type'), max_length=100, blank=True, null=True)
    size_bytes = models.PositiveBigIntegerField(_('Size in Bytes'), blank=True, null=True)
    url = models.URLField(_('File URL'), max_length=1024, blank=True, null=True)
    thumbnail_url = models.URLField(_('Thumbnail URL'), max_length=1024, blank=True, null=True)
    created_at = models.DateTimeField(_('Created At'), auto_now_add=True)
    updated_at = models.DateTimeField(_('Updated At'), auto_now=True)

    class Meta:
        abstract = True


class Shop(models.Model):
    id = models.BigAutoField(primary_key=True)
    owner = models.ForeignKey(Account, blank=True, on_delete=models.CASCADE, related_name='owned_shops')
    agent = models.ForeignKey(Account, null=True, blank=True, on_delete=models.SET_NULL, related_name='managed_shops', help_text="Agent qui suit cette boutique")
    name = models.CharField(max_length=100)
    province = models.CharField(max_length=50, null=True ,blank=True)
    commune = models.CharField(max_length=50, null=True ,blank=True)
    quarter = models.CharField(max_length=50, null=True ,blank=True)
    address = models.CharField(max_length=50, null=True ,blank=True)
    is_active = models.BooleanField(default=True)
    payment_mode_active = models.BooleanField(default=True, help_text="Active ou désactive le mode de paiement pour cette boutique.")
    # Mot de passe / code d'accès de la boutique (géré uniquement par les admins/agents)
    shop_password = models.CharField(max_length=50, null=True, blank=True, help_text="Mot de passe de la boutique, modifiable uniquement par les administrateurs et les agents.")

    longitude = models.CharField(max_length=100, null=True, blank=True)
    latitude = models.CharField(max_length=100, null=True, blank=True)

    # Système d'abonnement et essai gratuit
    trial_start_date = models.DateTimeField(null=True, blank=True)
    trial_end_date = models.DateTimeField(null=True, blank=True)
    subscription_plan = models.CharField(max_length=20, default='FREE', choices=[
        ('FREE', 'Essai Gratuit'),
        ('MONTHLY', 'Mensuel'),
        ('3MONTHS', '3 Mois'),
        ('6MONTHS', '6 Mois'),
        ('YEARLY', 'Annuel'),
    ])

    created_at = models.DateField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.owner}"

class ControlFrequency(models.Model):
    id = models.BigAutoField(primary_key=True)
    shop = models.ForeignKey(Shop, on_delete=models.CASCADE)
    days = models.PositiveIntegerField(default=0)
    hours = models.PositiveIntegerField(default=0)
    minutes = models.PositiveIntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self) -> str:
        return f"{self.days}j - {self.hours}h - {self.minutes}min"
    
class Category(models.Model):
    id = models.BigAutoField(primary_key=True)
    name = models.CharField(max_length=50)
    created_at = models.DateField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self) -> str:
        return self.name
    
class SubCategory(models.Model):
    id = models.BigAutoField(primary_key=True)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    name = models.CharField(max_length=50)
    created_at = models.DateField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['category', 'name']

    def __str__(self) -> str:
        return f"{self.category.name}  : {self.name}"

class ProductMedia(models.Model):
    id = models.BigAutoField(primary_key=True)
    file = models.FileField(upload_to="products/media/", help_text="Le fichier image physique")
    name = models.CharField(max_length=100, blank=True, help_text="Nom descriptif de l'image")
    sha256 = models.CharField(max_length=64, unique=True, null=True, blank=True, db_index=True)
    mime_type = models.CharField(max_length=100, blank=True, default="")
    size_bytes = models.PositiveBigIntegerField(default=0)
    width = models.PositiveIntegerField(null=True, blank=True)
    height = models.PositiveIntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Média de produit"
        verbose_name_plural = "Bibliothèque de médias"
        ordering = ['-created_at']

    def __str__(self) -> str:
        return self.name if self.name else f"Image {self.id}"

class BasicProduct(models.Model):
    id = models.BigAutoField(primary_key=True)
    name = models.CharField(max_length=50)
    sub_category = models.ForeignKey(SubCategory, null=True, blank=True, on_delete=models.CASCADE)
    media = models.ForeignKey(ProductMedia, null=True, blank=True, on_delete=models.SET_NULL, related_name='products')
    image = models.FileField(upload_to="images/", null=True, blank=True, help_text="Ancien champ (Déprécié)")
    created_at = models.DateField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return f"{self.name} "


class Product(models.Model):
    id = models.BigAutoField(primary_key=True)
    shop = models.ForeignKey(Shop, on_delete=models.CASCADE)
    product = models.ForeignKey(BasicProduct, null=True, blank=True, on_delete=models.CASCADE)
    name = models.CharField(max_length=50, null=True, blank=True)
    in_unity = models.CharField(max_length=50, null=True, blank=True)
    out_unity = models.CharField(max_length=50, null=True, blank=True)
    rapport = models.IntegerField(default=1, null=True, blank=True)
    quantity = models.FloatField(default=0)
    sale_price = models.FloatField(default=0)
    buy_price = models.FloatField(default=0)

    last_control_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return f"{self.product}"

    class Meta:
        unique_together = "shop","product"
        ordering = ['-created_at']

class SalePriceHistory(models.Model):
    id = models.BigAutoField(primary_key=True)
    user = models.ForeignKey(User, null=True, blank=True, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    old_price = models.FloatField(default=0)
    new_price = models.FloatField(default=0)
    created_at = models.DateTimeField(auto_now_add=True) 

    def __str__(self) -> str:
        return f"{self.product.shop.name} - {self.old_price} -> {self.new_price}"

class Supply(models.Model):
    id = models.BigAutoField(primary_key=True)
    user = models.ForeignKey(User, null=True, blank=True, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.FloatField(default=0)
    total_buy_price = models.FloatField(default=0)
    sale_price = models.FloatField(default=0, help_text="A titre indicatif, le prix de vente unitaire défini lors de cet achat")
    
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return f" Achat du {self.created_at} de {self.product.name} - qt : {self.quantity} "

    class Meta:
        ordering = ['-created_at']


class Sales(models.Model):
    id = models.BigAutoField(primary_key=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.FloatField(default=0)
    amount =  models.FloatField(default=0.0)
    buy_price = models.FloatField(default=0.0, help_text="Prix d'achat unitaire au moment de la vente pour le calcul du bénéfice")

    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return f" Vente de {self.product.name} - qt : {self.quantity} montant : {self.amount}"

    class Meta:
        ordering = ['-created_at']


class Expense(models.Model):
    """Dépenses des boutiques"""
    EXPENSE_TYPES = (
        ('RENT', 'Loyer'),
        ('UTILITIES', 'Services publics (eau, électricité)'),
        ('SALARY', 'Salaires'),
        ('TRANSPORT', 'Transport'),
        ('MARKETING', 'Marketing/Publicité'),
        ('MAINTENANCE', 'Maintenance/Réparation'),
        ('SUPPLIES', 'Fournitures'),
        ('OTHER', 'Autre'),
    )
    
    id = models.BigAutoField(primary_key=True)
    shop = models.ForeignKey(Shop, on_delete=models.CASCADE, related_name='expenses')
    account = models.ForeignKey(Account, on_delete=models.SET_NULL, null=True, blank=True, related_name='expenses')
    
    expense_type = models.CharField(max_length=20, choices=EXPENSE_TYPES, default='OTHER')
    description = models.TextField(blank=True, null=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    
    expense_date = models.DateField()
    receipt_number = models.CharField(max_length=100, blank=True, null=True)
    receipt_file = models.FileField(upload_to="expenses/receipts/", blank=True, null=True)
    
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.shop.name} - {self.get_expense_type_display()} - {self.amount}"
    
    class Meta:
        verbose_name = "Dépense"
        verbose_name_plural = "Dépenses"
        ordering = ['-expense_date', '-created_at']
        indexes = [
            models.Index(fields=['shop', '-expense_date']),
            models.Index(fields=['expense_type', '-expense_date']),
        ]


class Commission(models.Model):
    """Commissions sur les ventes"""
    COMMISSION_TYPES = (
        ('PERCENTAGE', 'Pourcentage'),
        ('FIXED', 'Montant fixe'),
    )
    
    STATUS_CHOICES = (
        ('PENDING', 'En attente'),
        ('PAID', 'Payé'),
        ('CANCELLED', 'Annulé'),
    )
    
    id = models.BigAutoField(primary_key=True)
    shop = models.ForeignKey(Shop, on_delete=models.CASCADE, related_name='commissions')
    account = models.ForeignKey(Account, on_delete=models.SET_NULL, null=True, blank=True, related_name='commissions')
    sale = models.ForeignKey(Sales, on_delete=models.SET_NULL, null=True, blank=True, related_name='commissions')
    
    commission_type = models.CharField(max_length=20, choices=COMMISSION_TYPES, default='PERCENTAGE')
    rate = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)  # Pourcentage ou montant fixe
    amount = models.DecimalField(max_digits=10, decimal_places=2)  # Montant calculé de la commission
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    payment_date = models.DateField(blank=True, null=True)
    notes = models.TextField(blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.shop.name} - Commission: {self.amount} ({self.get_status_display()})"
    
    def calculate_commission(self, sale_amount):
        """Calcule la commission basée sur le type"""
        if self.commission_type == 'PERCENTAGE':
            return (sale_amount * self.rate) / 100
        else:  # FIXED
            return self.rate
    
    class Meta:
        verbose_name = "Commission"
        verbose_name_plural = "Commissions"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['shop', 'status', '-created_at']),
            models.Index(fields=['account', '-created_at']),
        ]


class History(models.Model):
    id = models.BigAutoField(primary_key=True)
    shop_name = models.CharField(max_length=30)
    shop_owner = models.CharField(max_length=30)
    shop_id = models.IntegerField()

    province = models.CharField(max_length=50, null=True ,blank=True)
    commune = models.CharField(max_length=50, null=True ,blank=True)
    quarter = models.CharField(max_length=50, null=True ,blank=True)
    address = models.CharField(max_length=50, null=True ,blank=True)
    longitude = models.CharField(max_length=30, null=True, blank=True)
    latitude = models.CharField(max_length=30, null=True, blank=True)

    action = models.CharField(max_length=50)
    category = models.CharField(max_length=50, null=True, blank=True)
    sub_category = models.CharField(max_length=50, null=True, blank=True)
    product_name = models.CharField(max_length=50)
    product_id = models.IntegerField()
    quantity = models.FloatField()

    unity_price = models.FloatField(null=True)
    total_price = models.FloatField(null=True)
    sale_price = models.FloatField(default=0.0, null=True, blank=True)

    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

class FileMetadata(AbstractFileMetadata):
    shop_id = models.CharField(max_length=100, db_index=True)
    product_id = models.CharField(max_length=100, null=True, blank=True)
    external_file_id = models.CharField(max_length=255, null=True, blank=True)
    thumbnail_file_id = models.CharField(max_length=255, null=True, blank=True)
    status = models.CharField(max_length=50, default='UPLOADED')
    
    class Meta:
        db_table = 'file_metadata'
        indexes = [
            models.Index(fields=['shop_id'], name='file_metada_shop_id_570eeb_idx'),
            models.Index(fields=['external_file_id'], name='file_metada_externa_21e4cb_idx'),
        ]


class ControlNotification(models.Model):
    TYPE_CHOICES = [
        ('CONTROL_DONE', 'Contrôle effectué'),
        ('SUBSCRIPTION_ACTIVATED', 'Abonnement activé'),
        ('SUBSCRIPTION_EXPIRED', 'Abonnement expiré'),
        ('WARNING', 'Avertissement'),
        ('SYSTEM', 'Système'),
    ]

    id = models.BigAutoField(primary_key=True)
    shop = models.ForeignKey(Shop, on_delete=models.CASCADE, related_name='notifications')
    notification_type = models.CharField(max_length=30, choices=TYPE_CHOICES, default='SYSTEM')
    title = models.CharField(max_length=150)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Notification de Contrôle"
        verbose_name_plural = "Notifications de Contrôle"

    def __str__(self):
        return f"{self.shop.name} - {self.title} ({self.created_at.strftime('%Y-%m-%d %H:%M')})"


class LumiCashTransaction(models.Model):
    STATUS_CHOICES = [
        ('PENDING', 'En attente'),
        ('SUCCESS', 'Succès'),
        ('FAILED', 'Échoué'),
        ('CANCELLED', 'Annulé'),
    ]

    id = models.BigAutoField(primary_key=True)
    shop = models.ForeignKey(Shop, on_delete=models.CASCADE, related_name='lumicash_transactions')
    phone_number = models.CharField(max_length=20, help_text="Numéro Lumitel LumiCash (ex: +25761000000)")
    amount = models.DecimalField(max_digits=12, decimal_places=2, help_text="Montant en BIF")
    plan = models.CharField(max_length=20, choices=[
        ('MONTHLY', 'Mensuel'),
        ('3MONTHS', '3 Mois'),
        ('6MONTHS', '6 Mois'),
        ('YEARLY', 'Annuel'),
    ])
    reference_id = models.CharField(max_length=100, unique=True, db_index=True, help_text="Référence unique transaction")
    lumicash_tx_id = models.CharField(max_length=100, null=True, blank=True, help_text="ID de transaction retourné par LumiCash")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Transaction LumiCash"
        verbose_name_plural = "Transactions LumiCash"

    def __str__(self):
        return f"{self.shop.name} - {self.plan} ({self.amount} BIF) - {self.status}"

