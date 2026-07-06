import uuid
from decimal import Decimal
from cloudinary.models import CloudinaryField
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _

class User(AbstractUser):
    bonuses = models.PositiveIntegerField(default=0, verbose_name="Бонусы")
    birth_date = models.DateField(null=True, blank=True, verbose_name="Дата рождения")
    
    phone_number = models.CharField(
        max_length=20, 
        unique=True, 
        null=True, 
        blank=True, 
        verbose_name="Номер телефона"
    )
    def __str__(self):
        return self.username

class Category(models.Model):
    name = models.CharField(max_length=50, verbose_name="Название")
    slug = models.SlugField(unique=True)

    def __str__(self):
        return self.name

class Product(models.Model):
    name = models.CharField(max_length=50, verbose_name="Название")
    description = models.TextField(max_length=500, verbose_name="Описание")
    image = CloudinaryField('image', folder='bar_menu/', null=True, blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Цена")
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="products")
    serving_size = models.PositiveIntegerField(verbose_name="Объем/Вес (мл/г)")

    def __str__(self):
        return self.name

class Shift(models.Model):
    class Status(models.TextChoices):
        OPEN = 'open', _('Смена открыта')
        CLOSED = 'closed', _('Смена закрыта')

    bartender = models.ForeignKey(User, on_delete=models.PROTECT, related_name="shifts")
    start_time = models.DateTimeField(auto_now_add=True)
    end_time = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.OPEN)

    def __str__(self):
        return f"Смена {self.id} - {self.bartender.username}"

class Table(models.Model):
    number = models.PositiveIntegerField(unique=True, verbose_name="Номер стола")
    uuid = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    is_free = models.BooleanField(default=True, verbose_name="Свободен")
    def __str__(self):
        return f"Стол №{self.number}"

class Order(models.Model):
    class Status(models.TextChoices):
        OPEN = 'open', _('Открыт')
        AWAITING_PAYMENT = 'awaiting_payment', _('Ожидает оплаты')
        CLOSED = 'closed', _('Закрыт')

    class PaymentMethod(models.TextChoices):
        CASH = 'cash', _('Наличные')
        CARD = 'card', _('Карта')
        NOT_PAID = 'not_paid', _('Не оплачено')

    customer = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="my_orders")
    shift = models.ForeignKey(Shift, on_delete=models.SET_NULL, null=True, blank=True, related_name="orders")
    processed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="processed_orders")
    table = models.ForeignKey(Table, on_delete=models.SET_NULL, null=True, blank=True, related_name="orders")
    
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.OPEN)
    session_key = models.CharField(max_length=40, db_index=True, null=True, blank=True)
    
    date_created = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True) 
    
    bonuses_accrued = models.PositiveIntegerField(default=0)
    bonuses_deducted = models.PositiveIntegerField(default=0)
    total_price = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))

    payment_method = models.CharField(max_length=20, choices=PaymentMethod.choices, default=PaymentMethod.NOT_PAID, verbose_name="Способ оплаты")
    review = models.TextField(verbose_name="Отзыв", blank=True, null=True)

    def __str__(self):
        table_number = self.table.number if self.table else 'Гость'
        return f"Заказ #{self.id} - Стол {table_number}"

class OrderItem(models.Model):
    class Status(models.TextChoices):
        IN_CART = 'in_cart', 'В корзине'
        RECEIVED = 'received', _('Принят в обработку')
        PREPARING = 'preparing', _('Готовится')
        SERVED = 'served', _('Подан')
        CANCELED = 'canceled', _('Отменен')

    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name="order_items")
    
    quantity = models.PositiveIntegerField(default=1, verbose_name="Количество")
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Цена на момент заказа")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.RECEIVED)

    def __str__(self):
        return f"{self.product.name} x {self.quantity}"