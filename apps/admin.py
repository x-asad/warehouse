from django.contrib import admin
from django.contrib.auth.models import User

from apps.models import Product

# Register your models here.


admin.site.register(Product)