from django.db import models
from django.db.models import TextChoices
from django.utils import timezone

# Create your models here.

'''
    CATEGORY 
'''


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = 'Kategoriya'
        verbose_name_plural = 'Kategoriyalar'


'''
    PRODUCT 
'''


class Product(models.Model):
    class Unit(TextChoices):
        # POCHKA = "pochka", 'Pochka'
        # BLOK = "blok", 'Blok'
        DONA = 'dona', 'Dona'
        # KG = 'kg', 'Kg'
        # LITR = 'litr', 'Litr'
        # METR = 'metr', 'Metr'

    name = models.CharField(max_length=200, unique=True)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True)
    description = models.TextField(blank=True, null=True)
    quantity = models.IntegerField(null=True, blank=True, default=0)
    unit = models.CharField(max_length=20, choices=Unit.choices)  # ✅ max_length qo'shildi

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = 'Mahsulot'
        verbose_name_plural = 'Mahsulotlar'


'''
    STOCK IN (KIRIM)
'''


class StockIn(models.Model):
    class Unit(TextChoices):
        # POCHKA = "pochka", 'Pochka'
        # BLOK = "blok", 'Blok'
        DONA = 'dona', 'Dona'
        # KG = 'kg', 'Kg'
        # LITR = 'litr', 'Litr'
        # METR = 'metr', 'Metr'

    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.IntegerField()
    unit = models.CharField(max_length=20, choices=Unit.choices)  # ✅ max_length qo'shildi
    unit_price = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)

    # ✅ TO'G'RI: auto_now_add=True o'chirildi, default qo'shildi
    date = models.DateField(default=timezone.now)

    note = models.TextField(blank=True, null=True)

    # ✅ Yaratilgan va o'zgartirilgan vaqtlar
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.product.name} +{self.quantity}"

    class Meta:
        verbose_name = 'Kirim'
        verbose_name_plural = 'Kirimlar'
        ordering = ['-date', '-created_at']


'''
    STOCK OUT (CHIQIM)
'''


class StockOut(models.Model):
    class Unit(TextChoices):
        # POCHKA = "pochka", 'Pochka'
        # BLOK = "blok", 'Blok'
        DONA = 'dona', 'Dona'
        # KG = 'kg', 'Kg'
        # LITR = 'litr', 'Litr'
        # METR = 'metr', 'Metr'

    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.IntegerField()
    unit = models.CharField(max_length=20, choices=Unit.choices)  # ✅ max_length qo'shildi

    # ✅ TO'G'RI: auto_now_add=True o'chirildi, default qo'shildi
    date = models.DateField(default=timezone.now)

    note = models.TextField(blank=True, null=True)

    # ✅ Yaratilgan va o'zgartirilgan vaqtlar
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.product.name} -{self.quantity}"

    class Meta:
        verbose_name = 'Chiqim'
        verbose_name_plural = 'Chiqimlar'
        ordering = ['-date', '-created_at']